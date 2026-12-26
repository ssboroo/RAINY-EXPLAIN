import base64, sys, tempfile, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rainy import Export,encoder
from narration import spoken
assert "гурав" in spoken("3")
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'Бичлэг.mp4'
    jpg=subprocess.check_output([encoder(),'-loglevel','error','-f','lavfi','-i','testsrc2=size=320x180','-frames:v','1','-threads','1','-c:v','mjpeg','-f','image2pipe','-'])
    e=Export()
    r=e._start(path,1,['Өнөөдөр үүлтэй.'] if '--voice' in sys.argv else [])
    assert 'frames' in r,r
    for _ in range(r['frames']): assert e.frame(base64.b64encode(jpg))
    assert e.finish(True)
    cmd=[encoder(),'-loglevel','error','-i',str(path),'-map','0:v']
    if '--voice' in sys.argv:cmd+=['-map','0:a']
    subprocess.check_call(cmd+['-f','null','-'])
    saved=path.read_bytes()
    e._start(path,1,[])
    assert not e.finish(True) and path.read_bytes()==saved
    print('MP4 OK',len(saved))
