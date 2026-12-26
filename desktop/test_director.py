from director import predict,plan,HOME
from engine import render,encoder,RECORD_VOICE
from pathlib import Path
import subprocess,tempfile,zipfile
assert predict('Сансрын аялал','Робот шинэ гарагийг судална.')==2
assert predict('Монгол','Монгол гэр')==4
assert predict('Кофе','Кофе захиалаарай')==7
assert not plan('','Өсөлт 25%',0,3,50)['three']
assert plan('','Сансрын пуужин',0,2,50)['three']
with zipfile.ZipFile(HOME/'objects.zip') as archive:
    for name in archive.namelist():
        stem=Path(name).stem
        number,label=stem.split('-',1)
        assert predict('',label)==int(number),label
    assert len(archive.namelist())==32 and not archive.testzip()
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    wav=root/'tone.wav'
    subprocess.run([encoder(),'-v','error','-f','lavfi','-i','sine=frequency=400:duration=0.6',str(wav)],check=True)
    for mode,size in [(1,(360,640)),(2,(480,480)),(3,(640,360))]:
        lines=['Пуужин хөөрлөө.','Хурд 85%','Робот эргэнэ.']
        out=root/f'{mode}.mp4'
        render(out,'Аялал',lines,'auto',RECORD_VOICE,100,dict.fromkeys(range(3),str(wav)),size=size,director_mode=mode)
        assert out.with_suffix('.srt').read_text('utf-8-sig').count('-->')==3
        raw=subprocess.check_output([encoder(),'-v','error','-i',str(out),'-vf','scale=80:80','-f','rawvideo','-pix_fmt','gray','-'])
        assert len(raw)>6400*60 and raw[64000:70400]!=raw[128000:134400]
        assert max(raw)>175
print('Motion export checks passed')
