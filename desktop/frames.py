"""Native CPU motion graphics. Preview and encoder use the same frame clock."""
import re,io,base64,os,math
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageOps
from glyphs import MASKS
import captions as subtitles
import editorial
from footage import is_video,poster,resolve_media

FORMATS={'16:9  •  1080p':(1920,1080),'9:16  •  Босоо':(1080,1920),'1:1  •  Дөрвөлжин':(1080,1080)}
STYLES={'Автомат':'auto','Нээлт':'intro','Бүтээгдэхүүн':'product','Гар утас':'phone','Тоо баримт':'metric',
        'Үйл явц':'flow','Байршил':'route','Онцлох үг':'type','Уриалга':'action','3D ертөнц':'world'}
STYLES.update(editorial.LAYOUTS)
STYLES['Вектор дүрс']='vector'
STYLES.update({'AI · SVG':'ai_svg','AI · 3D':'ai_3d'})
WORDS={
 'truck':'хүргэл|хүргэ|тээвэр|ачаа|delivery','shopping-cart':'сагс|худалда|дэлгүүр|захиал|shop',
 'device-mobile':'апп|утас|татаж|гар ут|app','coffee':'кафе|кофе|цай|хоол|ресторан|coffee',
 'car':'машин|авто|такси|жолоо','home':'байр|орон сууц|гэрт|хаус','building-skyscraper':'барилга|хот|оффис',
 'plane':'аял|онгоц|нислэг','heart-handshake':'эрүүл|хайр|эмнэл|хамтар|тусламж',
 'camera':'зураг|камер|кино|бичлэг|видео','world':'дэлхий|интернэт|олон улс|вэб|сүлжээ',
 'shield-check':'баталгаа|хамгаал|найдвартай|аюулгүй','coin':'төлбөр|мөнгө|банк|орлого|төгрөг|үнэ|санхүү',
 'users':'баг|хүн|хэрэглэгч|харилцагч|хамт','speakerphone':'зар|сурталчил|мэдээ',
 'map-pin':'хаяг|байршил|газрын зураг','clock':'цаг|минут|хугацаа|хурд|секунд',
 'gift':'бэлэг|урамшуул|хямдрал','leaf':'байгаль|ногоон|цэцэг|мод',
 'cpu':'технолог|оюун|программ|систем|компьютер','palette':'дизайн|өнгө|бүтээл|урлаг',
 'briefcase':'ажил|бизнес|компани|үйлчилгээ','music':'дуу|хөгжим|тоглолт',
 'rocket':'нээлт|эхэл|өсөлт|шинэ','bulb':'санаа|шийдэл|боломж'}
for key,terms in {
    'coffee':'coffee|café|kaffee|caffè|kahve','car':'vehicle|автомобиль|voiture',
    'truck':'shipping|доставка|lieferung|livraison|entrega','shield-check':'safety|security|защита',
    'cpu':'computer|technology|технология|ordinateur','world':'world|global|monde|welt',
    'coin':'money|payment|finance|цена|оплата','heart-handshake':'health|care|здоровье',
    'users':'team|people|équipe|команда','music':'music|musik|музыка',
    'device-mobile':'smartphone|phone|mobile|телефон','rocket':'launch|growth|рост',
}.items():
    WORDS[key]+=r'|\b(?:'+terms+r')\b'
NUM=re.compile(r'(?<!\w)\d+(?:[.,]\d+)*(?:\s?(?:%|₮|мянга|сая|тэрбум|минут|цаг|хоног|жил|дахин))?')
def subjects(text):
    hits=[(m.start(),k) for k,rx in WORDS.items() if (m:=re.search(rx,text.casefold()))]
    return [k for pos,k in sorted(hits)]

def plan(title,line,i,n):
    s=line.casefold()
    if re.search('холбогдоорой|бүртгүүл|захиалаарай|татаж аваарай|зочлоорой|нэгдээрэй|яг одоо|order now|sign up|join us|закажите|inscrivez-vous|jetzt bestellen',s):return 'action'
    specific=editorial.match(s)
    if specific and (specific!='offer' or '%' not in s):return specific
    if NUM.search(s):return 'metric'
    if re.search('эхлээд|дараа нь|алхам|дараал|first step|next step|step by step|schritt|étape|paso|шаг|→',s):return 'flow'
    if re.search('байршил|хаяг|хүргэ|аял|зам|delivery|route|доставка|livraison|entrega',s):return 'route'
    if re.search('апп|утас|дэлгэц|цахим|mobile|phone|smartphone|телефон|приложение',s):return 'phone'
    if i==0:return editorial.match(title) or 'intro'
    if subjects(line):return 'product'
    return 'type' if i%2 else 'product'

@lru_cache(180)
def font(n):
    return ImageFont.truetype(os.environ.get('FONT','DejaVuSans-Bold.ttf'),n)
@lru_cache(100)
def icon(k,r):
    return Image.open(io.BytesIO(base64.b64decode(MASKS[k]))).resize((r,r),Image.Resampling.LANCZOS)
