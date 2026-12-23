"""Local recovery snapshots, procedural geometry and sound design."""
import base64, json, math, os, tempfile, wave
from functools import lru_cache
from pathlib import Path


def home():
    root=Path(os.getenv('LOCALAPPDATA') or Path.home()/'.local/share')/'RainyExplain'
    root.mkdir(parents=True,exist_ok=True)
    return root


def atomic(path,data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp=Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def drafts():
    return sorted(home().glob('draft-*.rainy'),key=lambda p:p.stat().st_mtime_ns,reverse=True)


def backup(doc):
    import uuid
    atomic(home()/('draft-'+uuid.uuid4().hex+'.rainy'),json.dumps(doc,ensure_ascii=False).encode())
    for p in drafts()[10:]:
        p.unlink(missing_ok=True)


@lru_cache(maxsize=1)
def catalog():
    return json.loads(Path(__file__).with_name('web').joinpath('catalog.json').read_text('utf8'))


def icon(key,color):
    import re
    if not re.fullmatch('#[0-9a-fA-F]{6}',color):raise ValueError('Өнгөө шалгана уу.')
    return catalog()[key].replace('#ffffff',color).encode()


def library(action,args,session):
    if action=='searchIcons':
        q=args['q'].lower().strip()
        keys=[k for k in catalog() if q in k]
        keys.sort(key=lambda k:(k!=q,k.split("/",1)[1]!=q,len(k)))
        start=max(0,int(args['offset']))
        return dict(count=len(keys),items=[[k,'data:image/svg+xml;base64,'+base64.b64encode(icon(k,args['color'])).decode()] for k in keys[start:start+36]])
    if action=='useIcon':
        key,color=args['id'],args['color']
        data=icon(key,color)
        path=home()/(key.replace('/','-')+'-'+color[1:]+'.svg')
        atomic(path,data)
        session.permit(str(path),('.svg',))
        return str(path)


def settings(scene):
    out={}
    for key,lo,hi,default in [('gain',0,180,100),('rate',75,130,0),('tone',-4,4,9),('cue',0,500,0),
                              ('endAnchor',0,8,-1),('ease',0,4,1),('trimMs',0,3600000,0)]:
        v=scene.get(key,default)
        if type(v)!=int or (v!=default and not lo<=v<=hi):raise ValueError('Дуу эсвэл хөдөлгөөний утга буруу байна.')
        out[key]=v
    return out


def mix(path,gain,cue):
    if gain==100 and not cue:return
    import numpy as np
    with wave.open(str(path),'rb') as w:
        params=w.getparams()
        data=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)*gain/100
    if cue:
        kind,n=divmod(cue-1,50)
        t=np.arange(min(len(data),int((.18+.075*kind)*params.framerate)))/params.framerate
        f=[110,220,440,80,330,680,160,55,260,740][kind]*2**(n/24)
        phase=2*math.pi*f*(t+[0,.4,-.5,2,0,-.25,.8,1.4,.1,0][kind]*t*t)
        sound=np.sin(phase)+.3*np.sin(phase*(1.5+kind/9))
        if kind in (3,7):sound+=np.random.default_rng(cue).normal(0,.4,len(t))
        if len(t):data[:len(t)]+=4200*sound*np.minimum(1,t*200)*np.exp(-7*t/t[-1].clip(.001))
    with wave.open(str(path),'wb') as w:
        w.setparams(params)
        w.writeframes(np.clip(data,-32767,32767).astype('<i2').tobytes())


def build(kind,n):
    if type(n)!=int or not 1<=n<=100:raise ValueError('1–100 хувилбараас сонгоно уу.')
    a,b=divmod(n-1,10)
    colors=['mint','gold','pearl','coral','blue']
    parts=[]
    def add(shape,c,x,y,z,w,h,d,r=0):
        parts.append([shape,c,x,y,z,w,h,d,0,r,0])
    c=colors[a%5]
    if kind in ('vase','urn','tower','lamp'):
        for i in range(32):
            t=i/31
            width={'vase':1+.55*math.sin(6*t+a*.1),'urn':.7+math.sin(t*math.pi)**(1+a*.2),
                   'tower':1.7-t*(.6+a*.07),'lamp':.38+a*.025+1.1*(t>.6)*(1.6-t)+.8*(i<3)}[kind]
            add('cylinder',c if i%(3+b) else 'gold' if c!='gold' else 'navy',0,(i-16)*(.09+.004*b),0,width,.14,width)
    elif kind in ('tree','rocket','wheel','column'):
        add('cylinder','steel',0,0,0,.3+a*.04,3,.3+a*.04)
        for i in range(4+b):
            r=i*math.tau/(4+b)
            x,z=math.cos(r),math.sin(r)
            if kind=='tree':add('sphere',c,x*.55,1+.26*math.sin(r*2),z*.55,1,1+a*.08,1)
            if kind=='rocket':add('cone',c,x*.39,-1,z*.39,.3,.95,.3)
            if kind=='wheel':add('box',c,x*.72,0,z*.72,1.5,.14,.14,-r)
            if kind=='column':add('cylinder',c,x*.48,0,z*.48,.14,2.9,.14)
        if kind=='rocket':add('cone','coral',0,1.8,0,.6,.7,.6)
        if kind=='wheel':add('cylinder','navy',0,-.15,0,3,.12,3)
        if kind=='column':
            for y in (-1.5,1.5):add('box','pearl',0,y,0,1.6,.24,1.6)
    elif kind in ('block','stairs'):
        for i in range(4+b):
            y=i*.3-(3+b)*.15
            z=(i-(3+b)/2)*.33 if kind=='stairs' else 0
            add('box',c,0,y,z,1+a*.12,.29,.38 if kind=='stairs' else 1)
            if kind=='block':
                for j in range(3):add('box','glass',(j-1)*.3,y,.51,.2,.17,.04)
    else:raise ValueError('Загвараа сонгоно уу.')
    return parts
