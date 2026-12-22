"""Subtitle styling shared by the editor, timeline and final encoder."""
from functools import lru_cache
from pathlib import Path
import os,re
from PIL import Image,ImageDraw,ImageFont

FONTS={'Segoe UI':'segoeui.ttf','Segoe UI Bold':'segoeuib.ttf','Arial':'arial.ttf',
       'Arial Bold':'arialbd.ttf','Georgia':'georgia.ttf','Georgia Bold':'georgiab.ttf',
       'Verdana':'verdana.ttf','Tahoma Bold':'tahomabd.ttf','Times New Roman':'times.ttf',
       'Consolas':'consola.ttf','Trebuchet MS':'trebuc.ttf','Calibri Bold':'calibrib.ttf'}
POSITIONS=('Доод','Дунд','Дээд')
EFFECTS=('Тогтмол','Үг тодруулах','Хэсэгчлэн','Зөөлөн гаргах')
BASE=dict(font='Segoe UI Bold',size=52,color='#ffffff',edge='#080c16',stroke=2,
          bg='#08101b',opacity=0,position=POSITIONS[0],effect=EFFECTS[0],highlight='#ffda42',visible=True)
PRESETS={
    'Сонгодог':BASE,
    'Кино':dict(BASE,font='Georgia Bold',color='#fff5dc',stroke=3),
    'Босоо видео':dict(BASE,size=74,stroke=5,effect=EFFECTS[2],opacity=70),
    'Караоке':dict(BASE,size=62,stroke=3,opacity=76,effect=EFFECTS[1]),
    'Мэдээ':dict(BASE,font='Tahoma Bold',bg='#062b5f',opacity=94,stroke=0),
    'Зөөлөн':dict(BASE,font='Segoe UI',opacity=60,stroke=0,effect=EFFECTS[3]),
    'Цаасан дээр':dict(BASE,font='Georgia',opacity=96,bg='#fff5d9',color='#1c1b22',stroke=0),
    'Тод бичиг':dict(BASE,font='Arial Bold',color='#fff13d',stroke=5,size=65),
}

def validate(data):
    if data is None:return BASE.copy()
    if not isinstance(data,dict) or set(data)-set(BASE):raise ValueError('Хадмалын тохиргоо буруу байна.')
    s={**BASE,**data}
    for key,options in [('font',FONTS),('position',POSITIONS),('effect',EFFECTS)]:
        if s[key] not in options:raise ValueError('Хадмалын сонголтыг шалгана уу.')
    for key,low,high in [('size',26,108),('stroke',0,9),('opacity',0,100)]:
        if type(s[key])!=int or not low<=s[key]<=high:raise ValueError('Хадмалын хэмжээг шалгана уу.')
    for key in ('color','edge','bg','highlight'):
        if not isinstance(s[key],str) or not re.fullmatch('#[a-fA-F0-9]{6}',s[key]):raise ValueError('Хадмалын өнгө буруу байна.')
    if type(s['visible'])!=bool:raise ValueError('Хадмалын төлөв буруу байна.')
    return s

@lru_cache(160)
def face(name,size):
    folder=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    fallback='DejaVuSerif' if name.startswith(('Georgia','Times')) else 'DejaVuSansMono' if name=='Consolas' else 'DejaVuSans'
    for file in [str(folder/FONTS[name]),str(folder/'arial.ttf'),fallback+('-Bold' if 'Bold' in name else '')+'.ttf','DejaVuSans.ttf']:
        try:return ImageFont.truetype(file,size)
        except OSError:pass
    raise ValueError('Фонт олдсонгүй.')

def wrap(words,s,width,max_height):
    for fs in range(s['size'],9,-2):
        font=face(s['font'],fs)
        rows=[[]]
        for idx,word in words:
            parts=[word]
            if font.getlength(word)>width:
                parts=['']
                for c in word:
                    if font.getlength(parts[-1]+c)>width:parts.append(c)
                    else:parts[-1]+=c
            for part in parts:
                if rows[-1] and font.getlength(' '.join([t for _,t in rows[-1]]+[part]))>width:rows.append([])
                rows[-1].append((idx,part))
        step=round(fs*1.31)+s['stroke']*2
        if len(rows)*step<=max_height:break
    return rows,font,step

def layer(text,size,settings):
    s=validate(settings)
    if not s['visible']:return lambda image,t:image
    w,h=size
    words=list(enumerate(text.split()))
    if not words:return lambda image,t:image
    effect=s['effect']
    @lru_cache(3)
    def build(index):
        group=words[index:index+4] if effect==EFFECTS[2] else words
        rows,font,step=wrap(group,s,int(w*.84),392 if h>w else 204)
        height=step*len(rows)+34
        lengths=[font.getlength(' '.join(word for _,word in row)) for row in rows]
        width=round(max(lengths))+64
        panel=Image.new('RGBA',(width,height))
        d=ImageDraw.Draw(panel)
        d.rounded_rectangle((0,0,width-1,height-1),radius=20,fill=s['bg']+f"{round(s['opacity']*2.55):02x}")
        for j,row in enumerate(rows):
            x=(width-lengths[j])/2
            y=17+(j+.5)*step
            for k,word in row:
                color=s['highlight'] if effect==EFFECTS[1] and k==index else s['color']
                d.text((x,y),word,font=font,fill=color,anchor='lm',stroke_width=s['stroke'],stroke_fill=s['edge'])
                x+=font.getlength(word+' ')
        return panel
    def apply(image,t):
        k=min(len(words)-1,max(0,int(t*len(words))))
        index=k if effect==EFFECTS[1] else (k//4)*4 if effect==EFFECTS[2] else -1
        panel=build(index)
        y=[h-(260 if h>w else 167)-panel.height//2,(h-panel.height)//2,round(h*.07)][POSITIONS.index(s['position'])]
        y=min(h-panel.height-56,max(16,y))
        alpha=panel.getchannel('A')
        if effect==EFFECTS[3] and t<.18:
            fade=min(1,.14+t*5)
            y+=round((1-fade)*28)
            alpha=alpha.point(lambda a:a*fade)
        image.paste(panel,((w-panel.width)//2,y),alpha)
        return image
    return apply
