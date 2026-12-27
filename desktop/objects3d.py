"""Data-only solid assemblies. No generated script, paths or external textures."""
import json,math,re
import local_runtime as rt

SHAPES=['box','sphere','cylinder','cone','torus','capsule','diamond','tube']
PALETTE=['mint','gold','pearl','navy','coral','steel','blue','glass']
PRESETS=['auto','saturn','city','wind','solar','forest','satellite','castle','molecule','custom']
def validate(parts):
    if not isinstance(parts,list) or len(parts)>192:raise ValueError('1–192 эд анги оруулна уу.')
    result=[]
    for p in parts:
        loft=isinstance(p,list) and len(p)==31 and p[0]=='loft'
        curved=isinstance(p,list) and len(p)==19 and p[0]=='profile'
        if not isinstance(p,list) or (not curved and not loft and (len(p) not in (8,11) or p[0] not in SHAPES)) or p[1] not in PALETTE+['soil','meadow','slate','ochre','green','rose']:
            raise ValueError('Хэлбэр, өнгө, координат, хэмжээг шалгана уу.')
        if any(type(v) not in (float,int) or not math.isfinite(v) or abs(v)>1000 for v in p[2:]) or min(p[5:8])<=0:
            raise ValueError('Хэмжээ эерэг, утга нь ±1000 дотор байна.')
        if loft and (min(p[11:])<0 or max(p[11:])>1):raise ValueError('Гадаргууг 0–1 дотор тохируулна уу.')
        if curved and (min(p[11:])<0 or max(p[11:])>1 or max(p[11:])<=0):
            raise ValueError('Муруйн радиусыг 0–1 дотор сонгоно уу.')
        result.append(p)
    return result

def generate(prompt,check):
    if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>320:raise ValueError('3D тайлбараа 1–320 тэмдэгтэд бичнэ үү.')
    if not rt.installed_model():
        return fallback_parts(prompt)
    subject=prompt.casefold().split(' | context:')[0]
    if re.search(r'\b(truck|lorry|машин|автомашин|фургон|тэвш|хүргэлтийн тэрэг|car\b)',subject):
        return vehicle(prompt,check)
    if re.search(r'\b(ваар|лонх|аяга|домбо|данх|хундага|bottle|vase|urn|cup|goblet)',prompt.casefold().split(' | context:')[0]):
        fields={'color':{'type':'string','enum':PALETTE},
                'height':{'type':'number'},
                'radii':{'type':'array','minItems':8,'maxItems':8,'items':{'type':'number'}}}
        schema={'type':'object','properties':fields,'required':list(fields),'additionalProperties':False}
        desc=('Design a surface of revolution. Return height relative to diameter, color and 8 radii '
              'from base to rim at evenly spaced heights. Use positive radii up to 1. Subject: '+prompt)
        curve=rt.infer(desc,schema,check,tokens=320)
        radii=[max(.025,abs(v)) for v in curve['radii']]
        h=max(.3,min(5,abs(curve['height'])))
        return validate([['profile',curve['color'],0,0,0,1,h,1,0,0,0,*[v/max(radii) for v in radii]]])
    fields={'shape':{'type':'string','enum':SHAPES},'color':{'type':'string','enum':PALETTE}}
    fields.update({k:{'type':'number'} for k in 'xyzwhd'})
    part={'type':'object','properties':fields,'required':list(fields),'additionalProperties':False}
    schema={'type':'object','properties':{'parts':{'type':'array','minItems':3,'maxItems':12,'items':part}},'required':['parts'],'additionalProperties':False}
    brief=('Design a 3D model with 5 to 10 connected solids. Y is up. x y z are center positions from -10 to 10. '
           'w h d are positive full sizes. Use symmetry, base, body and small details. Shapes: '+','.join(SHAPES)+
           '. Colors: '+','.join(PALETTE)+'. Example part {"shape":"box","color":"steel","x":0,"y":0,"z":0,"w":4,"h":2,"d":3}. Model: '+prompt)
    raw=rt.infer(brief,schema,check,tokens=1400)['parts']
    if not 3<=len(raw)<=12:raise ValueError('Хэсгийн тоо буруу байна.')
    if len({(p['shape'],p['color'],p['w'],p['h'],p['d']) for p in raw})==1:
        raise ValueError('Давхардсан 3D биетүүд байна. Дүрслэлийг тодруулна уу.')
    return validate([[p['shape'],p['color'],*[max(-50,min(50,p[k])) for k in 'xyz'],*[max(.03,min(50,abs(p[k]))) for k in 'whd']] for p in raw])

