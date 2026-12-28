"""Offline desktop server. A separate, unguessable route for each loopback session."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import os, sys, json, logging, math, wave, subprocess, tempfile, threading, time, secrets, webbrowser, ctypes, shutil, re
from desktop import sonur,director
from narration import spoken
import yaml
ROOT=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))
CHECK='--test' in sys.argv
HOME=Path.cwd()/'Validation' if CHECK else Path(os.environ.get('LOCALAPPDATA',Path.home()))/'Rainy Explain'
OUTPUT=HOME/'Videos' if CHECK else Path.home()/'Videos'/'Rainy Explain'
HTML=ROOT/'out'/'Rainy-Explain-MN.html'
def encoder():
    return str(ROOT/'ffmpeg.exe') if (ROOT/'ffmpeg.exe').exists() else (shutil.which('ffmpeg') or 'ffmpeg')
def dumps(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def validate(plan):
    assert isinstance(plan,dict)
    rows=plan.get('rows')
    if not isinstance(rows,list) or not 1<=len(rows)<=160:raise ValueError('1–160 хэсэг оруулна уу.')
    if not all(isinstance(r,dict) and isinstance(r.get('text'),str) and len(r['text'])<=250 and
               type(r.get('frames')) is int and 1<=r['frames']<=27000 for r in rows):raise ValueError('Хэсгийн тайлбар эсвэл хугацаа буруу байна.')
    if sum(len(r['text']) for r in rows)>10000 or sum(r['frames'] for r in rows)>27000:raise ValueError('Нэг удаад 15 минут хүртэл хадгална.')
    return rows
def speak(folder,rows,plan,bed=b''):
    import numpy as np
    gain=max(0,min(150,float(plan.get('voiceVol',100))))/100
    base=np.frombuffer(bed if plan.get('bed') else b'',dtype='<i2')
    offset=0
    # One 30 fps frame is exactly 735 samples at the bundled voice's native rate.
    sr=sonur.SAMPLE_RATE
    assert sr%30==0
    slot=sr//30
    audio=folder/'voice.wav'
    frames=[]
    with wave.open(str(audio),'wb') as out:
        out.setparams((1,2,sr,0,'NONE',''))
        for row in rows:
            clip=folder/'line.wav'
            raw=b''
            if plan.get('voice',True) and re.search('[а-яёөү]',spoken(row['text']),re.I):
                sonur.synthesize(row['text'],0,clip,float(plan.get('rate',1)))
                with wave.open(str(clip),'rb') as f: raw=f.readframes(f.getnframes())
            count=max(row['frames'],math.ceil(len(raw)/(slot*2))+9 if raw else 1)
            if sum(frames)+count>27000:raise ValueError('Дууны нийт хугацаа 15 минутаас хэтэрлээ.')
            frames.append(count)
            samples=np.zeros(slot*count,dtype=np.float32)
            if raw:
                clip_samples=np.frombuffer(raw,dtype='<i2')
                samples[slot*3:slot*3+len(clip_samples)]=clip_samples*gain
            mix=base[offset:offset+len(samples)]
            if raw and plan.get('duck') and gain:
                # A 10ms follower, lookahead and slow release under narration.
                for j in range(0,len(mix),220):
                    peak=np.max(np.abs(samples[j:j+1764]))
                    level=max(.22,1-min(1,peak/1800)*.78)
                    if not j:env=1.0
                    end=env+(level-env)*(.45 if level<env else .035)
                    n=min(220,len(mix)-j)
                    samples[j:j+n]+=mix[j:j+n]*np.linspace(env,end,n)
                    env=end
            else:samples[:len(mix)]+=mix
            offset+=len(samples)
            out.writeframes(np.clip(samples,-32768,32767).astype('<i2').tobytes())
    return audio,frames

class Movie:
    def __init__(self):
        self.proc=None
        self.tmp=None
        self.saved=None
        self.bed=b""
    def cancel(self):
        if self.proc:
            if self.proc.poll() is None:self.proc.kill()
            self.proc.wait()
            if self.proc.stdin and not self.proc.stdin.closed:
                try:self.proc.stdin.close()
                except OSError:pass
            self.proc=None
        if self.tmp:
            self.tmp.cleanup()
            self.tmp=None
    def begin(self,plan):
        rows=validate(plan)
        self.cancel()
        OUTPUT.mkdir(parents=True,exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(prefix='.writing-',dir=OUTPUT)
        folder=Path(self.tmp.name)
        self.out=folder/'video.mp4'
        self.n=0
        self.token=secrets.token_hex(12)
        sizes=[r['frames'] for r in rows]
        dims=plan.get('size')
        if dims not in [[1920,1080],[1080,1920],[1280,720],[720,1280],[3840,2160],[2160,3840]]:raise ValueError('Хэмжээг шалгана уу.')
        fps=60 if plan.get('fps')==60 else 30
        args=[encoder(),'-v','error','-nostdin','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','pipe:0']
        if plan.get('voice') or plan.get('bed'):
            sound,sizes=speak(folder,rows,plan,self.bed)
            args+=['-i',str(sound),'-c:a','aac','-b:a','128k']
        self.frames=sum(sizes)*(fps//30)
        args+=['-vf','scale=%s:%s'%tuple(dims),'-c:v','libx264','-crf','17','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(self.out)]
        self.proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        return dict(token=self.token,counts=sizes)
    def frame(self,jpeg,index):
        if not self.proc or self.n>=self.frames or str(self.n)!=index or not jpeg.startswith(b'\xff\xd8') or not jpeg.endswith(b'\xff\xd9'):raise ValueError('Кадрын дараалал алдагдсан байна.')
        self.proc.stdin.write(jpeg)
        self.n+=1
    def batch(self,raw,index):
        if not self.proc:raise ValueError('Эхлээгүй бичлэг.')
        cursor=0
        frames=[]
        while cursor<len(raw):
            if len(frames)>=12 or len(raw)-cursor<4:raise ValueError('Кадрын багц буруу байна.')
            size=int.from_bytes(raw[cursor:cursor+4],'big')
            cursor+=4
            if not 4<=size<=len(raw)-cursor:raise ValueError('Кадрын урт зөрсөн байна.')
            frames.append(raw[cursor:cursor+size])
            cursor+=size
        start=int(index)
        if start<0 or not frames or start+len(frames)>self.frames:raise ValueError('Кадрын тоо зөрсөн байна.')
        if start+len(frames)==self.n:return self.n
        for i,jpeg in enumerate(frames):self.frame(jpeg,str(start+i))
        return self.n
    def finish(self):
        if not self.proc or self.n!=self.frames:raise ValueError('Бүх кадр дуусаагүй байна.')
        self.proc.stdin.close()
        if self.proc.wait(timeout=120) or self.out.stat().st_size<1000:raise ValueError('Видеог хадгалж чадсангүй. Дискний сул зайг шалгана уу.')
        path=OUTPUT/('Rainy-'+time.strftime('%Y%m%d-%H%M%S')+'-'+self.token[:5]+'.mp4')
        self.out.rename(path)
        self.saved=path
        self.cancel()
        return dict(path=str(path))

def decode_yaml(raw):
    # Import plain records only. Do not evaluate scenes, aliases or custom YAML tags.
    t=raw.decode('utf-8-sig')
    if len(t)>350000:raise ValueError('Зохиолын хэмжээ хэтэрсэн байна.')
    if any(isinstance(z,(yaml.tokens.AliasToken,yaml.tokens.TagToken)) for z in yaml.scan(t)):raise ValueError('Холбоос, тусгай шошгогүй YAML оруулна уу.')
    doc=yaml.load(t,Loader=yaml.BaseLoader)
    if not isinstance(doc,dict) or not isinstance(doc.get('scenes'),list):raise ValueError('Зохиолын scenes жагсаалт олдсонгүй.')
    return doc

# Large source clips live in the per-user media folder. The editor only sees server-issued IDs.
MEDIA_TYPES={'video/mp4':'mp4','video/webm':'webm','video/quicktime':'mov','image/png':'png','image/jpeg':'jpg','image/webp':'webp','audio/mpeg':'mp3','audio/mp3':'mp3','audio/wav':'wav','audio/x-wav':'wav','audio/mp4':'m4a','audio/webm':'weba','audio/ogg':'ogg','audio/flac':'flac','audio/aac':'aac'}
def source_path(key):
    if not re.fullmatch(r'[0-9a-f]{32}\.(mp4|webm|mov|png|jpg|webp|mp3|wav|m4a|weba|ogg|flac|aac)',key):raise ValueError('Медиа файл танигдсангүй.')
    return HOME/'Media'/key

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    timeout=60
    disable_nagle_algorithm=True
    def log_message(self,*args):pass
    def reply(self,b,mime='application/json',code=200):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(b)
    def allowed(self):
        return self.headers.get('Host')==self.server.host and self.path.startswith(self.server.prefix)
    def send_media(self,key):
        try:p=source_path(key)
        except ValueError:return self.reply(b'',code=404)
        if not p.is_file():return self.reply(b'',code=404)
        total=p.stat().st_size
        start,end=0,total-1
        r=self.headers.get('Range','')
        if r:
            m=re.fullmatch(r'bytes=(\d*)-(\d*)',r)
            if not m or not any(m.groups()):return self.reply(b'',code=416)
            if m[1]:
                start=int(m[1])
                if m[2]:end=min(end,int(m[2]))
            else:start=max(0,total-int(m[2]))
            if not 0<=start<=end:return self.reply(b'',code=416)
        mime=next(k for k,v in MEDIA_TYPES.items() if key.endswith('.'+v))
        self.send_response(206 if r else 200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(end-start+1))
        self.send_header('Accept-Ranges','bytes')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        if r:self.send_header('Content-Range',f'bytes {start}-{end}/{total}')
        self.end_headers()
        try:
            with p.open('rb') as f:
                f.seek(start)
                left=end-start+1
                while left>0:
                    b=f.read(min(524288,left))
                    if not b:break
                    self.wfile.write(b);left-=len(b)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):self.close_connection=True
    def do_GET(self):
        if not self.allowed():return self.reply(b'',code=404)
        op=self.path[len(self.server.prefix):]
        if op.startswith('media/'):return self.send_media(op[6:])
        if op:return self.reply(b'',code=404)
        self.server.last=time.monotonic()
        self.reply(HTML.read_bytes(),'text/html; charset=utf-8')
    def do_POST(self):
        srv=self.server
        if not self.allowed() or self.headers.get('Origin')!='http://'+srv.host or self.headers.get('X-Rainy')!='1':return self.reply(b'',code=403)
        srv.last=time.monotonic()
        job=srv.job
        op=self.path[len(srv.prefix):]
        try:
            if op=='alive':return self.reply(b'{}')
            if op=='close':
                srv.last=time.monotonic()-145
                return self.reply(b'{}')
            n=int(self.headers.get('Content-Length','0'))
            if op=='store':
                mime=self.headers.get('Content-Type','').split(';')[0].strip()
                if mime not in MEDIA_TYPES or not 0<n<=2_000_000_000:
                    self.close_connection=True
                    return self.reply(dumps({'error':'2 ГБ хүртэлх дэмжигдсэн файл сонгоно уу.'}),code=413)
                key=secrets.token_hex(16)+'.'+MEDIA_TYPES[mime]
                p=source_path(key)
                p.parent.mkdir(parents=True,exist_ok=True)
                try:
                    with p.open('xb') as f:
                        while n:
                            b=self.rfile.read(min(n,524288))
                            if not b:raise ValueError('Дутуу файл.')
                            f.write(b);n-=len(b)
                except Exception:
                    p.unlink(missing_ok=True)
                    raise
                return self.reply(dumps({'file':key}))
            if n<0 or n>dict(draft=86_000_000,sound=40_000_000).get(op,24_000_000):return self.reply(b'{}',code=413)
            raw=self.rfile.read(n)
            if op=='models':return self.reply(dumps(director.models()))
            if op=='storyboard':
                if len(raw)>65000:raise ValueError('Зохиол хэт урт байна.')
                return self.reply(dumps(director.plan(json.loads(raw))))
            if op=='samples':
                p=source_path(json.loads(raw)['file'])
                if not p.is_file():return self.reply(b'',code=404)
                # Accept only self-contained local media. No network, playlist or subtitle inputs.
                cmd=[encoder(),'-v','error','-nostdin','-protocol_whitelist','file','-format_whitelist','mov,matroska,webm,mp3,wav,ogg,flac,aac','-i',str(p),'-map','0:a:0','-vn','-t','900','-ac','1','-ar','22050','-f','s16le','pipe:1']
                result=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=180,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                return self.reply(result.stdout if not result.returncode else b'','application/octet-stream')
            if op=='yaml':return self.reply(dumps(decode_yaml(raw)))
            if op in ('draft','keys'):
                if op=='keys' and n>16000:raise ValueError('Товчлолын тохиргоо хэт том байна.')
                path=HOME/('draft6.json' if op=='draft' else 'shortcuts.json')
                with srv.draft_lock:
                    if raw:
                        payload=json.loads(raw)
                        if not isinstance(payload,dict):raise ValueError('Файлын өгөгдөл буруу байна.')
                        if op=='draft' and not isinstance(payload.get('scenes'),list):raise ValueError('Төслийн формат буруу байна.')
                        if op=='keys' and not all(isinstance(v,str) and len(k)<=64 and len(v)<=40 for k,v in payload.items()):
                            raise ValueError('Товчлолын утга буруу байна.')
                        with tempfile.NamedTemporaryFile(dir=HOME,delete=False) as temp:temp.write(raw)
                        os.replace(temp.name,path)
                        return self.reply(b'{}')
                    if op=='keys':return self.reply(path.read_bytes() if path.exists() else b'{}')
                    if not path.exists():path=HOME/'draft5.json'
                    if not path.exists():path=HOME/'draft.json'
                    return self.reply(path.read_bytes() if path.exists() else b'{}')
            if op=='folder':
                if job.saved and hasattr(os,'startfile'):os.startfile(str(OUTPUT))
                return self.reply(b'{}')
            with srv.lock:
                if op=='sound':
                    if len(raw)%2:raise ValueError('Дууны өгөгдөл буруу байна.')
                    job.bed=raw
                    return self.reply(b'{}')
                if op=='preview':
                    with tempfile.TemporaryDirectory() as t:
                        plan=json.loads(raw)
                        audio,counts=speak(Path(t),validate(plan),plan,job.bed)
                        self.send_response(200)
                        self.send_header('Content-Type','audio/wav')
                        self.send_header('X-Frames',','.join(map(str,counts)))
                        self.send_header('Content-Length',str(audio.stat().st_size))
                        self.end_headers()
                        with audio.open('rb') as f:shutil.copyfileobj(f,self.wfile)
                        return
                if op=='begin':result=job.begin(json.loads(raw))
                elif op in ('batch','frame','finish','cancel') and self.headers.get('X-Job')==getattr(job,'token','!'):
                    if op=='batch':result=dict(accepted=job.batch(raw,self.headers.get('X-Index')))
                    elif op=='frame':job.frame(raw,self.headers.get('X-Index'));result={}
                    elif op=='finish':result=job.finish()
                    else:job.cancel();result={}
                else:return self.reply(b'{}',code=404)
                srv.last=time.monotonic()
                self.reply(dumps(result))
        except (BrokenPipeError,ConnectionAbortedError,ConnectionResetError):
            self.close_connection=True
        except Exception as e:
            logging.exception('Operation %s',op[:16])
            if op in ('begin','frame','batch','finish'):
                with srv.lock:job.cancel()
            msg=str(e) if isinstance(e,ValueError) and re.search('[а-яөү]',str(e),re.I) else 'Үйлдэл амжилтгүй. Дууг унтрааж үзэх эсвэл файлаа шалгана уу.'
            self.reply(dumps({'error':msg}),code=400)
def open_window(url):
    if os.name=='nt':
        for var in ['ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA']:
            for exe in ['Microsoft/Edge/Application/msedge.exe','Google/Chrome/Application/chrome.exe']:
                f=Path(os.environ.get(var,'-'))/exe
                if f.exists():
                    try:
                        subprocess.Popen([str(f),'--app='+url,'--start-maximized'])
                        return
                    except OSError:pass
    if not webbrowser.open(url):raise RuntimeError('Edge эсвэл Chrome нээгдсэнгүй.')
def run():
    HOME.mkdir(parents=True,exist_ok=True)
    if (ROOT.parent/'voice/female1.onnx').is_file():os.environ['RAINY_VOICE_DIR']=str(ROOT.parent/'voice')
    logging.basicConfig(filename=HOME/'studio.log',encoding='utf-8',level=logging.WARNING)
    if not HTML.is_file():raise FileNotFoundError('Програмын файл дутуу байна.')
    srv=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    srv.prefix='/'+secrets.token_hex(24)+'/'
    srv.host='%s:%s'%srv.server_address
    srv.job=Movie()
    srv.lock=threading.Lock()
    srv.draft_lock=threading.Lock()
    srv.last=time.monotonic()
    srv.timeout=1
    url='http://'+srv.host+srv.prefix
    if CHECK:(HOME/'test-url').write_text(url)
    else:open_window(url)
    try:
        attempted=False
        initial=srv.last
        while time.monotonic()-srv.last<160 or srv.lock.locked():
            srv.handle_request()
            if not CHECK and not attempted and time.monotonic()-initial>7 and srv.last==initial:
                attempted=True
                webbrowser.open(url)
    finally:
        srv.job.cancel()
        srv.server_close()
if __name__=='__main__':
    try:run()
    except Exception as exc:
        logging.exception('startup')
        if sys.platform=='win32' and not CHECK:
            ctypes.windll.user32.MessageBoxW(None,'Rainy Explain нээгдсэнгүй.\n'+str(exc)+'\n'+str(HOME/'studio.log'),'Rainy Explain',16)
        else:raise
