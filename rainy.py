"""Rainy Explain desktop host. Only the bundled editor is exposed to the native API."""
import base64, math, os, subprocess, sys, tempfile, wave
from pathlib import Path
from threading import RLock
from desktop import sonur

def encoder():
    custom=getattr(sys,'_MEIPASS',None)
    if custom:return str(Path(custom)/'ffmpeg.exe')
    import shutil
    return shutil.which("ffmpeg") or "ffmpeg.exe"

def narrate(temp,lines,duration):
    # One equally timed slot per caption. Lengthen the whole film if needed.
    samples=[]
    for i,text in enumerate(lines):
        dst=Path(temp)/f'{i}.wav'
        sonur.synthesize(text,0,dst,1.05)
        with wave.open(str(dst),'rb') as wav:
            samples.append(wav.readframes(wav.getnframes()))
    sr=sonur.SAMPLE_RATE
    size=max(math.ceil(duration*sr/len(lines)),max(len(b)//2 for b in samples)+int(sr*.4))
    dst=Path(temp)/'narration.wav'
    with wave.open(str(dst),'wb') as wav:
        wav.setparams((1,2,sr,0,'NONE',''))
        for chunk in samples:
            pad=size*2-len(chunk)
            wav.writeframes(b'\0'*int(.24*sr)+chunk+b'\0'*(pad-int(.24*sr)))
    return dst,size*len(lines)/sr

class Export:
    def __init__(self):
        self._lock=RLock()
        self._process=None
        self._tmp=None
    def begin(self,idx,w,h,seconds,lines):
        import webview
        if not isinstance(idx,int) or not 1<=idx<=133 or (w,h) not in [(1920,1080),(1080,1920)] or not 1<=seconds<=180:
            return {'error':'Видеоны хэмжээ эсвэл хугацаа буруу байна.'}
        if not isinstance(lines,list) or len(lines)>100 or sum(len(x) for x in lines)>500:
            return {'error':'Тайлбараа богиносгоно уу.'}
        result=webview.windows[0].create_file_dialog(webview.SAVE_DIALOG,save_filename=f'Rainy-Explain-{idx:03}.mp4',file_types=('Видео (*.mp4)',))
        if not result:return None
        return self._start(Path(result if isinstance(result,str) else result[0]),seconds,lines)
    def _start(self,path,seconds,lines):
        with self._lock:
            self.finish(False)
            if path.suffix.lower()!='.mp4':
                path=path.with_suffix('.mp4')
                if path.exists():return {'error':'Ийм нэртэй файл байна. Өөр нэр сонгоно уу.'}
            self._output=path
            try:
                self._tmp=tempfile.TemporaryDirectory(prefix='rainy-',dir=path.parent)
                temp=Path(self._tmp.name)
                self._video=temp/'movie.mp4'
                cmd=[encoder(),'-loglevel','error','-nostdin','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0']
                if lines:
                    audio,seconds=narrate(temp,lines,seconds)
                    cmd+=['-i',str(audio),'-c:a','aac','-b:a','128k']
                cmd+=['-c:v','libx264','-crf','17','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(self._video)]
                self._count=0
                self._expected=math.ceil(seconds*30)
                self._process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                return dict(duration=self._expected/30,frames=self._expected)
            except Exception:
                self.finish(False)
                return {'error':'Дуу эсвэл видеоны кодлогчийг нээж чадсангүй. Тайлбар болон хавтсаа шалгана уу.'}
    def frame(self,encoded):
        with self._lock:
            if not self._process or self._count>=self._expected or len(encoded)>12000000:return False
            raw=base64.b64decode(encoded,validate=True)
            if not raw.startswith(b'\xff\xd8') or not raw.endswith(b'\xff\xd9'):return False
            self._process.stdin.write(raw)
            self._count+=1
            return True
    def finish(self,save=False):
        with self._lock:
            p,self._process=self._process,None
            try:
                if not p:return False
                if not save or self._count!=self._expected:
                    p.kill()
                    p.wait()
                    return False
                p.stdin.close()
                if p.wait(timeout=120) or self._video.stat().st_size<1000:return False
                os.replace(self._video,self._output)
                return True
            except (OSError,subprocess.TimeoutExpired):
                if p and p.poll() is None:
                    p.kill();p.wait()
                return False
            finally:
                if p and not p.stdin.closed:
                    try:p.stdin.close()
                    except OSError:pass
                if self._tmp:
                    self._tmp.cleanup()
                    self._tmp=None

def run():
    import webview
    root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))
    api=Export()
    path=root/'out'/'Rainy-Explain-MN.html'
    window=webview.create_window('Rainy Explain',url=str(path),js_api=api,width=1380,height=875,min_size=(920,640),background_color='#101116')
    window.events.closed+=lambda:api.finish(False)
    def check():
        import time
        if '--self-test' not in sys.argv:return
        try:
            for _ in range(75):
                time.sleep(1)
                if window.get_current_url():
                    try:
                        ok=window.run_js("""document.querySelectorAll('.card').length===133 &&
                          !document.getElementById('export').disabled &&
                          Boolean(window.pywebview?.api?.frame)""")
                    except Exception:
                        continue
                    if str(ok).lower()=='true':
                        if not sonur.ready(0):raise RuntimeError('No offline voice')
                        with tempfile.TemporaryDirectory() as temp:
                            narration,duration=narrate(temp,['Монгол хэлний шалгалт.'],2)
                            assert duration>0 and narration.stat().st_size>1000
                        Path('rainy-verified.txt').write_text('133 scenes, Mongolian voice, native video bridge ready.')
                        break
        finally:window.destroy()
    webview.start(check,gui='edgechromium',private_mode=True)
if __name__=='__main__':run()