def fallback_parts(prompt):
    text=prompt.casefold()
    if re.search(r'\b(truck|lorry|машин|автомашин|фургон|тэвш|хүргэлтийн тэрэг|car\b)', text.split(' | context:')[0]):
        return vehicle_fallback(prompt)
    key=preset(prompt)
    if key=='forest':
        return validate([['cylinder','soil',0,0.2,0,3.2,0.4,3.2],['cone','green',0,1.4,0,2.2,2.2,2.2],['sphere','meadow',0.8,0.35,0.6,0.7,0.4,0.7]])
    if key=='city':
        return validate([['box','navy',-1.4,1.2,0,1.2,2.4,1.2],['box','steel',0.2,1.8,0.2,1.4,3.6,1.3],['box','pearl',1.6,1.0,-0.3,1.1,2.0,1.1]])
    color='blue' if 'цэнхэр' in text or 'blue' in text else 'gold' if 'шар' in text else 'mint'
    return validate([['box',color,0,0.7,0,2.4,1.4,1.6],['cylinder','steel',0,1.7,0,0.7,0.8,0.7],['sphere','pearl',0,2.3,0,0.9,0.9,0.9]])

def vehicle_fallback(prompt):
    return vehicle(prompt+" | fallback", lambda: None) if rt.installed_model() else validate([
        ['box','navy',0,.55,0,4.4,.28,1.93],['box','blue',1.3,1.03,0,1.91,.84,2.05],
        ['box','navy',1.17,1.76,0,1.46,.79,1.92],['cylinder','steel',1.4,.42,1.0,.7,.22,.7,90,0,0],
        ['cylinder','steel',1.4,.42,-1.0,.7,.22,.7,90,0,0],['cylinder','steel',-1.3,.42,1.0,.7,.22,.7,90,0,0],
        ['cylinder','steel',-1.3,.42,-1.0,.7,.22,.7,90,0,0]])

def preset(text):
    if any(k in text.casefold() for k in ('нарны хавтан','нарны эрчим','нарны зай')):return 'solar'
    for key,words in [('satellite','дагуул satellite'),('solar','solar photovoltaic'),('forest','мод ойжуул forest tree'),('saturn','санчир saturn'),('city','хот барилга city'),('wind','салхи сэнс wind'),('castle','цайз ордон castle'),('molecule','атом молекул molecule')]:
        if any(w.startswith(word) for w in text.casefold().split() for word in words.split()):return key
    return ''

def export_glb(key,parts,path):
    import base64,struct,tempfile,os
    from pathlib import Path
    from playwright.sync_api import sync_playwright
    from creative_engine import WEB,browser_path
    if key not in PRESETS[1:] or (key=='custom' and not parts):raise ValueError('3D загвар сонгоно уу.')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=browser_path())
        try:
            page=browser.new_page(offline=True)
            page.set_content('<canvas id="art"></canvas>')
            page.add_script_tag(path=WEB/'scene.js')
            data=base64.b64decode(page.evaluate('args=>window.exportSolid(args)',[key,validate(parts)]))
        finally:browser.close()
    if struct.unpack('<4sII',data[:12])!=(b'glTF',2,len(data)):raise ValueError('3D файл дутуу байна.')
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        dest=Path(tmp)/'model.glb'
        dest.write_bytes(data)
        os.replace(dest,path)
    return path.name


