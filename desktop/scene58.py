"""Data-only shot plans, parametric solids and editable vector artwork."""
import re,random,math,hashlib
import local_runtime as rt
import objects3d
from rainy_mcp import vectors

SEASONS={'хавар':'хавар|хавр','зун':'зун|зуны|зуслан','намар':'намар|намр','өвөл':'өвөл|өвл'}
def season(text):
    hits=[s for s,p in SEASONS.items() if re.search(r'\b(?:'+p+')',text.lower())]
    return hits[0] if len(hits)==1 else ''

def context(doc):
    current=season(doc['title'])
    lines=[]
    for scene in doc['scenes']:
        explicit=scene.get('visualPrompt')
        text=explicit or scene['subtitle']
        current=season(text) or current
        lines.append(text if explicit or not current or season(text) else current+'. '+text)
    return lines

def keys(items):
    if not isinstance(items,list) or len(items)>32:raise ValueError('Камерын цэг хэт олон байна.')
    last=-1
    for k in items:
        if not isinstance(k,list) or len(k)!=4 or any(type(n)!=int for n in k):raise ValueError('Камерын цэг буруу байна.')
        t,x,y,z=k
        if not last<t<=100 or abs(x)>100 or abs(y)>100 or not 100<=z<=250:raise ValueError('Камерын утгыг шалгана уу.')
        last=t
    return items

def camera(text,i):
    out=bool(re.search('холдо|ухар|цааш',text,re.I))
    direction=-1 if 'зүүн' in text.lower() else 1 if 'баруун' in text.lower() else (-1)**i
    a,b=(132,104) if out else (104,124)
    return [[0,-direction*45,0,a],[100,direction*55,-16,b]]

def seed(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:4],'big')

def landscape(text,title):
    """One composable landscape with stable terrain, seasonal vegetation and dwellings."""
    s=season(text)
    if not s or not re.search('уул|талд|хээр|хөдөө|ой мод|мод|малчин|гэр|цас|навч|ногоо|цэцэг|голын|нуур',text.lower()):return []
    rng=random.Random(seed(title))
    winter=s=='өвөл'
    leaf={'хавар':'mint','зун':'green','намар':'gold','өвөл':'pearl'}[s]
    parts=[]
    def add(shape,c,x,y,z,w,h,d,*angles):
        parts.append([shape,c,*[round(v,3) for v in (x,y,z,w,h,d,*angles)]])
    add('cylinder','soil',0,-.28,0,5.9,.44,5.9)
    add('cylinder','pearl' if winter else 'meadow' if s!='намар' else 'ochre',0,-.04,0,6,.19,6)
    for x,z in [(-1.4,-1.25),(.12,-1.66),(1.35,-1.19)]:
        h=rng.uniform(1.55,2.38)
        add('cone','slate',x,h/2,z,2.22,h,2)
        cap=.53 if winter else .27
        add('cone','pearl',x,h*(1-cap/2),z,2.29*cap,h*cap,2.06*cap)
    for j in range(10):
        angle=2*math.pi*j/10
        x,z=2.32*math.cos(angle),1.63*math.sin(angle)
        if z>1 or z<-.95:continue
        h=rng.uniform(.78,1.52)
        add('cylinder','soil',x,.23,z,.12,.46,.12)
        for n in range(3):
            w=h*(.56-n*.09)
            add('cone',leaf if n else ('green' if not winter else 'steel'),x,h*(.42+.21*n),z,w,h*.54,w)
    if re.search(r'гэр|малчин|хөдөө|зуслан',text.lower()) or 'дөрвөн улирал' in title.lower():
        add('cylinder','pearl',0,.43,.32,2,.76,2)
        for y in (.19,.69):add('cylinder','coral',0,y,.32,2.02,.055,2.02)
        add('cone','pearl',0,1.07,.32,2.15,.58,2.15)
        add('cylinder','soil',0,1.31,.32,.54,.11,.54)
        add('cylinder','steel',.09,1.55,.32,.09,.46,.09)
        add('box','soil',0,.42,1.31,.58,.75,.12)
        add('box','gold',0,.41,1.39,.44,.64,.05)
        for x in (-.13,.13):add('diamond','coral',x,.44,1.42,.16,.23,.04)
    else:
        add('sphere','glass' if winter else 'blue',0,.055,.82,2.9,.11,1.85)
    for j in range(35):
        t=rng.random()*math.tau
        x,z=2.54*math.cos(t),2.54*math.sin(t)
        if z<-.8:continue
        c='pearl' if winter else rng.choice(['rose','gold','pearl']) if s=='хавар' else leaf
        add('sphere',c,x,.11,z,.11,.13,.11)
    return objects3d.validate(parts)

