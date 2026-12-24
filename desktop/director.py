"""Offline character n-gram centroid model and frame-accurate motion export."""
import base64, math, re, zipfile
from contextlib import contextmanager
from collections import Counter
from pathlib import Path
from functools import lru_cache
from io import BytesIO
import numpy as np
from PIL import Image, ImageOps
from cinetic_motion import sweep

HOME=Path(__file__).resolve().with_name('web')
MODES={'rainy-mix':3,'rainy-2d':1,'rainy-3d':2}
# One labelled document per asset class, in Rainy Objects 3.5 order.
CORPUS="""пуужин сансар хөөрөх нислэг од эрхэс rocket space launch шинжлэх ухаан одон орон гариг astronomy planet
робот хиймэл оюун ухаан автоматжуулалт технологи компьютер программ robot ai сервер сүлжээ өгөгдөл алгоритм кибер аюулгүй байдал software server network database algorithm cybersecurity
камер кино зураг бичлэг дуран видео бүтээл camera photo video
монгол гэр нүүдэлчин хөдөө уламжлал тал нутаг ger yurt түүх эзэнт гүрэн соёл иргэншил history empire civilization
байшин байр орон сууц үл хөдлөх хөрөнгө барилга хаус house home
бэлэг баяр хямдрал урамшуулал худалдаа захиалга gift discount бүтээгдэхүүн маркетинг борлуулалт бизнес хэрэглэгч product marketing sales business
кофе цай өглөө кафе аяга ундаа coffee tea
мод ой байгаль ургамал ногоон навч экологи tree forest
машин авто тээвэр хүргэлт жолоо аялал зам хурд car delivery
утас гар утас апп татах дэлгэц холбоо цахим phone mobile app интерфэйс программ хангамж хэрэглүүр dashboard interface application
цамхаг өндөр хот оффис нийслэл tower city эдийн засаг компани байгууллага economy enterprise company
мөөг хөрс хүнс мөөгөнцөр mushroom
сүрчиг үнэр гоо сайхан арьс гоёл perfume beauty
хөгжим дуу хоолой яриа сонсох чанга яригч audio music voice
бялуу төрсөн өдөр амттан талх нарийн боов cake birthday
нисдэг таваг харь гараг сансрын хөлөг ufo alien""".splitlines()

def features(s):
    return Counter(w[i:i+n] for word in re.findall(r'[^\W\d_]+',s.casefold())
                   for w in ['^'+word+'$'] for n in (3,4,5) for i in range(len(w)-n+1))

@lru_cache(maxsize=1)
def train():
    docs=[features(x) for x in CORPUS]
    df=Counter(k for d in docs for k in d)
    idf={k:math.log((1+len(docs))/(1+v))+1 for k,v in df.items()}
    def vector(text):
        f=features(text)
        a=np.array([f[k]*v for k,v in idf.items()],dtype=np.float32)
        return a/max(float(np.linalg.norm(a)),1e-6)
    return vector,np.stack([vector(x) for x in CORPUS])

def predict(title,text):
    if re.search(r'\b(?:робот\w*|robot\w*)\b',text,re.I):
        return 2
    encode,weights=train()
    scores=weights@(encode(text)+.4*encode((text.split() or [''])[0])+.12*encode(title))
    return int(scores.argmax())+1 if scores.max()>.075 else 0

def plan(title,line,i,mode,frames):
    obj=predict(title,line)
    metric=re.search(r'\d+(?:[.,]\d+)?\s*(?:%|₮|км|кг|°C)',line)
    if not metric and not re.search(r'түүх|он цаг|history|timeline', title+' '+line, re.I):
        metric=re.search(r'\d+(?:[.,]\d+)?',line)
    use3=mode==2 or (mode==3 and not metric and (obj or i%2==0))
    move='rise' if obj in (1,8,11) else 'drive' if obj==9 else 'float' if obj in (2,16) else 'turn'
    if re.search('эрг|тойр',line.casefold()):move='turn'
    length=min(22,max(2,frames*.4))
    phases=[sweep(f+1,[length*.62,length*.85,length],length*.62,attack=.3).round(5).tolist() for f in range(math.ceil(length))]
    return dict(text=line,obj=obj,metric=metric.group().strip() if metric else '',three=bool(use3),
                move=move,frames=frames,phases=phases)

