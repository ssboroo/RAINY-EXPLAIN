import json
from pathlib import Path
from unittest.mock import patch
import numpy as np
from world import scene3d,painter
from world_plan import check,story,imagine
from script_render import compile_script

def verify_world():
    shots=compile_script(Path(__file__).with_name('world.json'))['worlds']
    assert [s['place'] for s in shots.values()]==['steppe','forest','snow','space']
    assert [s['action'] for s in shots.values()]==['wave','run','jump','fly']
    assert len({s['color'] for s in shots.values()})==1
    hero=story('Болор цайз',['Ногоон луу нисэж байна.'])[0]
    assert hero['actor']=='creature' and len(hero['parts'])>10
    draw=scene3d('Болор цайз',['Ногоон луу нисэж байна.'],0,(640,360),hero)
    assert draw(.1).tobytes()==draw(.1).tobytes()!=draw(.6).tobytes()
    shape=dict(shape='tube',at=[0,1,0],size=[1,2,1],color='#80ddf0',motion='bounce')
    custom=dict(shots[0],actor='none',parts=[shape])
    with patch('http.client.HTTPConnection') as conn:
        resp=conn.return_value.getresponse.return_value
        resp.status=200
        resp.read.return_value=json.dumps(dict(message=dict(content=json.dumps(dict(shots=[custom]))))).encode()
        assert imagine('Test',['Story'],'local')[0]==custom
    for bad in [dict(custom,parts=[shape]*65),dict(custom,parts=[dict(shape,at=[0,float('nan'),1])]),dict(custom,parts=[])]:
        try:check(bad)
        except ValueError:pass
        else:raise AssertionError('Invalid geometry accepted')
    # The closer triangle should win regardless of submission order.
    faces=np.array([[-1,-1,2,1,-1,2,0,1,2,255,0,0],[-1,-1,1,1,-1,1,0,1,1,0,255,0]],dtype=np.float32)
    for batch in (faces,faces[::-1].copy()):
        im=np.zeros((40,40,3),np.uint8)
        assert painter()(im.ctypes.data,40,40,batch.ctypes.data,2,20)
        assert tuple(im[20,20])==(0,255,0)

if __name__=='__main__':verify_world()
