"""Offline illustrated classroom scenes. A frame depends only on its scene clock."""
from math import sin,cos,pi
from functools import lru_cache
import re,os
from PIL import Image,ImageDraw,ImageFont
from shapes import geometry

@lru_cache(maxsize=96)
def font(n):
    return ImageFont.truetype(os.getenv('FONT','DejaVuSans-Bold.ttf'),n)

def label(d,xy,txt,size,color='white',anchor='lm',width=1600):
    size=max(12,min(size,int(width*size/max(1,font(size).getlength(txt)))))
    d.text(xy,txt,color,font(size),anchor=anchor)

def gradient(top,bottom):
    img=Image.new('RGB',(1920,1080))
    d=ImageDraw.Draw(img)
    for y in range(1080):
        t=y/1080
        d.line((0,y,1920,y),tuple(round(a+(b-a)*t) for a,b in zip(top,bottom)))
    return img

def cloud(d,x,y,k,col):
    for dx,dy,r in [(-112,0,48),(-60,-31,66),(15,-52,88),(86,-19,61),(132,0,46)]:
        d.circle((x+k*dx,y+k*dy),k*r,fill=col)
    d.rounded_rectangle((x-129*k,y-14*k,x+146*k,y+44*k),28*k,fill=col)

def landscape(phase):
    img=gradient((10,44,76) if phase!=2 else (17,34,56),(108,213,222) if phase!=2 else (93,145,162))
    d=ImageDraw.Draw(img)
    for x,y,r in [(1570,287,114),(150,620,67)]:
        if x<200:continue
        for j in range(16,0,-1):
            d.circle((x,y),r+j*7,fill=(46+int((16-j)*2),106+int((16-j)*2),142))
        d.circle((x,y),r,fill='#ffe0a0')
    for j in range(3):
        low=550+82*j
        pts=[(x,low+75*sin(x/161+2*j)+35*cos(x/78+j)+9*sin(x/17)) for x in range(0,1930,6)]
        d.polygon(pts+[(1920,1080),(0,1080)],['#50859a','#366779','#224d61'][j])
    for x,y,w in [(1720,421,420),(1240,322,510),(890,495,320)]:
        d.polygon([(x-w,790),(x-w*.43,y+149),(x,y),(x+w*.41,y+176),(x+w,790)],fill='#356179')
        d.polygon([(x,y),(x+36,y+170),(x-29,y+230),(x+170,790),(x+w,790),(x+w*.41,y+176)],fill='#25475f')
        d.polygon([(x-w*.43,y+149),(x,y),(x+w*.41,y+176),(x+47,y+98),(x+10,y+131),(x-18,y+77),(x-113,y+141),(x-91,y+89)],fill='#e5f5f1')
    for j in range(2):
        def height(x):return 705+75*j+46*sin(x/226+j)+28*cos(x/104+j)
        pts=[(x,height(x)) for x in range(0,1926,5)]
        d.polygon(pts+[(1920,1080),(0,1080)],['#297575','#135055'][j])
        for x in range(10,1920,19+j*13):
            y=height(x)+10
            h=24+int(31*(1+sin(x*13)))
            for k in range(3):
                d.polygon([(x,y-h+k*h*.2),(x-h*.23,y-h*.41+k*h*.2),(x+h*.23,y-h*.41+k*h*.2)],fill=['#205c60','#0d4248'][j])
    for y in range(819,1080):
        d.line((0,y,1920,y),(13,134-int((y-819)*.29),159-int((y-819)*.29)))
    return img

def hydrology(d,t,phase):
    for j in range(26):
        x=(j*391+100*t)%2000-60
        y=830+(j*47)%190
        d.line((x,y,x+35+45*sin(j)**2,y),'#58b7bd',3)
    if phase in (0,1):
        for i in range(17):
            u=(i*.213+t*1.2)%1
            x=92+39*i+27*sin(7*u+i)
            y=845-u*(350+110*sin(i))
            d.circle((x,y),3+5*(1-u),fill='#a1eee3')
    if phase==0:
        for i in range(3):
            x=200+i*180
            y=681-156*t+40*sin(i*3+t*5)
            points=[(x+13*sin(k*.055),y+k) for k in range(143)]
            d.line(points,'#fff0b2',7)
            d.polygon([(x-14,y+9),(x+21,y+2),(x-6,y-24)],fill='#fff0b2')
    if phase in (1,2):
        for i in range(3):
            x=300+335*i+115*t
            y=344+55*cos(4*i+t)
            cloud(d,x,y,(.52+.56*t if phase==1 else 1.07),['#cfecf0','#f0f5ef','#bbd6da'][i] if phase==1 else '#91afc0')
    if phase==2:
        for j in range(128):
            u=(j*.394+t*4)%1
            x=216+j*8+65*(1-u)
            y=394+u*447
            d.line((x,y,x-5,y+21),'#a7ebfa',3)
            if u>.91:d.ellipse((x-12,837,x+12,844),outline='#b7f0ef',width=2)
    if phase==3:
        line=[(1250-475*u+100*sin(11*u)*u,511+345*u) for u in (j/140 for j in range(141))]
        for j in range(140):d.line(line[j:j+2],'#59cfdb',int(6+j*.25))
        for j in range(11):
            d.circle(line[int(((t*1.7+j/11)%1)*140)],5,fill='white')
    label(d,(112,210-13*min(t*5,1)),['Ууршилт','Үүл үүсэх','Хур тунадас','Урсац'][phase],68,width=808)

