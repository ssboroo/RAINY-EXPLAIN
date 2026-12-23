"""Isolated, cancellable inference. Only the dedicated install action accesses the network."""
import json, os, sys, wave, tempfile, shutil, secrets, subprocess
from pathlib import Path
from array import array
from PIL import Image
import pro, local_runtime as rt
from engine import encoder
from narration import spoken

BASE=Path(sys.executable if rt.FROZEN else __file__).resolve().parent
WORKER=BASE/'ai_worker.py'
PACKS=('voice','art')

def root(pack):
    if pack not in PACKS:raise ValueError('AI багцаа шалгана уу.')
    return pro.home()/'models51'/pack

def python(pack):
    return root(pack)/'env'/'Scripts'/'python.exe'

def ready(pack):
    return python(pack).is_file() and (root(pack)/'ready').is_file() and WORKER.is_file()

def invoke(session,pack,folder,job,setup=False):
    folder.joinpath('job.json').write_text(json.dumps(dict(job,pack=pack,setup=setup)),encoding='utf8')
    def check():
        session.check()
        if not setup:
            try:session.progress_to(99*int((folder/'progress').read_text())/len(job['lines']))
            except (OSError,ValueError):pass
    try:
        rt.execute([str(python(pack)),'-I','-X','utf8',str(WORKER)],folder,check,timeout=14400)
    except InterruptedError:raise
    except (OSError,RuntimeError) as exc:
        # Avoid displaying a trace containing user text or file paths.
        msg=str(exc).lower()
        if 'out of memory' in msg or 'paging file' in msg:raise ValueError('Санах ой хүрэлцэхгүй байна.') from None
        if setup:raise
        raise ValueError('AI боловсруулалт амжилтгүй. Багц, сул зай болон санах ойг шалгана уу.') from None

def setup(session,pack,gpu):
    dest=root(pack)
    dest.mkdir(parents=True,exist_ok=True)
    uv=BASE/'uv.exe'
    if not uv.is_file():raise ValueError('Суулгацад uv.exe дутуу байна.')
    def run(*cmd):
        rt.execute([str(uv),'--no-config',*map(str,cmd)],dest,session.check,timeout=7200,logname='setup.log')
    (dest/'ready').unlink(missing_ok=True)
    if not python(pack).exists():
        run('venv','--managed-python','--python','3.11',dest/'env')
    session.progress_to(8)
    packages=['torch==2.8.0','torchaudio==2.8.0']
    if pack=='art':packages.append('torchvision==0.23.0')
    run('pip','install','--python',python(pack),'--reinstall','--index-url',
        'https://download.pytorch.org/whl/'+('cu128' if gpu else 'cpu'),*packages)
    session.progress_to(35)
    deps=['omnivoice>=0.2,<0.3','soundfile'] if pack=='voice' else ['diffusers>=0.37,<1','sentencepiece','accelerate','sacremoses','protobuf']
    run('pip','install','--python',python(pack),'transformers>=5.3,<6',*packages,*deps)
    session.progress_to(55)
    invoke(session,pack,dest,{},True)
    (dest/'ready').write_text('cuda' if gpu else 'cpu')
    return True

def verify_wav(path,reference=False):
    with wave.open(str(path)) as w:
        duration=w.getnframes()/w.getframerate()
        if w.getnchannels()!=1 or w.getsampwidth()!=2 or not .1<=duration<=65:
            raise ValueError('Ярианы WAV файлаа шалгана уу.')
        if reference and not 3<=duration<=10.05:
            raise ValueError('Өөрийн хоолойн 3–10 секундийн цэвэр жишээ сонгоно уу.')
        data=array('h',w.readframes(w.getnframes()))
        if max(map(abs,data),default=0)<200:raise ValueError('Дуу хэт сул байна.')

def generate(session,doc,args,pack):
    if not ready(pack):raise ValueError('Эхлээд AI багцыг суулгана уу.')
    scenes=doc['scenes']
    index=args.get('index')
    if index is not None and (type(index)!=int or not 0<=index<len(scenes)):
        raise ValueError('Үзэгдэл сонгоно уу.')
    ids=[index] if index is not None else list(range(len(scenes)))
    if pack=='art' and index is None:
        ids=[i for i in ids if not scenes[i].get('picture') and not scenes[i].get('parts')
             and scenes[i].get('model3d','auto')=='auto']
    if not ids:return []
    with tempfile.TemporaryDirectory(dir=session.root) as tmp:
        tmp=Path(tmp)
        if pack=='voice':
            if args.get('consent') is not True:raise ValueError('Өөрийн хоолой ашиглах зөвшөөрлөө батална уу.')
            ref=args.get('reference','')
            if not ref or ref!=session.reference:
                raise ValueError('Өөрийн бичлэгээ дахин сонгоно уу.')
            transcript=args.get('transcript','').strip()
            if not 2<=len(transcript)<=260:raise ValueError('Бичлэгт хэлсэн үгээ оруулна уу.')
            rt.execute([encoder(),'-nostdin','-v','error','-i',ref,'-t','11','-ac','1','-ar','24000',
                        '-c:a','pcm_s16le','reference.wav'],tmp,session.check,timeout=45)
            verify_wav(tmp/'reference.wav',True)
            job=dict(lines=[spoken(scenes[i].get('readAs') or scenes[i]['subtitle']) for i in ids],transcript=transcript)
            ext='.wav'
        else:
            w,h=doc['size']
            dims=[max(256,round(1152*n/max(w,h)/16)*16) for n in (w,h)]
            lines=[scenes[i].get('visualPrompt') or (doc['title']+'. '+scenes[i]['subtitle']) for i in ids]
            job=dict(lines=lines,width=dims[0],height=dims[1],seed=secrets.randbits(30))
            ext='.png'
        invoke(session,pack,tmp,job)
        session.check()
        files=[tmp/f'{j}{ext}' for j in range(len(ids))]
        for p in files:
            if pack=='voice':verify_wav(p)
            else:
                with Image.open(p) as im:
                    if im.size!=tuple(dims) or im.convert('L').getextrema()[1]-im.convert('L').getextrema()[0]<12:
                        raise ValueError('Зураг хоосон эсвэл хэмжээ буруу байна.')
        dest=pro.home()/'Generated'/secrets.token_hex(12)
        dest.mkdir(parents=True)
        result=[]
        for i,p in zip(ids,files):
            output=dest/p.name
            shutil.move(str(p),output)
            session.permit(str(output),(ext,))
            result.append([i,str(output)])
        return result
