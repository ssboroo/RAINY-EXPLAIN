import tempfile,subprocess,os
from pathlib import Path
from PIL import Image
from frames import FORMATS,STYLES,compose,plan,subjects
from studio import storyboard,SAMPLE
from engine import render,encoder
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
        from engine import RECORD_VOICE
        render(out,title,SAMPLE,'auto',RECORD_VOICE,100,{i:str(wav) for i in range(len(SAMPLE))},pictures={0:str(photo)},music=str(wav))
        assert out.with_suffix('.srt').read_text(encoding='utf-8-sig').count('-->')==5
        assert out.with_suffix('.wav').stat().st_size>5000
        subprocess.run([encoder(),'-v','error','-i',str(out),'-map','0:a','-map','0:v','-f','null','-'],check=True)
    print(f'{len(FORMATS)*len(STYLES)} layout checks and five-scene audiovisual export passed')
if __name__=='__main__':verify()