def panel(d,txt):
    words=txt.split()
    rows=['']
    size=48
    while size>=26:
        rows=['']
        for w in words:
            if font(size).getlength(rows[-1]+w)>1610 and rows[-1]:rows.append('')
            rows[-1]+=w+' '
        if len(rows)<=2:break
        size-=2
    d.rounded_rectangle((96,879,1824,1037),33,fill='#0c2038')
    for j,row in enumerate(rows[:2]):
        label(d,(960,958+(j-(len(rows)-1)/2)*(size+12)),row.strip(),size,'#f8fafc','mm',1600)

def detail(d,t,phase):
    # Magnified view of the current stage, with a small animated particle model.
    x,y=1570,575
    d.circle((x,y),198,fill='#0a263d',outline='#96e7df',width=5)
    for r in (154,176):
        d.arc((x-r,y-r,x+r,y+r),195,345,fill='#23536b',width=2)
    if phase==0:
        for j in range(4):
            d.line([(x+i,y+67+16*j+6*sin(i/23+t*8)) for i in range(-113,114)],'#45d5dc',5)
        for j in range(16):
            u=(j*.37+t*1.5)%1
            d.circle((x+85*sin(j*27+u),y+54-178*u),9-6*u,fill='#ffd694')
    elif phase==1:
        for j in range(28):
            a=j*2.4+t
            r=(113-73*t)*(1+(j%3)*.09)
            d.circle((x+r*cos(a),y+r*sin(a)),5+6*t,fill='#a6e7ff')
        d.circle((x,y),10+31*t,fill='#6cc9ff')
        d.circle((x-11*t,y-14*t),4+5*t,fill='white')
    elif phase==2:
        cloud(d,x,y-42,.53,'#d7e7fc')
        for j in range(5):
            u=(j*.37+3*t)%1
            xx=x-70+j*35
            yy=y-10+u*116
            d.line((xx,yy,xx-5,yy+18),fill='#6ddbef',width=6)
    else:
        for j in range(3):
            d.line([(x+i,y+i*.59+22*sin(i/38)+j*21-20) for i in range(-115,116)],'#306780',14)
        for j in range(10):
            i=((t*1.65+j*.1)%1)*230-115
            d.circle((x+i,y+i*.59+22*sin(i/38)),9,fill='#85f7e1')
    d.rounded_rectangle((1320,751,1820,821),35,fill='#96e7df')
    label(d,(1570,786),['Шингэн → Уур','Уур → Дусал','Дусал → Бороо','Гол → Нуур'][phase],31,'#092c43','mm',450)

def orbit(d,t):
    x,y=1430,505
    for r in range(90,57,-4):
        d.circle((x,y),r,fill=(115+3*(90-r),77+3*(90-r),48))
    d.circle((x,y),58,fill='#ffda78')
    for j,col in enumerate(['#baaea3','#e5b568','#5fceff','#e97f61']):
        r=145+j*69
        d.ellipse((x-r,y-.67*r,x+r,y+.67*r),outline='#436786',width=3)
        a=t*2*pi*(1.3-.29*j)+j*1.9
        xx,yy=x+r*cos(a),y+.67*r*sin(a)
        d.circle((xx,yy),[10,17,20,13][j],fill=col)
        if j==2:
            d.circle((xx+36*cos(t*32),yy+31*sin(t*32)),6,fill='white')

