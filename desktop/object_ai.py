"""Small character n-gram model and parametric vector / solid object compiler."""
import json,struct,re,random
from functools import lru_cache
import numpy as np
from world_plan import seed,check,find,PLACES,COLORS

LABELS={
 'Пуужин':'пуужин|сансрын хөлөг|rocket|spaceship|пуужингийн|пуужинтай|puujin|ракета',
 'Робот':'робот|андроид|robot|android|дроид|автомат туслах|бот',
 'Камер':'камер|аппарат|camera|lens|photography|гэрэл зураг|дуран|зураг авах|kamer',
 'Монгол гэр':'монгол гэр|гэрийн тооно|цагаан гэр|гэр|yurt|ger|nomad|юрта',
 'Байшин':'байшин|хаус|зуслан|house|cottage|home|дом|baishin|барилга',
 'Бэлэг':'бэлэг|боодол|хайрцаг|gift|present|box|подарок|beleg',
 'Кофе':'кофе|кофены|цай|аяга|coffee|mug|tea|кофе шоп|kofe',
 'Мод':'мод|гацуур|нарс|pine|tree|forest|модон ой|ёлка|gatsuur',
 'Машин':'машин|автомашин|авто|такси|car|taxi|vehicle|mashin|машина',
 'Утас':'утас|утасны|апп|гар утас|phone|smartphone|mobile|utas|телефон',
 'Цамхаг':'гэрэлт цамхаг|цамхаг|lighthouse|tower|маяк|далайн дохио',
 'Мөөг':'мөөг|мөөгний|mushroom|toadstool|гриб|moog',
 'Сүрчиг':'сүрчиг|үнэртэй ус|шил|perfume|bottle|fragrance|үнэртэн',
 'Чанга яригч':'чанга яригч|өсгөгч|хөгжим|speaker|sound|audio|music|колонка',
 'Бялуу':'бялуу|бялууг|торт|төрсөн өдөр|cake|birthday|dessert|byaluu',
 'Сансрын таваг':'сансрын таваг|нисдэг таваг|харь гариг|ufo|flying saucer|alien|нло'}
SCALES={'өндөр|tall|undur':(0,1),'намхан|short|low':(0,-1),'өргөн|wide|broad':(1,0),'нарийн|slim|thin':(-1,0)}
def features(text):
    for token in re.findall(r'\w+',text.casefold()):
        word='^'+token+'$'
        for n in (2,3,4,5):
            for i in range(len(word)-n+1):yield word[i:i+n]

@lru_cache(1)
def train():
    # Multi-target ridge regression in the dual for a small multilingual corpus.
    samples=[]
    for i,words in enumerate(LABELS.values()):
        y=np.zeros(len(LABELS)+2)
        y[i]=1
        samples.extend((word,y) for word in words.split('|'))
    for words,scale in SCALES.items():
        y=np.zeros(len(LABELS)+2)
        y[-2:]=scale
        samples.extend((word,y) for word in words.split('|'))
    vocab={g:i for i,g in enumerate(sorted({g for s,_ in samples for g in features(s)}))}
    x=np.zeros((len(samples),len(vocab)),np.float32)
    for i,(s,_) in enumerate(samples):
        x[i,[vocab[g] for g in features(s)]]=1
    x/=np.linalg.norm(x,axis=1,keepdims=True)
    weights=x.T@np.linalg.solve(x@x.T+.25*np.eye(len(samples)),np.stack([y for _,y in samples]))
    scale=np.max(abs(weights),axis=0)/127
    return vocab,np.rint(weights/scale).astype('int8'),scale.astype('float32')

def predict(text):
    vocab,w,scale=train()
    ids=sorted({vocab[g] for g in features(text) if g in vocab})
    scores=w[ids].sum(0)*scale/max(1,len(ids)**.5)
    idx=int(scores[:-2].argmax())
    if scores[idx]<.19:
        from director import PACK,embed
        if (PACK/'model.onnx').exists():
            idx=int((embed([text])@anchors().T)[0].argmax())
    return list(LABELS)[idx],np.clip(scores[-2:]*2,-1,1)