def layout(text,size,width,rows):
    for fs in range(size,9,-2):
        f=font(fs)
        out=['']
        for word in text.split():
            if f.getlength(word)>width:break
            joined=(out[-1]+' '+word).strip()
            if f.getlength(joined)>width:out.append(word)
            else:out[-1]=joined
        else:
            if len(out)<=rows:return out,f
    # Extremely long uninterrupted identifiers.
    out=['']
    for ch in text:
        if f.getlength(out[-1]+ch)>width:out.append(ch)
        else:out[-1]+=ch
    return out,f

PALETTES=[('#0b1726','#183746','#6ff3d1'),('#181533','#38275f','#ceb0ff'),('#241728','#512937','#ffb381')]
@lru_cache(4)
def backdrop(size,theme):
    a,b,accent,pattern=theme
    tiny=Image.new('RGB',(2,2),a)
    tiny.putpixel((1,0),Image.new('RGB',(1,1),b).getpixel((0,0)))
    image=tiny.resize(size,Image.Resampling.BILINEAR)
    w,h=size
    d=ImageDraw.Draw(image,'RGBA')
    color=accent+'1b'
    if pattern=='grid':
        for x in range(0,w,72):d.line((x,0,x,h),color,2)
        for y in range(0,h,72):d.line((0,y,w,y),color,2)
    elif pattern=='rings':
        for r in range(80,1400,62):d.ellipse((w-r,-r,w+r,r),outline=color,width=3)
    elif pattern=='stripes':
        for x in range(-h,w,120):d.line((x,h,x+h,0),color,28)
    elif pattern=='waves':
        for j in range(18):
            d.line([(x,h*.63+j*14+65*math.sin(x/185+j*.13)) for x in range(0,w+8,8)],color,3)
    elif pattern=='bars':
        for x in range(0,w,40):
            d.rectangle((x,h*(.7+.2*math.sin(x/124)),x+20,h),fill=color)
    return image