def plant(d,t):
    # A stem with leaf pairs opening from the lower nodes first.
    x,bottom=1480,733
    d.ellipse((1210,699,1750,797),fill='#754e46')
    d.ellipse((1210,690,1750,753),fill='#ac7155')
    for j in (-1,0,1):
        d.line([(x,718),(x+j*38,751),(x+j*78,781)],'#ffd4a5',6)
    height=int(340*min(1,.22+1.35*t))
    d.line((x,bottom,x,bottom-height),'#89c779',12)
    for j in range(6):
        u=min(1,max(0,(height-40-j*42)/86))
        if not u:continue
        side=1 if j%2 else -1
        y=bottom-40-j*42
        def point(f,w):
            return x+side*166*u*f,y-u*(110*f+w*45*sin(pi*f))
        outline=[point(a/24,1) for a in range(25)]+[point(a/24,-1) for a in range(24,-1,-1)]
        d.polygon(outline,fill='#78d8a6' if j%2 else '#43b792')
        d.line([point(0,0),point(.95,0)],'#b9f4b8',4)
    d.circle((1690,312),53,fill='#ffe29c')
    for j in range(8):
        a=pi*j/4
        r=85+5*sin(9*t)
        d.line((1690+cos(a)*68,312+sin(a)*68,1690+cos(a)*r,312+sin(a)*r),'#ffe29c',5)

def word_map(d,t,words):
    for i,word in enumerate(words[:4]):
        u=min(1,max(0,t*5-i*.72))
        if u<=0:continue
        y=305+i*132
        d.line((1200,305,1200,y),fill='#5495a0',width=4)
        d.circle((1200,y),13*u,fill='#87e5d2')
        x=1245+round(40*(1-u)**2)
        d.rounded_rectangle((x,y-46,x+505,y+46),23,fill='#234964')
        label(d,(x+26,y),word,39,'#d6f8f3',width=450)

def array_scene(d,t,a,op,b):
    if op in ('×','*') and 0<a<=6 and 0<b<=12:
        for row in range(a):
            for col in range(b):
                u=min(1,max(0,t*2*a-row))
                if u:d.circle((146+89*col,540+row*52),18*u,fill=['#ffcf78','#6ce2c8'][row%2])
        return True
    if op in ('−','-') and b<=a<=30:
        for n in range(a):
            x,y=150+n%15*105,635+n//15*96
            removed=n>=a-min(b,int(t*2*b))
            d.circle((x,y),32,fill='#44617a' if removed else '#7df4d2')
            if removed:d.line((x-24,y+24,x+24,y-24),'#ffb292',6)
        return True
    return False

def experiment(d,t,after):
    # Each tray has five positions. The example has 15 sprouts and five bare seeds.
    for row in range(4):
        y=272+row*145
        d.rounded_rectangle((1030,y,1770,y+113),40,fill='#ad6848')
        d.rounded_rectangle((1040,y+9,1760,y+101),34,fill='#623f39')
        for col in range(5):
            k=row*5+col
            x=1120+col*140
            if not after and t<(k+1)*.029:continue
            if after and k not in (2,6,12,14,18):
                h=max(0,min(1,4*t-.035*k))
                d.ellipse((x-20,y+65,x+20,y+87),fill='#372c2d')
                d.line((x,y+74,x,y+74-49*h),fill='#a7e7a7',width=6)
                for sign in (-1,1):
                    cx=x+sign*h*19
                    cy=y+74-h*(44+sign*6)
                    d.ellipse((cx-h*20,cy-h*10,cx+h*20,cy+h*10),fill='#6ee2a5')
            else:
                d.ellipse((x-19,y+40,x+19,y+68),fill='#ffcf75')
                d.arc((x-13,y+45,x+10,y+64),175,340,fill='#ad6848',width=3)
    if after:
        d.circle((167,590),14,fill='#6ee2a5')
        label(d,(205,590),'Соёолсон',36)
        d.circle((167,663),14,fill='#ffcf75')
        label(d,(205,663),'Соёолоогүй',36)

