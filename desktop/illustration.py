"""Draw procedural landscapes and composited pictograms. No remote assets."""
import random,math,re,io
from PIL import Image,ImageDraw,ImageColor
import local_runtime as rt
import pro

WORDS={'морь':'horse','мори':'horse','адуу':'horse','тэмээ':'camel','гэрийн':'home','машин':'car','автобус':'bus','галт тэрэг':'train','онгоц':'airplane','ачааны':'truck','хүргэлт':'truck','хонь':'sheep','үхэр':'cow','нохой':'dog','муур':'cat','шувуу':'bird','загас':'fish','кофе':'coffee','ном':'book','хүүх':'baby','утас':'cellphone','эмнэл':'hospital','зүрх':'heart','цэцэг':'flower','усан онгоц':'sail-boat','сургууль':'school','багш':'school','компьютер':'laptop','сансар':'rocket','пуужин':'rocket','дагуул':'satellite','цахилгаан':'lightning-bolt','санхүү':'bank','мөнгө':'cash','хөгжим':'music','унадаг дугуй':'bike','дугуй':'bike'}
def subjects(text,check):
    keys=sorted(WORDS,key=lambda k:(text.find(k),-len(k)))
    result=list(dict.fromkeys(WORDS[k] for k in keys if k in text))
    if result:return result[:3]
    if rt.installed_model():
        try:
            spec=dict(type='object',properties={'subjects':dict(type='array',minItems=1,maxItems=3,items={'type':'string'})},required=['subjects'],additionalProperties=False)
            names=rt.infer('Translate key visible objects to short English icon names, singular lowercase kebab-case. Mongolian scene: '+text,spec,check,tokens=80)['subjects']
            return [n for n in names if re.fullmatch('[a-z-]{2,36}',n)][:3]
        except Exception:check()
    return []

def draw(text,width,height,seed,path,check):
    text=text.lower()
    rng=random.Random(seed)
    r=rng.uniform
    night=bool(re.search('шөн|одод|сансар|сарны|орой',text))
    from scene58 import season
    cold=season(text)=='өвөл' or (not season(text) and bool(re.search('цас|мөс|хүйт',text)))
    autumn=season(text)=='намар'
    wet=bool(re.search('голын|нуур|далай|усны|загас|мөрөн',text))
    natural=bool(re.search('уул|хангай|ой мод|мод|тал нутаг|говь|байгал|нар манд|хавар|зуны|зун',text)) or cold or wet or autumn
    if season(text) in ('хавар','зун'):natural=True
    w,h=width*2,height*2
    u=min(w,h)
    sky,haze,back,mid,front=('#101738','#75448a','#433970','#282753','#141937') if night else ('#467eb0','#ffebde','#94b7d3','#c5e4ee','#779bbd') if cold else ('#518bb2','#ffdfa9','#ce8255','#a44a36','#482e3d') if autumn else ('#2067a3','#ffe6b5','#6c9d9e','#228783','#104958')
    if not night and season(text)=='хавар':sky,haze,back,mid,front=('#6d90cc','#ffdacc','#a2ad99','#79ad80','#315e59')
    if not night and season(text)=='зун':sky,haze,back,mid,front=('#178ac2','#fff3c0','#79bc96','#50a967','#145d54')
    im=Image.new('RGB',(w,h))
    d=ImageDraw.Draw(im)
    a,b=map(ImageColor.getrgb,(sky,haze))
    for y in range(h):
        t=min(1,y/(.69*h))
        d.line((0,y,w,y),tuple(round(x*(1-t)+z*t) for x,z in zip(a,b)))
    d=ImageDraw.Draw(im,'RGBA')
    if night:
        for i in range(190):
            x,y=r(0,w),r(0,.58*h)
            d.ellipse((x,y,x+3,y+3),(255,254,224,rng.randint(65,245)))
    x,y=r(.21,.79)*w,r(.18,.35)*h
    for f in (1.8,1.4,1.18,1):
        k=u*.105*f
        d.ellipse((x-k,y-k,x+k,y+k),(255,248,209,245 if f==1 else 29))
    for index,c in enumerate((back,mid,front)):
        phase=r(0,6)
        def ridge(t):
            return h*(.49+index*.136+.06*math.sin(6*t+phase)+.03*math.sin(13*t-phase)+.014*math.cos(24*t+phase))
        pts=[(t*w/150,ridge(t/150)+r(-.008,.008)*u) for t in range(151)]
        d.polygon([(0,h),*pts,(w,h)],fill=c)
        if index==1 and wet:
            d.rectangle((0,.66*h,w,h),fill='#429ab1' if not night else '#343576')
            for i in range(180):
                x,y=r(0,w),r(.66,1)*h
                d.line((x,y,x+r(.01,.12)*u,y),(255,246,217,95),3)
        if natural and index:
            for i in range(60):
                t=rng.choice([r(0,.23),r(.78,1)])
                x,y=t*w,ridge(t)+u*.012
                k=r(.035,.17)*u*index/2
                for j in range(3):
                    z=y-j*k*.21
                    d.polygon([(x-.22*k,z),(x+.22*k,z),(x,z-.62*k)],c)
    if cold:
        for i in range(240):
            x,y,k=r(0,w),r(0,h),r(1,6)
            d.ellipse((x,y,x+k,y+k),(255,255,255,168))
    check()
    names=subjects(text,check) if not natural or any(k in text for k in WORDS) else []
    if names:
        from media_assets import svg_bitmap
        try:library=pro.catalog()
        except OSError:library={}
        icons=[]
        for name in names:
            key=next((k for k in ('mdi/'+name,'tabler/'+name,name) if k in library),None)
            if not key:continue
            svg=path.with_suffix('.svg')
            svg.write_bytes(pro.icon(key,'#fff6df'))
            try:icons.append(Image.open(io.BytesIO(svg_bitmap(svg))).convert('RGBA'))
            except Exception:check()
        for i,ic in enumerate(icons):
            x,y=int(w*(.5+.28*(i-(len(icons)-1)/2))),int(h*(.43+.045*(i%2)))
            k=int(min(u*.24,w*.19/len(icons)*2))
            d.ellipse((x-k,y-k,x+k,y+k),(15,37,62,220))
            d.arc((x-k,y-k,x+k,y+k),202,336,'#fbc978',max(2,k//30))
            ic=ic.resize((int(k*1.26),)*2,Image.Resampling.LANCZOS)
            im.paste(ic,(x-ic.width//2,y-ic.height//2),ic)
    im.resize((width,height),Image.Resampling.LANCZOS).save(path)