@contextmanager
def motion_frames(title,lines,lengths,mode,pictures,size,fade,scenes,captions):
    """Use the editor's own offline browser, audio clock and normalised scene data."""
    from creative_engine import browser_path,picture_data,validate_plan
    from playwright.sync_api import sync_playwright
    width,height=size
    duration=sum(lengths)/30
    meta=validate_plan({'scenes':scenes},len(lines)) if scenes else [{} for _ in lines]
    with sync_playwright() as pw, zipfile.ZipFile(HOME/'objects.zip') as assets:
        browser=pw.chromium.launch(executable_path=browser_path(),args=['--enable-unsafe-swiftshader'])
        try:
            page=browser.new_page(offline=True,viewport={'width':width,'height':height})
            page.set_content(f'''<!doctype html><style>*{{margin:0}}</style>
            <main data-composition-id="rain" data-width="{width}" data-height="{height}" data-fps="30" data-duration="{duration}">
            <canvas id="art" class="clip" data-start="0" data-duration="{duration}" data-track-index="1" width="{width}" height="{height}"></canvas></main>''')
            for name in ('scene.js','runtime.js'):
                page.add_script_tag(path=HOME/name)
            page.wait_for_function('window.__playerReady',timeout=15000)
            page.evaluate('args=>window.setup(...args)',[title,len(lines),fade])
            index=-1
            next_frame=0
            def frame(n):
                nonlocal index,next_frame
                if n==next_frame:
                    index+=1
                    i=index
                    next_frame+=lengths[i]
                    shot=plan(title,lines[i],i,mode,lengths[i])
                    item=meta[i]
                    shot.update(accent=item.get('accent'),heading=item.get('title') or title)
                    if not captions:
                        shot.update(text=item.get('title') or title,heading=title)
                    shot['move']={'orbit':'orbit','route':'drive','waves':'float','flow':'rise',
                                  'product':'turn'}.get(item.get('effect'),shot['move'])
                    from objects3d import preset
                    model=(scenes or [{} for _ in lines])[i]
                    from scene58 import motion
                    shot['action58']=model.get('action58') or motion(model.get('visualPrompt') or lines[i])
                    shot['camera']=model.get('camera',[])
                    if 'filmCount' in model:
                        shot.update(filmCount=model['filmCount'],filmIndex=model['filmIndex'])
                    key=model.get('model3d','auto')
                    if key=='auto':key=preset(lines[i]) if not shot['metric'] else ''
                    if key and mode!=1 and not pictures.get(i):
                        shot.update(three=True,model=key,parts=model.get('parts',[]))
                        if key=='custom':
                            shot['environment']=model.get('environment') or preset(lines[i]) or preset(title)
                    elif pictures.get(i):
                        shot.update(three=False,image=picture_data(pictures[i]))
                        if model.get("aiArt"):
                            shot.update(fullArt=True,vectors=model.get('vectors',[]), caption=lines[i] if captions else "")
                            brief=model.get("visualPrompt") or lines[i]
                            shot["travel"]=-1 if re.search("холдо|ухар|цааш",brief,re.I) else 1
                            shot["pan"]=1 if re.search("баруун|давхи|нис|хурд",brief,re.I) else -1 if "зүүн" in brief else 0
                    elif shot['obj'] and (shot['three'] or not shot['metric']):
                        ext='GLB' if shot['three'] else 'SVG'
                        name=next(x for x in assets.namelist() if x.startswith(f"{ext}/{shot['obj']:02}-"))
                        mime='model/gltf-binary' if shot['three'] else 'image/svg+xml'
                        shot['image']='data:'+mime+';base64,'+base64.b64encode(assets.read(name)).decode()
                    page.evaluate('args=>window.loadShot(...args)',[shot,i])
                data=page.evaluate('''n=>{const p=window.__player;p.seek(n/30);
                    return window.paint(Math.round(p.getTime()*30))}''',n)
                return base64.b64decode(data)
            yield frame
        finally:
            browser.close()
