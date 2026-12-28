"""Package the 133 original deterministic scenes into a self-contained offline editor."""
from app.vector import localize
from app.bundle import bundle
from pathlib import Path
import json, base64, re, posixpath, math, gzip, collections
from desktop.mongolian import LATIN_WORDS
E=Path("engine")
A=Path("app")
def b64(data):
    return base64.b64encode(data).decode()
def pack(v):
    return b64(gzip.compress(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
def words(s):
    return re.findall(r'[a-zа-яёөү0-9]+',s.lower())
def features(s):
    for w in words(s):
        if len(w)<2:continue
        yield '='+w
        for n in (3,4):
            for i in range(len(w)+2-n):
                yield ('^'+w)[i:i+n]
def train(rows):
    # Sparse, quantized TF-IDF centroid classifier. Each class has a Mongolian
    # name, search phrases and an example script as its training documents.
    docs=[]
    freq=collections.Counter()
    for row in rows:
        doc=collections.Counter()
        for s,weight in zip((row['title'],row['tags'],row['text']),(4,3,1)):
            for k in set(features(s)): doc[k]+=weight
        docs.append(doc)
        freq.update(doc.keys())
    vocab={}
    for k,v in sorted(freq.items()):
        idf=math.log((1+len(rows))/(v+1))+.25
        vocab[k]=[round(idf*20)]
    for i,d in enumerate(docs):
        vec={k:vocab[k][0]*w*(1.65 if k[0]=='=' else 1) for k,w in d.items()}
        norm=sum(w*w for w in vec.values())**.5
        for k,w in vec.items():vocab[k].extend((i,round(1024*w/norm)))
    return vocab
def module_key(p):
    return 'rainy-'+posixpath.basename(p).replace('.js','')
def imports(src,path):
    def rewrite(m):
        key=m.group(2)
        if key=='three': key='/node_modules/three/build/three.module.js'
        if key.startswith('.'): key=posixpath.normpath(posixpath.join(posixpath.dirname(path),key))
        assert key in modpaths,(key,path)
        return m[1]+module_key(key)+m[3]
    return re.sub(r"""(\bfrom\s*['"])(three|(?:\.{1,2}/|/)[\w/.\-]+\.js)(["'])""",rewrite,src)
three=E/'node_modules/three'
modpaths={'/'+p.relative_to(E).as_posix():p for p in [*(E/'core/runtime').glob('*.js'),three/'build/three.module.js',
    *[three/'examples/jsm'/f for f in ('environments/RoomEnvironment.js','geometries/RoundedBoxGeometry.js','loaders/GLTFLoader.js','loaders/DRACOLoader.js','objects/MarchingCubes.js','utils/BufferGeometryUtils.js')]]}
modules={}
for key,p in modpaths.items():
    src=p.read_text(encoding='utf8')
    if key.endswith('/stage.js'):
        src=src.replace('this.aspect = parseAspectParam(params.get("aspect")','this.aspect = parseAspectParam(window.rainyAspect').replace('this.captureMode = params.get("capture") === "1"','this.captureMode = true')
        src=src.replace('const str = String(text ?? "");','const str = window.mnLabel(String(text ?? ""),opts.role,opts.size);')
        src=src.replace('this.frameTexts = [];','this.frameTexts = []; window.rainyBeat=this.currentTime/this.meta.duration;')
    if key.endswith('/cinema.js'):
        src=src.replace('export function drawStyledCaptions(stage, t, cues, stylePreset = "cinema_yellow", opts = {}) {','export function drawStyledCaptions(stage, t, cues, stylePreset = "cinema_yellow", opts = {}) {return;')
    if key.endswith('/physical-world.js'):
        src=src.replace('export function drawPhysicalCaption(st, text, preset, opts = {}) {','export function drawPhysicalCaption(st, text, preset, opts = {}) {return;')
    modules[module_key(key)]=imports(src,key)
assert len(modules)==len(modpaths)
modules['rainy-three-core']=modules['rainy-three.module']
# Template animation controls its own world. Apply authoring offsets just for a draw.
modules['rainy-three.module']="""
export * from "rainy-three-core";
import * as T from "rainy-three-core";
export class WebGLRenderer extends T.WebGLRenderer {
  constructor(...args){
    super(...args);
    const render=this.render.bind(this);
    this.render=(scene,cam)=>{
      if(!window.rainFrame || !scene?.isScene || this.getRenderTarget())return render(scene,cam);
      return window.rainFrame(scene,cam,()=>render(scene,cam));
    };
  }
}
"""
scenes={}
rows=[]
previews=json.loads((A/'previews.json').read_text()) if (A/'previews.json').exists() else {}
metadata={}
for p in (E/'styles').glob('*/style.json'):
    o=json.loads(p.read_text(encoding='utf8'))
    assert o['id']==p.parent.name
    metadata[o['order']]=o
for line in (A/'mn.txt').read_text(encoding='utf8').splitlines():
    num,title,txt,tags=line.split('|')
    i=int(num)
    assert i==len(rows)+1 and len(re.findall(r'[.!?]',txt))==4,(i,txt)
    o=metadata[i]
    sid=o['id']
    p=E/'styles'/sid/'demo/index.html'
    scene=p.read_text(encoding='utf8')
    scene=re.sub('<script type="importmap">.*?</script>','',scene,flags=re.S)
    scene=re.sub('<title>.*?</title>','<title>'+title+'</title>',scene)
    scene=scene.replace('lang="en"','lang="mn"')
    scene=re.sub(r'new URLSearchParams\((?:window\.)?location.search\)',"new URLSearchParams('capture=1&nocap=1&hud=0')",scene)
    if i==133:
        data=b64((p.parent/'assets/orbital-relay.glb').read_bytes())
        scene=scene.replace('./assets/orbital-relay.glb','data:model/gltf-binary;base64,'+data)
    if '<head>' not in scene:
        scene=scene.replace('<html lang="mn">','<html lang="mn"><head>').replace('<body>','</head><body>')
    assert '<head>' in scene and '<script type="module">' in scene
    scene=imports(scene,'/'+p.relative_to(E).as_posix())
    assert 'from "/core/' not in scene and 'from "three"' not in scene
    scenes[sid]=localize(i,scene)
    preview=Path('verified-previews')/f'{i:03}.webp'
    rows.append(dict(i=i,id=sid,title=title,text=txt,tags=tags,cat=int(o['station'][:2]),duration=o['duration'],colors=o['palette'],image=previews.get(str(i)) or (b64(preview.read_bytes()) if preview.exists() else '')))
assert len(scenes)==len(rows)==len(metadata)==133
model=train(rows)
out=Path('out')
out.mkdir(exist_ok=True)
glossary=dict(line.split('=',1) for line in (A/'glossary.txt').read_text(encoding='utf8').splitlines() if line)
payload=pack(dict(glossary=glossary,catalog=rows,modules=modules,scenes=scenes,model=model,latin=LATIN_WORDS))
html=(A/'editor.html').read_text(encoding='utf8')
html=html.replace('/*STYLE*/',(A/'style.css').read_text(encoding='utf8'))
js=bundle()+'\n'+'\n'.join((A/f).read_text(encoding='utf8') for f in ('motion.js','labels.js','movie.js','formats.js','draw.js','planner.js','compositor.js','studio.js','cut.js','effects.js','director.js','spatial.js','assist.js','pro.js','editor.js'))
js=js.replace('async function boot(){',(A/'bridge.js').read_text(encoding='utf8')+'\nasync function boot(){')
html=html.replace('/*APP*/',js.replace('</script>','<\\/script>')).replace('@PAYLOAD@',payload)
html=html.replace('@LICENSE@','\n'.join(p.read_text(encoding='utf8') for p in (E/'LICENSE',three/'LICENSE',Path('THIRD_PARTY.md'))))
dest=out/'Rainy-Explain-MN.html'
dest.write_text(html,encoding='utf8')
print('Templates:',len(rows),'Previews:',sum(bool(x['image']) for x in rows),'Features:',len(model),'Size:',dest.stat().st_size)
