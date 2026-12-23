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
        curved=isinstance(p,list) and len(p)==19 and p[0]=='profile'
        if not isinstance(p,list) or (not curved and (len(p) not in (8,11) or p[0] not in SHAPES)) or p[1] not in PALETTE:
            raise ValueError('Хэлбэр, өнгө, координат, хэмжээг шалгана уу.')
        if any(type(v) not in (float,int) or not math.isfinite(v) or abs(v)>1000 for v in p[2:]) or min(p[5:8])<=0:
            raise ValueError('Хэмжээ эерэг, утга нь ±1000 дотор байна.')
        if curved and (min(p[11:])<0 or max(p[11:])>1 or max(p[11:])<=0):
            raise ValueError('Муруйн радиусыг 0–1 дотор сонгоно уу.')
        result.append(p)
    return result

def generate(prompt,check):
    if not rt.installed_model():raise ValueError('Qwen олдсонгүй. Загвар эсвэл эд анги засах горим сонгоно уу.')
    if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>320:raise ValueError('3D тайлбараа 1–320 тэмдэгтэд бичнэ үү.')
    if re.search(r'\b(ваар|лонх|аяга|домбо|данх|хундага|bottle|vase|urn|cup|goblet)',prompt.casefold().split(' | Context:')[0]):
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
    return validate([[p['shape'],p['color'],*[max(-50,min(50,p[k])) for k in 'xyz'],*[max(.03,min(50,abs(p[k]))) for k in 'whd']] for p in raw])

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
