"""Offline character n-gram centroid model and frame-accurate motion export."""
import base64, json, math, os, re, shutil, subprocess, sys, time, zipfile
from collections import Counter
from pathlib import Path
from functools import lru_cache
from io import BytesIO
import numpy as np
from PIL import Image, ImageOps
from cinetic_motion import sweep

HOME=(Path(sys.executable) if getattr(sys,'frozen',False) else Path(__file__)).resolve().parent/'motion'
MODES=['Сонгодог','AI · 2D','AI · 3D','AI · Хосолсон']
# One labelled document per asset class, in Rainy Objects 3.5 order.
CORPUS="""пуужин сансар хөөрөх нислэг од эрхэс rocket space launch
робот хиймэл оюун ухаан автоматжуулалт технологи компьютер программ robot ai
камер кино зураг бичлэг дуран видео бүтээл camera photo video
монгол гэр нүүдэлчин хөдөө уламжлал тал нутаг ger yurt
байшин байр орон сууц үл хөдлөх хөрөнгө барилга хаус house home
бэлэг баяр хямдрал урамшуулал худалдаа захиалга gift discount
кофе цай өглөө кафе аяга ундаа coffee tea
мод ой байгаль ургамал ногоон навч экологи tree forest
машин авто тээвэр хүргэлт жолоо аялал зам хурд car delivery
утас гар утас апп татах дэлгэц холбоо цахим phone mobile app
цамхаг өндөр хот оффис нийслэл tower city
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
    encode,weights=train()
    scores=weights@(encode(text)+.4*encode(text.split()[0])+.12*encode(title))
    return int(scores.argmax())+1 if scores.max()>.075 else 0

def plan(title,line,i,mode,frames):
    obj=predict(title,line)
    metric=re.search(r'\d+(?:[.,]\d+)?\s*(?:%|₮|км|кг|°C)?',line)
    use3=mode==2 or (mode==3 and not metric and (obj or i%2==0))
    move='rise' if obj in (1,8,11) else 'drive' if obj==9 else 'float' if obj in (2,16) else 'turn'
    if re.search('эрг|тойр',line.casefold()):move='turn'
    length=min(22,max(2,frames*.4))
    phases=[sweep(f+1,[length*.62,length*.85,length],length*.62,attack=.3).round(5).tolist() for f in range(math.ceil(length))]
    return dict(text=line,obj=obj,metric=metric.group().strip() if metric else '',three=bool(use3),
                move=move,frames=frames,phases=phases)

def export(root,title,lines,lengths,mode,pictures,size,fade,cmd,check,progress):
    node=HOME/'node.exe' if (HOME/'node.exe').exists() else shutil.which('node')
    if not node or not (HOME/'scene.js').exists():
        raise RuntimeError('Хөдөлгөөний багц дутуу байна. Сонгодог горимыг сонгоно уу.')
    shots=[]
    with zipfile.ZipFile(HOME/'objects.zip') as z:
        for i,(line,count) in enumerate(zip(lines,lengths)):
            s=plan(title,line,i,mode,count)
            if pictures.get(i):
                with Image.open(pictures[i]) as im:
                    im=ImageOps.exif_transpose(im).convert('RGBA')
                    im.thumbnail((1600,1600))
                    buf=BytesIO();im.save(buf,'PNG')
                s.update(three=False,image='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())
            elif s['obj'] and (s['three'] or not s['metric']):
                ext='GLB' if s['three'] else 'SVG'
                name=next(n for n in z.namelist() if n.startswith(f"{ext}/{s['obj']:02}-"))
                mime='model/gltf-binary' if s['three'] else 'image/svg+xml'
                s['image']='data:'+mime+';base64,'+base64.b64encode(z.read(name)).decode()
            shots.append(s)
    job=root/'job.json'
    job.write_text(json.dumps(dict(title=title,shots=shots,size=size,fade=fade),ensure_ascii=False),encoding='utf8')
    log=root/'errors.txt'
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    with log.open('wb') as err,subprocess.Popen([node,HOME/'capture.mjs',job],stdout=subprocess.PIPE,stderr=err,creationflags=flags) as browser:
        try:
            with subprocess.Popen(cmd,stdin=browser.stdout,stderr=err,creationflags=flags) as enc:
                browser.stdout.close()
                try:
                    last=time.monotonic();done=0
                    while browser.poll() is None:
                        check()
                        try:n=int((root/'progress').read_text())
                        except (OSError,ValueError):n=done
                        if n>done:
                            done=n;last=time.monotonic();progress(24+74*n/sum(lengths))
                        if enc.poll() is not None or time.monotonic()-last>180:
                            raise RuntimeError('Видео боловсруулалт зогслоо.')
                        time.sleep(.1)
                    if browser.returncode or enc.wait(120):
                        raise RuntimeError(log.read_text(errors='replace',encoding='utf8')[-1000:])
                finally:
                    if enc.poll() is None:enc.kill()
        finally:
            if browser.poll() is None:
                if os.name=='nt':subprocess.run(['taskkill','/T','/F','/PID',str(browser.pid)],creationflags=flags)
                else:browser.terminate()