def compose(title,lines,i,style,size,picture=None,read_frame=None,theme=None,world=None,duration=4,caption=None):
    w,h=size
    line=lines[i]
    mode=plan(title,line,i,len(lines)) if style=='auto' else style
    keys=list(dict.fromkeys(subjects(line)+subjects(title)+['bulb','rocket','users']))
    if mode=='intro' and subjects(title):keys=subjects(title)+keys
    number=NUM.search(line)
    headline=' '.join(line.split()[:5]).strip('.,!?')
    p=(i//2)%3
    theme=tuple(theme) if theme else (*PALETTES[p],'plain')
    dark,mid,accent,_=theme
    ink='#f7f6ef'
    base=backdrop(size,theme).copy()
    d=ImageDraw.Draw(base)
    pad=round(w*.07)
    def put(draw,x,y,txt,fs,width,color=ink,anchor='mm',rows=1):
        parts,f=layout(txt,fs,width,rows)
        for j,row in enumerate(parts):
            draw.text((x,y+(j-(len(parts)-1)/2)*f.size*1.26),row,font=f,fill=color,anchor=anchor)
    sub=subtitles.layer(line,size,caption)
    def finish(draw):
        return lambda t,enter:sub(draw(t,enter),t)
    art_spec=None
    if not picture and mode in ('ai_svg','ai_3d'):
        import object_ai
        _,art_spec=object_ai.generate(line.strip() or title)
        if mode=='ai_3d':
            world=art_spec
            mode='world'
        else:mode='vector'
    if (picture and str(picture).lower().endswith('.svg')) or (not picture and mode=='vector'):
        import vector_art
        data=object_ai.svg(art_spec) if art_spec else vector_art.read(picture) if picture else vector_art.illustration(line+' '+title,accent)
        side=round(min(w*.84,h*.62))
        animate=vector_art.animation(data,(side,side),duration)
        put(d,w//2,round(h*.094),title,43,w-2*pad,ink)
        def vector_frame(t,enter):
            out=base.copy()
            art=animate(t)
            out.paste(art,((w-side)//2,round(h*.439-side/2+10*math.sin(t*6.28))),art)
            return out
        return finish(vector_frame)
    if mode in editorial.LAYOUTS.values() and not picture:
        return finish(editorial.animate(mode,title,line,i,size,base,theme,put,icon,keys,number))
    put(d,pad,88,title,38,w-2*pad-180,ink,'lm')
    put(d,w-pad,88,f'{i+1:02}   /   {len(lines):02}',26,155,accent,'rm')
    d.line((pad,139,w-pad,139),'#405066',2)
    tall=h>w
    bottom=h-(485 if tall else 294)
    cy=(bottom+146)//2
    cx=w//2
    photo=None
    picture=resolve_media(picture)
    generated=None
    if not picture and mode=='world':
        from world import scene3d
        from world_plan import story
        generated=scene3d(title,lines,i,size,world or story(title,lines)[i],duration)
    if generated or is_video(picture):
        if not generated and read_frame is None:
            still=poster(picture,size,os.stat(picture).st_mtime_ns)
            read_frame=lambda:still
        # Precompose the safe-zone labels and contrast gradient once per scene.
        overlay=Image.new('RGBA',size,(0,0,0,0))
        alpha=Image.new('L',(1,h))
        alpha.putdata([round(max(150*(1-y/220),212*min(1,(y-bottom+120)/210),0)) for y in range(h)])
        overlay.putalpha(alpha.resize(size))
        labels=ImageDraw.Draw(overlay)
        if not generated:put(labels,pad,85,title,38,w-2*pad,ink,'lm')
        def footage(t,enter):
            frame=generated(t) if generated else read_frame().copy()
            frame.paste(overlay,(0,0),overlay)
            ImageDraw.Draw(frame).line((pad,h-47,pad+(w-2*pad)*(i+t)/len(lines),h-47),accent,7)
            return frame
        return finish(footage)
    if picture:
        with Image.open(picture) as src:
            photo=ImageOps.fit(ImageOps.exif_transpose(src).convert('RGB'),(w-pad*2+100,bottom-185+70))
    def draw(t,enter):
        im=base.copy()
        d=ImageDraw.Draw(im)
        u=1-(1-min(1,t*2.3))**3
        bob=int(12*math.sin(t*6.28))
        def glyph(key,x,y,r,col=accent):
            im.paste(col,(int(x-r/2),int(y-r/2),int(x-r/2)+r,int(y-r/2)+r),icon(key,r))
        def box(x,y,a,b,r,fill,outline=None):
            d.rounded_rectangle((x-a/2,y-b/2,x+a/2,y+b/2),r,fill,outline,3)
        if photo:
            x=int(100*t);y=int(70*(1-t))
            im.paste(photo.crop((x,y,x+w-2*pad,y+bottom-185)),(pad,175))
        elif mode=='metric' and number:
            val=number[0]
            pct=re.fullmatch(r'(\d+(?:[.,]\d+)?)\s?%',val)
            if pct and float(pct[1].replace(',','.'))<=100:
                a=360*float(pct[1].replace(',','.'))/100*u
                bounds=(cx-239,cy-239,cx+239,cy+239)
                d.ellipse(bounds,outline='#425269',width=25)
                if a:d.arc(bounds,-90,-90+a,accent,25)
                put(d,cx,cy,val,124,392)
            else:
                glyph(keys[0],cx,cy-155,108)
                put(d,cx,cy+25+int(35*(1-u)),val,155,w-2*pad,accent)
                d.line((cx-220,cy+165,cx-220+440*u,cy+165),ink,6)
        elif mode=='phone':
            box(cx,cy,300,560,49,dark,accent)
            box(cx,cy-243,85,12,6,ink)
            glyph(keys[1] if keys[0]=='device-mobile' else keys[0],cx,cy-103+bob,136)
            for j in range(3):
                length=round((213-34*j)*min(1,max(.06,t*4-j*.45)))
                box(cx-105+length/2,cy+20+37*j,length,14,7,ink)
            box(cx,cy+188,210,53,22,accent)
            put(d,cx,cy+188,title,22,185,dark)
        elif mode in ('route','flow'):
            span=min(w*.33,530)
            loc=[(cx+span*j,cy+(70 if j else -85) if mode=='route' else cy) for j in (-1,0,1)]
            for j in range(2):
                x,y=loc[j];xx,yy=loc[j+1]
                d.line((x,y,xx,yy),'#455674',8)
                v=max(0,min(1,t*2.6-j))
                d.line((x,y,x+(xx-x)*v,y+(yy-y)*v),accent,8)
            for j,(x,y) in enumerate(loc):
                col=accent if t*2.6>=j else ink
                box(x,y,206,206,60,dark,col)
                glyph((['map-pin','truck' if 'truck' in keys else 'plane' if 'plane' in keys else 'car','home'] if mode=='route' else keys)[j],x,y,122,col)
        elif mode in ('intro','type','action'):
            message=title if mode=='intro' else headline
            glyph(keys[0],cx,cy-167+bob,126)
            put(d,cx,cy+30+int(38*(1-u)),message,103,w-pad*2,ink,rows=2)
            if mode=='action':
                box(cx,cy+210,164,64,32,accent)
                x=cx+int(14*math.sin(6.28*t))
                d.line((x-30,cy+210,x+30,cy+210),dark,6)
                d.line((x+10,cy+190,x+30,cy+210,x+10,cy+230),dark,6)
            else:d.line((cx-140*u,cy+215,cx+140*u,cy+215),accent,8)
        else:
            for j in range(3):
                r=180+44*j
                start=t*75+120*j
                d.arc((cx-r,cy-r,cx+r,cy+r),start,start+242,accent if j==1 else '#5a6882',5)
                a=math.radians(start)
                d.circle((cx+r*math.cos(a),cy+r*math.sin(a)),11,accent)
            glyph(keys[0],cx,cy+bob,223,ink)
        d.line((pad,h-47,w-pad,h-47),'#425269',7)
        d.line((pad,h-47,pad+(w-2*pad)*(i+t)/len(lines),h-47),accent,7)
        return im
    return finish(draw)