@lru_cache(1)
def anchors():
    from director import embed
    return embed([s.replace('|',', ') for s in LABELS.values()])

def generate(text,variant=0,choice=None):
    text=text.strip()[:512]
    if not text:raise ValueError('Дүрсний тайлбар бичнэ үү.')
    label,(wide,tall)=predict(text)
    if choice in LABELS:label=choice
    rng=random.Random(seed(text+str(variant)))
    main=find({**COLORS,'#243048':'хар|black','#fb8d43':'улбар|orange','#ff84af':'ягаан|pink'},text,
              rng.choice(['#16b6ae','#ff674f','#6379ed','#ea5292','#ffaa35']))
    white,ink,gold,glass='#fff1d6','#1b2945','#ffc45d','#70e3f5'
    parts=[]
    def add(shape,x,y,z,w,h,d,c):
        parts.append(dict(shape=shape,at=[x,y,z],size=[w,h,d],color=c,motion='still'))
    def box(*a):add('box',*a)
    def ball(*a):add('ball',*a)
    def ring(y,w,h,c):add('tube',0,y,0,w,h,w,c)
    def cone(y,w,h,c):add('cone',0,y,0,w,h,w,c)
    def lens(x,y,z,r):
        for i,(s,c) in enumerate([(1,ink),(.85,white),(.74,ink),(.52,'#305990'),(.29,glass)]):
            ball(x,y,z-i*.046,s*r,.99*s*r,.12,c)
        ball(x-r*.09,y+r*.095,z-.25,r*.11,r*.11,.05,white)
    if label=='Пуужин':
        ring(1.65,1.24,2.1,white);cone(3.18,1.26,1,main)
        ring(.65,1.28,.29,main);ring(.37,.84,.28,ink);lens(0,1.97,-.6,.85)
        for side in (-1,1):ball(side*.64,.77,0,.54,1.36,.72,main)
        ball(0,.12,0,.4,.7,.4,gold)
    elif label=='Робот':
        box(0,2,0,2,1.31,1.2,main);box(0,2,-.63,1.74,.92,.16,ink)
        box(0,.92,0,1.37,.85,.9,white);ring(2.83,.08,.4,ink);ball(0,3,0,.31,.31,.31,gold)
        for s in (-1,1):
            ball(.41*s,2,-.74,.24,.4,.09,glass);box(s*.41,.28,0,.56,.46,.8,ink)
            ball(.93*s,.97,0,.42,.85,.62,main);box(1.05*s,2,0,.23,.66,.69,gold)
        box(0,.96,-.46,.6,.21,.1,main)
    elif label=='Камер':
        box(0,1,0,3,1.96,1.22,main);box(0,1.62,0,3.04,.48,1.25,white)
        box(0,2,0,1.12,.5,1,ink);box(-1,2,0,.43,.2,.48,gold)
        box(1,1.62,-.65,.51,.26,.1,ink);lens(-.16,.94,-.74,1.68)
    elif label in ('Монгол гэр','Байшин'):
        if label=='Монгол гэр':
            ring(.7,3,1.4,white);cone(1.88,3.24,1,white);ring(2.32,.68,.21,main)
            for y in (.2,1.13,1.39):ring(y,3.04,.078,main)
            front=-1.51
        else:
            box(0,.86,0,2.5,1.72,2,white);front=-1.02
            for i in range(9):box(0,1.8+i*.14,0,3-i*.32,.16,2.4,main)
            for s in (-1,1):box(.81*s,.96,-1.03,.51,.68,.11,glass)
            box(.91,2.46,.42,.39,1.12,.4,ink)
        box(0,.61,front,.82,1.22,.15,'#bb5035');box(0,.62,front-.09,.62,1.03,.08,gold)
        box(0,.62,front-.14,.053,1.04,.06,ink)
    elif label=='Бэлэг':
        if main in ('#ffc149','#ffaa35'):gold='#c42e56'
        box(0,1,0,2.35,2,2.35,main);box(0,1.95,0,2.53,.48,2.53,main)
        for w,d in ((2.56,.42),(.42,2.56)):box(0,1.11,0,w,2.23,d,gold)
        for s in (-1,1):ball(.46*s,2.4,0,1,.57,.42,gold)
        ball(0,2.41,0,.55,.58,.58,white)
    elif label=='Кофе':
        ring(.1,3,.17,white);ring(1,1.94,1.8,main);ring(1.91,2,.1,white);ring(1.97,1.73,.04,'#603628')
        box(1.48,1,0,.23,1,.35,main)
        for y in (.5,1.5):box(1.23,y,0,.72,.22,.35,main)
        ball(0,1,-.94,.82,.82,.13,white);ball(0,1,-1.03,.34,.56,.08,'#603628')
    elif label=='Мод':
        ring(.55,.43,1.1,'#995637')
        for i,c in enumerate(('#147461','#209b77','#46cb93')):
            cone(1.37+.68*i,2.66-.53*i,1.76,c)
            for x in (-1,1):ball(x*(.76-.13*i),.82+.68*i,-.69+.15*i,.26,.26,.26,main)
        ball(0,3.56,0,.37,.37,.37,gold)
    elif label=='Машин':
        box(0,.78,0,3.7,.9,1.64,main);box(.1,1.52,0,2.24,.79,1.51,glass)
        box(.1,1.95,0,2.36,.14,1.6,main);box(.1,1.51,0,.16,.81,1.56,ink)
        for s in (-1,1):
            for z in (-.84,.84):
                ball(1.12*s,.49,z,1,1,.44,ink);ball(1.12*s,.49,z*1.21,.57,.57,.18,white)
            box(-1.86,.93,.49*s,.13,.27,.34,gold)
    elif label=='Утас':
        box(0,1.61,0,1.73,3.22,.25,ink);box(0,1.61,-.14,1.56,2.99,.05,main)
        box(0,3,-.18,.58,.14,.05,ink);box(0,.26,-.18,.69,.057,.05,white)
        for i in range(9):box((i%3-1)*.46,2.55-i//3*.5,-.19,.33,.33,.06,(white,glass,gold,ink)[i%4])
    elif label=='Цамхаг':
        for i in range(6):ring(.22+i*.44,1.36-i*.1,.44,main if i%2 else white)
        ring(2.71,1.42,.17,ink);ring(3.1,.84,.69,gold);cone(3.68,1.36,.57,main)
        for i in range(3):box(0,.65+.88*i,-.65+.1*i,.22,.3,.12,ink)
    elif label=='Мөөг':
        ball(0,.94,0,1.36,1.88,1.36,white);ball(0,1.98,0,3.2,1.76,3.2,main)
        for x in (-1,0,1):ball(x,2.23,-1.46+.36*abs(x),.43,.43,.32,white)
        for s in (-1,1):ball(.25*s,.78,-.62,.14,.23,.12,ink)
    elif label=='Сүрчиг':
        box(0,1,0,2,2,1,main);box(0,.99,-.52,1.52,1.28,.08,white)
        ring(2.14,.68,.28,gold);ring(2.68,1.09,.85,ink)
        for y,w in ((1.24,.52),(.93,1.1),(.71,.78)):box(0,y,-.58,w,.076,.06,gold)
    elif label=='Чанга яригч':
        box(0,1.58,0,1.94,3.16,1.45,main);lens(0,1,-.76,1.65);lens(0,2.47,-.76,.86)
    else:
        if label=='Бялуу':
            for i in range(5):ring(.2+i*.36,2.8,.36,main if i%2 else white)
            for x in (-.7,0,.7):
                box(x,2.15,0,.14,.72,.14,glass);ball(x,2.67,0,.23,.4,.23,gold)
        else:
            ball(0,1.6,0,2,2,2,glass);ball(0,1.16,0,4,1.04,4,main)
            for i in range(12):
                a=i*np.pi/6
                ball(1.94*np.sin(a),1.16,1.94*np.cos(a),.2,.2,.2,gold)
    ratio=(1+.19*wide-.15*tall)*rng.uniform(.92,1.08)
    for p in parts:
        for k in ('at','size'):p[k][0]*=ratio
    lo,hi=bounds(parts)
    factor=3.55/max(hi-lo)
    for p in parts:
        p['at']=((np.array(p['at'])-(lo+hi)/2)*factor+[0,1.81,0]).tolist()
        p['size']=(np.array(p['size'])*factor).tolist()
    return label,check(dict(actor='none',action='idle',place=find(PLACES,text,'space' if label in ('Пуужин','Сансрын таваг') else 'steppe'),camera='orbit',parts=parts,color=main))

def bounds(parts):
    pos=np.array([p['at'] for p in parts])
    half=np.array([p['size'] for p in parts])/2
    return (pos-half).min(0),(pos+half).max(0)

def svg(spec):
    """Front elevation with per-material highlights, rim and contact shadow."""
    parts=check(spec)['parts']
    lo,hi=bounds(parts)
    unit=820/max((hi-lo)[:2])
    colors=list(dict.fromkeys(p['color'] for p in parts))
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><defs>']
    for i,c in enumerate(colors):
        base=np.array(list(bytes.fromhex(c[1:])))
        def tone(a):return '#'+bytes(np.clip(a,0,255).astype('uint8')).hex()
        out.append(f'<linearGradient id="m{i}" x2="78%" y2="100%"><stop stop-color="{tone(.69*base+79)}"/><stop offset=".43" stop-color="{c}"/><stop offset="1" stop-color="{tone(.66*base)}"/></linearGradient>')
    out.append('</defs><ellipse cx="500" cy="936" rx="300" ry="24" fill="#112039" opacity=".19"/>')
    for p in sorted(parts,key=lambda p:-p['at'][2]):
        x,y,z=p['at']
        x=500+(x-(lo[0]+hi[0])/2)*unit
        y=480-(y-(lo[1]+hi[1])/2)*unit
        w,h,_=np.array(p['size'])*unit
        fill=f'fill="url(#m{colors.index(p["color"])})"'
        if p['shape']=='ball':
            out.append(f'<ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="{h/2}" {fill}/>')
        elif p['shape']=='cone':
            out.append(f'<path d="M{x} {y-h/2} L{x+w/2} {y+h/2} Q{x} {y+h/2+w*.08} {x-w/2} {y+h/2} Z" {fill}/>')
        else:
            r=min(w,h)*(.12 if p['shape']=='box' else .09)
            out.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{r}" {fill}/>')
    return ''.join(out)+'</svg>'

def glb(spec):
    """glTF 2.0 binary, right-handed, one mesh for each independently editable part."""
    from world import mesh
    buf=bytearray()
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
    for i,p in enumerate(check(spec)['parts']):
        verts=mesh(p['shape'])*np.asarray(p['size'])+p['at']
        verts=verts.reshape(-1,3).astype('<f4')
        verts[:,[0,2]]*=-1
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=verts.nbytes,target=34962))
        buf.extend(verts.tobytes())
        doc['accessors'].append(dict(bufferView=i,componentType=5126,count=len(verts),type='VEC3',min=verts.min(0).tolist(),max=verts.max(0).tolist()))
        rgb=[(v/255)**2.2 for v in bytes.fromhex(p['color'][1:])]
        doc['materials'].append(dict(pbrMetallicRoughness=dict(baseColorFactor=rgb+[1],metallicFactor=.12,roughnessFactor=.46)))
        doc['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=i),material=i)]))
        doc['nodes'].append(dict(mesh=i,name=f'{p["shape"]}_{i}'))
        doc['scenes'][0]['nodes'].append(i)
    doc['buffers']=[dict(byteLength=len(buf))]
    data=json.dumps(doc,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    return struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(buf),len(data),b'JSON')+data+struct.pack('<I4s',len(buf),b'BIN\0')+buf