def vehicle(prompt,check):
    """Constrain topology while the director chooses proportions, finish and cargo."""
    options={'paint':['blue','mint','gold','pearl','navy','coral'],
             'load':['parcel','container','empty'],'length':['short','long'],'axles':['2','3']}
    schema={'type':'object','properties':{k:{'type':'string','enum':v} for k,v in options.items()},
            'required':list(options),'additionalProperties':False}
    choice=rt.infer('Pick the paint, payload, length and axle count of this vehicle: '+prompt,schema,check,tokens=150)
    text=prompt.casefold().split(' | context:')[0]
    paint=choice['paint']
    for word,c in [('цэнхэр','blue'),('blue','blue'),('улаан','coral'),('red ','coral'),('шар','gold'),
                   ('цагаан','pearl'),('ногоон','mint'),('хөх','navy')]:
        if word in text:paint=c
    truck=bool(re.search('truck|ачааны|тэвш|хүргэлт|фургон|lorry',text))
    long=choice['length']=='long' and truck
    cargo='container' if re.search('box body|container|чингэлэг',text) else choice['load']
    axles=3 if long and choice['axles']=='3' and not re.search('four|дөрвөн|4 wheel',text) else 2
    length=(3.45 if long else 2.7) if truck else 2.2
    parts=[]
    def box(color,x,y,z,w,h,d):
        parts.append(['box',color,x,y,z,w,h,d])
    box('navy',0,.55,0,2+length,.28,1.93)
    cab=length/2
    box(paint,cab,1.03,0,1.91,.84,2.05)
    box('navy',cab-.13,1.76,0,1.46,.79,1.92)
    box(paint,cab-.13,2.19,0,1.63,.16,2.04)
    box('glass',cab+.61,1.78,0,.055,.57,1.75)
    box('steel',cab+.99,.62,0,.16,.22,2.13)
    for j in range(3):box('navy',cab+.962,.91+.115*j,0,.05,.062,1.08)
    for side in [-1,1]:
        box('glass',cab-.11,1.79,side*.97,1.13,.56,.055)
        box('steel',cab-.54,1.23,side*1.037,.24,.064,.038)
        box('gold',cab+.966,1.09,side*.79,.07,.25,.34)
        box('coral',-1-length/2,.73,side*.8,.07,.16,.26)
        box('navy',cab+.42,1.8,side*1.13,.16,.3,.14)
        box('steel',cab+.42,1.68,side*1.04,.06,.05,.24)
    rear=-length/2-.32
    if truck:
        box('steel',-1,.82,0,length,.24,2.12)
        if cargo=='container':
            box('pearl',-1,1.73,0,length-.12,1.6,2.02)
            for side in [-1,1]:
                box(paint,-1,1.34,side*1.024,length-.16,.22,.045)
                for j in range(6):
                    box('steel',-1+(j/5-.5)*(length-.24),1.94,side*1.02,.035,1.01,.04)
            box(paint,-1,2.54,0,length,.1,2.09)
        else:
            for side in [-1,1]:box(paint,-1,1.06,side, length,.33,.14)
            if cargo=='parcel':
                for i in range(2):
                    for j in (-1,1):
                        x=-1+(i-.5)*length*.45
                        box('gold',x,1.38,j*.44,length*.42,.88,.84)
                        box('pearl',x,1.38,j*.44,.16,.9,.855)
    else:
        box(paint,-1,1,0,length,.85,2.04)
        box('navy',-.61,1.73,0,1.44,.78,1.92)
        box(paint,-.61,2.19,0,1.46,.16,2.04)
    for x in [cab+.14,rear]+([rear+1.06] if axles==3 else []):
        for side in [-1,1]:
            for col,r,depth,z in [('navy',1.02,.36,1.01),('steel',.68,.055,1.2),('pearl',.42,.06,1.24),(paint,.2,.065,1.28)]:
                parts.append(['cylinder',col,x,.51,side*z,r,depth,r,90,0,0])
    return validate(parts)


def sculpt(prompt,check):
    """Each section describes a center and two radii, never executable code."""
    if not isinstance(prompt,str) or not 1<=len(prompt.strip())<=320:
        raise ValueError('Дүрслэлийн тайлбарыг шалгана уу.')
    if not rt.installed_model():
        return fallback_parts(prompt)
    def vector(n):
        return dict(type='array',items={'type':'number'},minItems=n,maxItems=n)
    fields={'color':dict(type='string',enum=PALETTE),'center':vector(3),'size':vector(3),
            'rotation':vector(3),'sections':dict(type='array',items=vector(4),minItems=5,maxItems=5)}
    part=dict(type='object',properties=fields,required=list(fields),additionalProperties=False)
    schema=dict(type='object',properties={'surfaces':dict(type='array',items=part,minItems=1,maxItems=6)},
                required=['surfaces'],additionalProperties=False)
    brief=('Sculpt a coherent 3D subject from 1 to 6 distinct connected curved surfaces. '
           'Each has center [x,y,z], positive size [width,height,depth] in scene units, rotation [x,y,z] in degrees. '
           'Y up. Each surface has five cross sections bottom to top. Each [centerX,centerZ,width,depth] '
           'uses percentages 0 to 100, 50 means centered. Vary the widths and centers to follow the actual silhouette. '
           'Colors: '+','.join(PALETTE)+'. Subject: '+prompt)
    parts=[]
    for item in rt.infer(brief,schema,check,tokens=1950)['surfaces']:
        check()
        knots=[round(max(0,min(100,x))/100,4) for row in item['sections'] for x in row]
        if len(knots)!=20 or max(knots[2::4])<.05 or max(knots[3::4])<.05:
            raise ValueError('Гадаргууны өргөн эсвэл гүн хэт бага байна.')
        p=['loft',item['color'],*item['center'],*[max(.01,abs(x)) for x in item['size']],*item['rotation'],*knots]
        if p not in parts:parts.append(p)
    if not parts:raise ValueError('Гадаргуу үүссэнгүй. Тайлбараа тодруулна уу.')
    return validate(parts)