def vector_art(text,check):
    """Ask local Qwen for an illustration in a constrained numeric format."""
    palette={'ink':'#183358','foam':'#e4faf2','sun':'#ffbc4c','leaf':'#28b392','clay':'#f16b54','ocean':'#3475cd','violet':'#957ee8'}
    if not rt.installed_model():
        return vectors([
            dict(points=[[180,220],[320,140],[470,210],[430,340],[210,350]],color=palette['ocean'],dx=0,dy=0),
            dict(points=[[300,180],[390,120],[470,190],[420,250]],color=palette['sun'],dx=40,dy=-20),
            dict(points=[[240,300],[360,260],[500,310],[470,390],[250,380]],color=palette['leaf'],dx=-20,dy=30),
        ])
    coord=dict(type='integer',minimum=0,maximum=100)
    item=dict(type='object',properties=dict(color=dict(type='string',enum=list(palette)),xy=dict(type='array',items=coord,minItems=6,maxItems=16)),required=['color','xy'],additionalProperties=False)
    spec=dict(type='object',properties=dict(layers=dict(type='array',items=item,minItems=3,maxItems=10)),required=['layers'],additionalProperties=False)
    prompt='Draw the main subject as a coherent flat illustration. Use overlapping colored polygons in back to front order. Each xy is alternating x,y integers 0..100, top left origin. Draw the largest silhouette first and add recognizable details. No text. Subject: '+text[:400]
    layers=rt.infer(prompt,spec,check,tokens=980)['layers']
    out=[]
    text=text.lower()
    for layer in layers:
        xy=layer['xy']
        pts=[[190+6*int(x),135+6*int(y)] for x,y in zip(xy[::2],xy[1::2])]
        if len(pts)<3 or abs(sum(x*b-y*a for (x,y),(a,b) in zip(pts,pts[1:]+pts[:1])))<150:continue
        out.append(dict(points=pts,color=palette[layer['color']],dx=-85 if 'зүүн' in text else 85 if 'баруун' in text else 0,dy=-100 if 'нис' in text else 0))
    if len(out)<2:raise ValueError('Танигдахуйц дүрс үүссэнгүй. Дүрслэлийн тайлбараа тодруулна уу.')
    return vectors(out)

def svg(items):
    shapes=[]
    for p in vectors(items):
        coords=' '.join(f'{x},{y}' for x,y in p['points'])
        shapes.append(f'<polygon points="{coords}" fill="{p["color"]}"/>')
    if not shapes:raise ValueError('Эхлээд вектор зургаа үүсгэнэ үү.')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'+''.join(shapes)+'</svg>'

def carry(text,previous):
    if not previous or not previous.get('parts'):return False
    return bool(re.match(r'^(?:тэр|түүний|тэрхүү|энэ (?:нь|биет|эдлэл|машин|тэрэг|зүйл|объект|загвар))\b',text.strip(),re.I))

def motion(text):
    for pattern,kind in [('эргэлд|эргэн|эргэнэ|тойрно|эргэлт','spin'),('хөөр|дээш|манда|өгсөн','rise'),('бууж|доош|унаж','fall'),('давхи|хөдөлнө|хөдөлж|явна|зам дагуу','drive'),('нис|дүүл|хөв','fly')]:
        if re.search(pattern,text,re.I):return kind
    return 'auto'
