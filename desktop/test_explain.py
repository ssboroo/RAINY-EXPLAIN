import tempfile,subprocess,io
from unittest.mock import patch
import engine
from pathlib import Path
from PIL import Image
from frames import FORMATS,STYLES,compose,plan,subjects
from studio import storyboard,SAMPLE
from engine import render,encoder
def verify_batch(p,wav):
    target=p/'Монгол.mp4'
    portrait=(1080,1920)
    outputs=engine.video_targets(target,portrait,True)
    assert outputs=={portrait:target,(1920,1080):p/'Монгол-1920x1080.mp4',
                     (1080,1080):p/'Монгол-1080x1080.mp4'}
    progress=[]
    args=(target,'Кофе',SAMPLE[:1],'auto',3,100,{0:str(wav)})
    with patch.object(engine,'audio',wraps=engine.audio) as voice:
        render(*args,size=portrait,batch=True,progress=progress.append)
        assert voice.call_count==1
    assert progress==sorted(progress) and progress[-1]==100
    for size,path in outputs.items():
        frame=subprocess.check_output([encoder(),'-v','error','-i',str(path),'-frames:v','1',
                                       '-c:v','png','-f','image2pipe','-'])
        assert Image.open(io.BytesIO(frame)).size==size
    assert SAMPLE[0] in target.with_suffix('.srt').read_text(encoding='utf-8-sig')
    assert target.with_suffix('.wav').stat().st_size>5000

    # Cancel after one completed video. None of the outputs may be published.
    for i,path in enumerate(outputs.values()):
        path.write_bytes(bytes([i]))
    progress.clear()
    try:
        render(*args,size=portrait,batch=True,progress=progress.append,
               cancel=lambda:bool(progress and progress[-1]>=48))
    except InterruptedError:pass
    else:raise AssertionError('Expected cancellation')
    # Simulate a missing staged file after replacing two files of the same type.
    with tempfile.TemporaryDirectory(dir=p) as temp:
        root=Path(temp)
        files=[(root/f'{i}.mp4',dest) for i,dest in enumerate(outputs.values())]
        for src,_ in files[:-1]:src.write_bytes(b'new')
        try:engine.install(files,root)
        except FileNotFoundError:pass
        else:raise AssertionError('Expected install failure')
    for i,path in enumerate(outputs.values()):
        assert path.read_bytes()==bytes([i])


def verify():
    title='Өглөөний кофе'
    assert storyboard(title,' '.join(SAMPLE))[1].splitlines()==SAMPLE
    assert subjects('кофе')[0]=='coffee'
    assert plan(title,SAMPLE[2],2,5)=='metric'
    assert plan(title,SAMPLE[4],4,5)=='action'
    for bad in ['','тест. '*61,'ө'*156]:
        try:storyboard(title,bad)
        except ValueError:continue
        raise AssertionError
    for size in FORMATS.values():
        for mode in STYLES.values():
            draw=compose(title,SAMPLE,2,mode,size)
            assert draw(.4,1).size==size and draw(.1,1).tobytes()!=draw(.86,1).tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        wav=p/'tone.wav'
        subprocess.run([encoder(),'-v','error','-f','lavfi','-i','sine=440:duration=0.65',str(wav)],check=True)
        photo=p/'photo.png'
        Image.new('RGB',(640,360),'teal').save(photo)
        out=p/'test.mp4'
        render(out,title,SAMPLE,'auto',3,100,{i:str(wav) for i in range(len(SAMPLE))},pictures={0:str(photo)},music=str(wav))
        assert out.with_suffix('.srt').read_text(encoding='utf-8-sig').count('-->')==5
        assert out.with_suffix('.wav').stat().st_size>5000
        subprocess.run([encoder(),'-v','error','-i',str(out),'-map','0:a','-map','0:v','-f','null','-'],check=True)
        verify_batch(p,wav)
    print('Layout, audiovisual export, batch export, cancellation and rollback passed')
if __name__=='__main__':verify()
