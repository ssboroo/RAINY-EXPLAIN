"""Offline end-to-end test with the installed stdio host and installed Windows executable."""
import json,sys,subprocess,time,shutil
from pathlib import Path
home=Path(sys.argv[1])
cmd=[str(home/'runtime/python/python.exe'),'-I','-X','utf8',str(home/'rainy_mcp.py')]
def call(name,args):
    req=[dict(jsonrpc='2.0',id=1,method='initialize',params={'protocolVersion':'2025-06-18'}),
         dict(jsonrpc='2.0',method='notifications/initialized'),
         dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name=name,arguments=args))]
    out=subprocess.check_output(cmd,input=b''.join(json.dumps(q).encode()+b'\n' for q in req),timeout=45)
    init,res=map(json.loads,out.splitlines())
    assert init['result']['protocolVersion']=='2025-06-18'
    assert not res['result'].get('isError'),res
    return json.loads(res['result']['content'][0]['text'])
def facet(color,points):
    return dict(color=color,points=points,dx=530,dy=-170)
paper=[facet('#e2f4ff',[[88,308],[326,374],[168,388]]),facet('#a9cde8',[[168,388],[326,374],[148,425]]),
       facet('#4077a6',[[148,425],[326,374],[191,405]]),facet('#ffffff',[[103,367],[326,374],[183,421]])]
scene=dict(text='Цаасан онгоц уулын дээгүүр нислээ.',prompt='Цаст уулын өглөө',vectors=paper,camera=[[0,-20,0,102],[50,0,0,108],[100,35,0,118]])
job=call('rainy_render',dict(title='Цаасан онгоц',scenes=[scene]))
for i in range(120):
    time.sleep(2)
    state=call('rainy_status',dict(job=job['job']))
    if state['state'] in ('done','error'):break
assert state['state']=='done',state
doc=json.loads(Path(state['project']).read_text('utf8'))
assert doc['scenes'][0]['vectors']==paper and doc['scenes'][0]['camera']==scene['camera']
video=Path(state['video'])
assert video.stat().st_size>10000
streams=subprocess.check_output([str(home/'runtime/ffprobe.exe'),'-v','error','-show_entries','stream=codec_name','-of','csv=p=0',str(video)])
assert b'h264' in streams and b'aac' in streams,streams
shutil.copy(video,'samples/Rainy-MCP.mp4')
print('MCP installed offline video OK',streams)
