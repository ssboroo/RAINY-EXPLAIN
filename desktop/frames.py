"""Compose each frame at its delivery resolution."""
from illustrations import illustrate
from math import cos,pi,sin
from PIL import Image,ImageOps,ImageDraw
from scenes import main_scene,font,gradient,label,landscape,hydrology

FORMATS={'16:9  •  1080p':(1920,1080),'9:16  •  Босоо':(1080,1920),'1:1  •  Дөрвөлжин':(1080,1080)}

def wrap(text,size,width,rows):
    while size>=20:
        result=['']
        for word in text.split():
            if font(size).getlength(word)>width:break
            value=(result[-1]+' '+word).strip()
            if font(size).getlength(value)>width:result.append(word)
            else:result[-1]=value
        else:
            if len(result)<=rows:return result,size
        size-=2
    return [text],20

def compose(title,lines,i,style,size,picture=None):
    w,h=size
    tall=h>w
    narrow=w<=h
    line=lines[i]
    cycle=narrow and not picture and 'усны эргэлт' in title.casefold() and style=='auto'
    if cycle:
        phase=i%4
        for key,words in [(2,['бороо','цас','тунадас']),(3,['урса','шингэ']),(1,['үүл','хөрө']),(0,['уурш'])]:
            if any(word in line.casefold() for word in words):phase=key;break
        land=landscape(phase)
    if picture:
        with Image.open(picture) as src:
            photo=ImageOps.exif_transpose(src).convert('RGB')
        photo.thumbnail((3400,3400),Image.Resampling.LANCZOS)
    else:
        visual=style
        if visual=='auto':
            if 'атомын бүтэц' in line.casefold():visual='atoms'
            elif 'дэлхий ба сар' in title.casefold():visual='earth'
        art=illustrate(visual,title,line,i,len(lines)) if visual in ('atoms','earth') else main_scene(title,line,i,len(lines),style)
    if not narrow and not picture:return art
    base=gradient((12,28,55),(20,71,86)).resize(size)
    pad=int(w*.056)
    top=280 if tall else 128 if narrow else 150
    bottom=1290 if tall else 770 if narrow else 805
    aw,ah=w-2*pad,bottom-top
    mask=Image.new('L',(aw,ah))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,aw-1,ah-1),35,fill=255)
    d=ImageDraw.Draw(base)
    label(d,(pad,top-68),title,54 if tall else 41,'#ebfcff',width=aw-145)
    label(d,(w-pad,top-68),f'{i+1:02d} / {len(lines):02d}',28,'#83e7da','rm',130)
    if tall:label(d,(pad,122),'RAINY   /   STUDIO',23,'#83e7da')
    captions,fs=wrap(line,58 if tall else 48,aw-16,6 if tall else 4 if narrow else 3)
    def frame(t,enter):
        img=base.copy()
        if picture:
            zoom=1+.065*(1-cos(pi*t))/2
            media=ImageOps.fit(photo,(round(aw*zoom),round(ah*zoom)),method=Image.Resampling.BICUBIC)
            x,y=(media.width-aw)//2,(media.height-ah)//2
            media=media.crop((x,y,x+aw,y+ah))
        elif cycle:
            src=land.copy()
            hydrology(ImageDraw.Draw(src),t,phase)
            src.paste(land.crop((0,140,960,259)),(0,140))
            media=ImageOps.fit(src,(aw,ah),centering=(.13+.14*t if phase==0 else .52+.12*t,.5))
            label(ImageDraw.Draw(media),(40,58),['Ууршилт','Үүл үүсэх','Хур тунадас','Урсац'][phase],42)
        else:
            src=art(t,0).crop((0,155,1920,845))
            media=Image.new('RGB',(aw,ah),src.getpixel((0,0)))
            # Keep diagrams and equations in frame at every aspect ratio.
            fit=ImageOps.contain(src,(aw,ah))
            media.paste(fit,((aw-fit.width)//2,(ah-fit.height)//2))
        img.paste(media,(pad,top),mask)
        draw=ImageDraw.Draw(img)
        for j,row in enumerate(captions):
            label(draw,(pad+5,bottom+64+int(24*(1-enter))+j*(fs+12)),row,fs,'#effbff',width=aw-8)
        y=h-(125 if tall else 49)
        draw.rounded_rectangle((pad,y,w-pad,y+9),4,fill='#346077')
        draw.rounded_rectangle((pad,y,pad+max(10,int(aw*(i+t)/len(lines))),y+9),4,fill='#70e5c7')
        return img
    return frame
