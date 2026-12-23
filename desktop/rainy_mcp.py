"""Local stdio transport. Never execute client code or accept filesystem paths."""
import json, os, re, subprocess, sys, uuid, tempfile, math
from pathlib import Path
BASE=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
ROOT=Path(os.getenv('LOCALAPPDATA',Path.home()))/'RainyExplain'/'MCP'
VERSIONS=('2024-11-05','2025-03-26','2025-06-18','2025-11-25')
def write(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
    tmp.replace(path)
def configure():
    server=dict(command=str(BASE/'runtime/python/python.exe'),args=['-I','-X','utf8',str(BASE/'rainy_mcp.py')])
    data=dict(mcpServers={'rainy':server})
    for name in ('Claude/claude_desktop_config.json','Gemini/.gemini/settings.json'):
        write(ROOT/name,data)
    write(ROOT/'ChatGPT/plugin.json',dict({'$schema':'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'},name='rainy-explain',version='6.0.0',description='Local Mongolian video studio',extensions={'com.openai':{'requires_local_executor':True}}))
    write(ROOT/'ChatGPT/mcp.json',dict({'$schema':'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json'},mcpServers={'rainy':dict(server,type='stdio')}))
    if (BASE/'MCP.md').exists():(ROOT/'MCP.md').write_bytes((BASE/'MCP.md').read_bytes())
    return ROOT

def obj(**props):
    return dict(type='object',properties=props,required=list(props),additionalProperties=False)
def string(n):return dict(type='string',minLength=1,maxLength=n)
scene=obj(text=string(155))
scene['properties'].update(prompt=string(500),parts=dict(type='array',maxItems=64,items=dict(type='array',minItems=8,maxItems=31,items={'type':['string','number']}),description='[shape,color,x,y,z,width,height,depth] optional rotation degrees rx,ry,rz. shape box sphere cylinder cone torus capsule diamond tube. loft requires rotation plus five [centerX,centerZ,width,depth] flattened 0..1 profiles. color mint gold pearl navy coral steel blue glass soil meadow slate ochre green rose.'))
def vectors(items):
    if not isinstance(items,list) or len(items)>64:raise ValueError('Too many polygons')
    for poly in items:
        if set(poly)!={'points','dx','dy','color'} or not re.fullmatch('#[0-9A-Fa-f]{6}',poly['color']):raise ValueError('Invalid polygon')
        pts=poly['points']
        if not isinstance(pts,list) or not 3<=len(pts)<=64:raise ValueError('Invalid polygon size')
        for pair in pts+[[poly['dx'],poly['dy']]]:
            if not isinstance(pair,list) or len(pair)!=2 or any(type(x) not in (int,float) or not -1000<=x<=1000 for x in pair):raise ValueError('Invalid point')
    return items
num=dict(type='number',minimum=-1000,maximum=1000)
points=dict(type='array',minItems=3,maxItems=64,items=dict(type='array',minItems=2,maxItems=2,items=num))
scene['properties']['vectors']=dict(type='array',description='Custom animated polygons over landscape, coordinates in thousandths of frame, dx and dy are end offsets. Use #RRGGBB. Excludes 3D parts.',maxItems=64,items=obj(color=string(7),points=points,dx=num,dy=num))
scene['properties']['camera']=dict(type='array',maxItems=32,description='Sorted [timePercent,panX,panY,zoomPercent] keys, pan -100..100 and zoom 100..250.',items=dict(type='array',minItems=4,maxItems=4,items={'type':'integer'}))
scene['properties']['movement']=dict(type='string',enum=['still','drive','rise','fall','spin','fly'])
schema=obj(title=string(80),scenes=dict(type='array',minItems=1,maxItems=30,items=scene))
TOOLS=[dict(name='rainy_project',description='Create editable Mongolian scenes locally. Use Cyrillic narration. Include custom parts for 3D or a visual prompt for illustration.',inputSchema=schema),
       dict(name='rainy_render',description='Create a new editable project and render a local MP4 with offline narration.',inputSchema=schema),
       dict(name='rainy_status',description='Check one returned job ID.',inputSchema=obj(job=string(32)))]
def line(v,n):
    if not isinstance(v,str) or not 0<len(v)<=n or len(v.splitlines())!=1 or not any(x.isalnum() for x in v):raise ValueError('Invalid text')
    return v.strip()
def validate(a):
    if set(a)!={'title','scenes'} or not isinstance(a['scenes'],list) or not 1<=len(a['scenes'])<=30:raise ValueError('Invalid project')
    line(a['title'],80)
    for s in a['scenes']:
        if set(s)-{'text','parts','prompt','vectors','camera','movement'}:raise ValueError('Unknown field')
        line(s['text'],155)
        if 'prompt' in s:line(s['prompt'],500)
        if 'movement' in s and s['movement'] not in scene['properties']['movement']['enum']:raise ValueError('Invalid action')
        keys=s.get('camera',[])
        if not isinstance(keys,list) or len(keys)>32:raise ValueError('Invalid camera')
        last=-1
        for key in keys:
            if not isinstance(key,list) or len(key)!=4 or any(type(n)!=int for n in key):raise ValueError('Invalid keyframe')
            t,x,y,z=key
            if not last<t<=100 or abs(x)>100 or abs(y)>100 or not 100<=z<=250:raise ValueError('Invalid camera bounds')
            last=t
        parts=s.get('parts',[])
        if vectors(s.get('vectors',[])) and parts:raise ValueError('Choose 2D or 3D')
        if not isinstance(parts,list) or len(parts)>64:raise ValueError('Invalid parts')
        for p in parts:
            if not isinstance(p,list) or len(p) not in (8,11,31) or any(type(n) not in (int,float) or not math.isfinite(n) or abs(n)>1000 for n in p[2:]):raise ValueError('Invalid coordinates')
            if p[0] not in 'box sphere cylinder cone torus capsule diamond tube loft'.split() or p[1] not in 'mint gold pearl navy coral steel blue glass soil meadow slate ochre green rose'.split() or min(p[5:8])<=0 or (p[0]=='loft')!=(len(p)==31):raise ValueError('Invalid part')
    return a
def folder(job):
    if not re.fullmatch('[0-9a-f]{32}',job):raise ValueError('Invalid job')
    return ROOT/job
def call(name,args):
    if name=='rainy_status':return json.loads((folder(args['job'])/'status.json').read_text('utf8'))
    if name not in ('rainy_project','rainy_render'):raise ValueError('Unknown tool')
    validate(args)
    job=uuid.uuid4().hex
    d=folder(job)
    status=dict(job=job,state='queued')
    write(d/'input.json',dict(project=args,render=name=='rainy_render'))
    write(d/'status.json',status)
    subprocess.Popen([str(BASE/'RAINY-Video-Studio.exe'),'--mcp-render',job],cwd=BASE,
        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return status
def render_job(job):
    d=folder(job)
    status=dict(job=job,state='working')
    write(d/'status.json',status)
    try:
        from workspace import Session,fresh,normalize
        import generation
        req=json.loads((d/'input.json').read_text('utf8'))
        a=validate(req['project'])
        doc=fresh(a['title'],[s['text'] for s in a['scenes']])
        for s,r in zip(doc['scenes'],a['scenes']):
            if r.get('vectors'):s.update(vectors=r['vectors'])
            if r.get('parts'):s.update(model3d='custom',parts=r['parts'])
            if r.get('prompt'):s.update(visualPrompt=r['prompt'])
        doc['size']=[1280,720]
        import scene58
        for i,(s,brief) in enumerate(zip(doc['scenes'],scene58.context(doc))):
            s['camera']=a['scenes'][i].get('camera') or scene58.camera(brief,i)
            if a['scenes'][i].get('movement'):s['action58']=a['scenes'][i]['movement']
            if not s.get('parts') and not s.get('vectors'):
                pieces=scene58.landscape(brief,doc['title'])
                if pieces:s.update(model3d='custom',parts=pieces,environment='forest')
        doc=normalize(doc)
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(Path(tmp))
            for i,path in generation.generate(session,doc,{},'art'):
                doc['scenes'][i].update(picture=path,aiArt=True)
            doc=session.validate(doc)
            write(d/'project.rainy',doc)
            status.update(project=str(d/'project.rainy'))
            write(d/'status.json',status)
            if req['render']:
                session.export(doc,d/'video.mp4','auto-film')
                status.update(video=str(d/'video.mp4'))
        status.update(state='done')
    except Exception as e:status.update(state='error',reason=str(e)[:240])
    write(d/'status.json',status)
def dispatch(q):
    if not isinstance(q,dict):return dict(jsonrpc='2.0',id=None,error=dict(code=-32600,message='Invalid request'))
    if 'id' not in q:return
    r=dict(jsonrpc='2.0',id=q['id'])
    m=q.get('method')
    p=q.get('params') or {}
    if m=='initialize':
        v=p.get('protocolVersion')
        r['result']=dict(protocolVersion=v if v in VERSIONS else VERSIONS[-1],capabilities=dict(tools={}),serverInfo=dict(name='rainy',version='6.0.0'))
    elif m=='ping':r['result']={}
    elif m=='tools/list':r['result']=dict(tools=TOOLS)
    elif m=='tools/call':
        try:t=json.dumps(call(p['name'],p['arguments']),ensure_ascii=False);bad=False
        except Exception as e:t=str(e);bad=True
        r['result']=dict(content=[dict(type='text',text=t)],isError=bad)
    else:r['error']=dict(code=-32601,message='Unknown method')
    return r
if __name__=='__main__':
    for raw in sys.stdin.buffer:
        try:response=dispatch(json.loads(raw))
        except Exception:response=dict(jsonrpc='2.0',id=None,error=dict(code=-32700,message='Invalid JSON'))
        if response is not None:print(json.dumps(response),flush=True)
