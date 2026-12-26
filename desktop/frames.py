"""Native CPU motion graphics. Preview and encoder use the same frame clock."""
import re,os,math
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageOps
from mongolian import fold, quantity_of, subjects as mn_subjects, understand, year_of

FORMATS={'16:9  •  1080p':(1920,1080),'9:16  •  Босоо':(1080,1920),'1:1  •  Дөрвөлжин':(1080,1080),'16:9  •  720p':(1280,720),'9:16  •  720p':(720,1280),'16:9  •  4K':(3840,2160),'9:16  •  4K':(2160,3840)}
STYLES={'Автомат':'auto','Нээлт':'intro','Бүтээгдэхүүн':'product','Гар утас':'phone','Тоо баримт':'metric',
        'Үйл явц':'flow','Байршил':'route','Онцлох үг':'type','Уриалга':'action'}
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
NUM=re.compile(r'(?<!\w)\d+(?:[.,]\d+)*(?:\s?(?:%|₮|мянга|сая|тэрбум|минут|цаг|хоног|жил|дахин))?')
def subjects(text):
    folded=fold(text)
    hits=[(m.start(),k) for k,rx in WORDS.items() if (m:=re.search(rx,folded.casefold()))]
    found=[k for pos,k in sorted(hits)]
    extra=[k for k in mn_subjects(text) if k not in found]
    return found+extra

def plan(title,line,i,n):
    understood=understand(title,line,i,n)
    layout=understood['layout']
    if layout=='action':return 'action'
    if layout=='metric':return 'metric'
    if layout in ('process','timeline'):return 'flow'
    if layout=='route':return 'route'
    if layout=='phone':return 'phone'
    if layout=='intro' or i==0:return 'intro'
    if layout=='compare':return 'type'
    if subjects(line):return 'product'
    return 'type' if i%2 else 'product'

@lru_cache(180)
def font(n):
    candidates=[os.environ.get('FONT'),
                '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
                'C:/Windows/Fonts/segoeuib.ttf',
                'DejaVuSans-Bold.ttf']
    for path in candidates:
        if not path:continue
        try:return ImageFont.truetype(path,n)
        except OSError:continue
    return ImageFont.load_default()
def mark(draw,x,y,r,col):
    draw.ellipse((x-r/2,y-r/2,x+r/2,y+r/2),outline=col,width=max(3,int(r/18)))
    draw.ellipse((x-r/5,y-r/5,x+r/5,y+r/5),fill=col)
    for j in range(8):
        a=j*math.pi/4
        draw.line((x+math.cos(a)*r*.28,y+math.sin(a)*r*.28,x+math.cos(a)*r*.46,y+math.sin(a)*r*.46),col,max(2,int(r/28)))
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
def backdrop(size,p):
    a,b,_=PALETTES[p]
    tiny=Image.new('RGB',(2,2),a)
    tiny.putpixel((1,0),Image.new('RGB',(1,1),b).getpixel((0,0)))
    return tiny.resize(size,Image.Resampling.BILINEAR)

def compose(title,lines,i,style,size,picture=None):
    w,h=size
    line=lines[i]
    mode=plan(title,line,i,len(lines)) if style=='auto' else style
    keys=list(dict.fromkeys(subjects(line)+subjects(title)+['bulb','rocket','users']))
    if mode=='intro' and subjects(title):keys=subjects(title)+keys
    understood=understand(title,line,i,len(lines))
    number=None
    quantity=quantity_of(line)
    if quantity:
        number=re.search(re.escape(quantity.split()[0])+r'(?:\s?(?:%|хувь|₮|сая|мянга|тэрбум))?', fold(line))
    elif not year_of(line):
        number=NUM.search(fold(line))
    headline=' '.join(line.split()[:5]).strip('.,!?')
    if understood['layout']=='timeline' and understood['year']:
        headline=understood['year']
    p=(i//2)%3
    dark,mid,accent=PALETTES[p]
    ink='#f7f6ef'
    base=backdrop(size,p).copy()
    d=ImageDraw.Draw(base)
    pad=round(w*.07)
    def put(draw,x,y,txt,fs,width,color=ink,anchor='mm',rows=1):
        parts,f=layout(txt,fs,width,rows)
        for j,row in enumerate(parts):
            draw.text((x,y+(j-(len(parts)-1)/2)*f.size*1.26),row,font=f,fill=color,anchor=anchor)
    put(d,pad,88,title,38,w-2*pad-180,ink,'lm')
    put(d,w-pad,88,f'{i+1:02}   /   {len(lines):02}',26,155,accent,'rm')
    d.line((pad,139,w-pad,139),'#405066',2)
    tall=h>w
    bottom=h-(485 if tall else 294)
    cy=(bottom+146)//2
    cx=w//2
    captions,cf=layout(line,60 if tall else 46,w-2*pad,6 if tall else 3)
    y0=(bottom+h-42)//2-(len(captions)-1)*cf.size*.63
    for j,row in enumerate(captions):
        d.text((cx,y0+j*cf.size*1.26),row,fill=ink,font=cf,anchor='mm')
    photo=None
    if picture:
        with Image.open(picture) as src:
            photo=ImageOps.fit(ImageOps.exif_transpose(src).convert('RGB'),(w-pad*2+100,bottom-185+70))
    def draw(t,enter):
        im=base.copy()
        d=ImageDraw.Draw(im)
        u=1-(1-min(1,t*2.3))**3
        bob=int(12*math.sin(t*6.28))
        def glyph(key,x,y,r,col=accent):
            mark(d,x,y,r,col)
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
    return draw