def main_scene(title,line,index,total,style='auto'):
    from demo import SEEDS
    seed=next((i for i,c in enumerate(SEEDS) if c['line']==line),None) if style=='auto' and total==5 and title.strip().casefold()=='үрийн соёололт' else None
    cycle=style=='auto' and 'усны эргэлт' in title.casefold()
    phase=index%4
    if cycle:
        for key,pat in [(2,'бороо|цас|тунадас'),(3,'урса|шингэ'),(1,'үүл|хөрө'),(0,'уурш')]:
            if re.search(pat,line.casefold()):phase=key;break
    base=landscape(phase) if cycle else gradient((11,25,53),(23,61,89))
    d=ImageDraw.Draw(base)
    label(d,(110,78),'ТОГЛООД СУР    /    '+title,36,'#acf2df',width=1420)
    label(d,(1810,78),f'{index+1:02d}   /   {total:02d}',32,'#ebf7ff','rm')
    formula=re.fullmatch(r'(\d+) ([+×*−-]) (\d+) = (-?\d+)',line)
    year=re.search(r'\b[12]\d{3}\b',line)
    pair=line.split(' — ',1)
    if style!='auto':
        formula=year=None
        pair=[]
    solar=style=='solar' or (style=='auto' and re.search('нарны аймаг|гариг|гараг эрхэс|дэлхийн тойрог',title.casefold()))
    botanical=style=='plant' or (style=='auto' and re.search('ургамал|навч|үндэсний үс|фотосинтез|соёол|үр суулгав',line.casefold()))
    percent=re.search(r'(?<![.,0-9−-])(100|[0-9]{1,2})\s*%',line)
    if percent and style=='auto':botanical=False
    if not cycle:
        if formula:
            label(d,(110,286),'БОДООД ҮЗЭЭРЭЙ',35,'#83edd5')
        elif year:
            label(d,(110,298),'ОН ЦАГИЙН ХЭЛХЭЭ',34,'#83edd5')
        elif len(pair)==2:
            label(d,(110,260),'ҮГИЙН САН',36,'#83edd5')
        else:
            label(d,(110,290),'ГОЛ САНАА',35,'#83edd5')
            words=sorted(re.findall(r"[^\W_]{4,}",line),key=len,reverse=True)
            words=list(dict.fromkeys(words))
            keyword=words[0] if words else title
            related=[word for word in words[1:] if word.casefold()!=keyword.casefold()]
            if not related:related=[line]
            keyword={0:'4 сав · тус бүр 5 үр',2:'5 үр соёолоогүй',4:'Соёололтын хувь'}.get(seed,keyword)
            label(d,(105,455),keyword,110,width=870 if seed is not None else 980)
    def frame(t,enter):
        img=base.copy()
        d=ImageDraw.Draw(img)
        if cycle:
            hydrology(d,t,phase)
            detail(d,t,phase)
        elif formula:
            a,op,b,result=formula.groups()
            label(d,(110,445),a+' '+op+' '+b+' = '+(result if t>.57 else '?'),126,width=1350)
            if array_scene(d,t,int(a),op,int(b)):pass
            elif op=='+' and int(a)+int(b)<=30:
                for i in range(min(int(a)+int(b),int(t*2*(int(a)+int(b)+1)))):
                    d.circle((150+i%15*105,637+i//15*96),32,fill='#7df4d2' if i<int(a) else '#ffca71')
            else:
                d.line((110,674,1740,674),'#3b5776',8)
                d.circle((110+1630*min(t*1.6,1),674),23,fill='#ffca71')
        elif year:
            label(d,(110,475),year[0],149,'#ffd284')
            d.line((110,681,1800,681),'#537393',8)
            for j in range(17):
                x=135+j*102
                d.line((x,656,x,706),'#83edd5',4)
            d.circle((135+1632*min(t*1.8,1),681),22,fill='#fff1ba')
        elif len(pair)==2:
            label(d,(110,395),pair[0],100)
            if t>.38:label(d,(110,615),pair[1],98,'#ffce82')
        elif seed in (0,2):experiment(d,t,seed==2)
        elif solar:orbit(d,t)
        elif botanical:plant(d,t)
        elif style=='auto' and percent:
            d.arc((1210,245,1720,755),0,360,'#3b5776',42)
            end=360*int(percent[1])/100*min(1,t*2)
            if end:d.arc((1210,245,1720,755),-90,-90+end,'#7df4d2',42)
            label(d,(1465,500),percent[0],95,'white','mm',380)
        elif style in ('auto','map'):word_map(d,t,related)
        elif style=='focus':
            for j in range(3):
                y=369+76*j
                d.rounded_rectangle((1250,y,1750,y+28),14,fill='#30516d')
                d.rounded_rectangle((1250,y,1250+max(28,(480-j*87)*min(1,max(0,t*3-j*.38))),y+28),14,fill='#7be5cf')
        else:geometry(d,t,'#85eddb')
        if enter>.08:panel(d,line.split('=')[0]+'= ?' if formula and t<=.57 else line)
        for j in range(total):
            w=1696/total
            x=110+j*w
            d.rounded_rectangle((x,128,x+w-10,136),4,fill='#70dfcf' if j<index else '#456579')
            if j==index:
                d.rounded_rectangle((x,128,x+max(8,(w-10)*t),136),4,fill='#ffcb78')

        return img
    return frame
