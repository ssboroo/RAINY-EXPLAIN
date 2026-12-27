"""Isolated, cancellable inference. No external services."""
import wave, tempfile, shutil, secrets
from pathlib import Path
from array import array
from PIL import Image
import pro, local_runtime as rt, ai_worker
from engine import encoder,DEFAULT_VOICE,RECORD_VOICE
from neural import synthesize


PACKS=('voice','art')
TONE=rt.ROOT.parent/'tone'
def ready(pack):
    from sonur import ready
    return pack=='art' or (pack=='voice' and ready(0) and all((TONE/p).is_file() for p in ('converter.onnx','ref_encoder.onnx')))

def invoke(session,pack,tmp,job):
    if pack=='art' and job.get('look'):
        import artdirector
        return artdirector.paint(job,tmp,session.check,session.progress_to)
    if pack=='voice':
        sources=[]
        for i,line in enumerate(job['lines']):
            session.check()
            raw=tmp/'raw.wav'
            # Never use an online voice or the reference recording as the script.
            synthesize(line,job['speakers'][i],raw,job['profile'])
            src=tmp/f'source{i}.wav'
            rt.execute([encoder(),'-nostdin','-v','error','-i',str(raw),'-ac','1','-ar','22050','-c:a','pcm_s16le',src.name],tmp,session.check)
            sources.append((src,tmp/f'{i}.wav'))
            session.progress_to(40*(i+1)/len(job['lines']))
        ai_worker.convert(TONE,tmp/'reference.wav',sources,session.check,session.progress_to)
    else:
        import illustration
        for i,text in enumerate(job['lines']):
            session.check()
            illustration.draw(text,job['width'],job['height'],job['seed']+i,tmp/f'{i}.png',session.check)
            session.progress_to(99*(i+1)/len(job['lines']))

def verify_wav(path,reference=False):
    with wave.open(str(path)) as w:
        duration=w.getnframes()/w.getframerate()
        if w.getnchannels()!=1 or w.getsampwidth()!=2 or not .1<=duration<=65:
            raise ValueError('Ярианы WAV файлаа шалгана уу.')
        if reference and not 3<=duration<=10.05:
            raise ValueError('Өөрийн хоолойн 3–10 секундийн цэвэр жишээ сонгоно уу.')
        data=array('h',w.readframes(w.getnframes()))
        if reference:
            import numpy as np
            v=np.asarray(data,dtype='float32')/32768
            if np.mean(abs(v)>.99)>.02:raise ValueError('Дуу хэт чанга байна. Микрофоноос холдож дахин бичнэ үү.')
            levels=np.sqrt(np.mean(v[:len(v)//441*441].reshape(-1,441)**2,axis=1))
            if (levels>.008).sum()<60:raise ValueError('Жишээнд хангалттай яриа алга. Чимээгүй хэсгийг богиносгоно уу.')
        if max(map(abs,data),default=0)<200:raise ValueError('Дуу хэт сул байна.')

def generate(session,doc,args,pack):
    if not ready(pack):raise ValueError('Дотоод хоолойн файл дутуу байна. Суулгацаа шалгана уу.')
    scenes=doc['scenes']
    index=args.get('index')
    if index is not None and (type(index)!=int or not 0<=index<len(scenes)):
        raise ValueError('Үзэгдэл сонгоно уу.')
    ids=[index] if index is not None else list(range(len(scenes)))
    if pack=='art' and index is None:
        ids=[i for i in ids if not scenes[i].get('picture') and not scenes[i].get('parts')
             and scenes[i].get('model3d','auto')=='auto']
    if pack=='art' and args.get('automatic'):
        from orchestration import route
        ids=[i for i in ids if not scenes[i].get('picture') and not scenes[i].get('parts') and scenes[i].get('model3d','auto')=='auto' and (route(scenes[i])=='rainy-mix' or scenes[i].get('visualPrompt'))]
    if not ids:return []
    with tempfile.TemporaryDirectory(dir=session.root) as tmp:
        tmp=Path(tmp)
        if pack=='voice':
            if args.get('consent') is not True:raise ValueError('Өөрийн хоолой ашиглах зөвшөөрлөө батална уу.')
            ref=args.get('reference','')
            if not ref or ref!=session.reference:
                raise ValueError('Өөрийн бичлэгээ дахин сонгоно уу.')
            rt.execute([encoder(),'-nostdin','-v','error','-i',ref,'-t','11','-af','highpass=f=75,lowpass=f=9800,afftdn=nf=-42','-ac','1','-ar','22050',
                        '-c:a','pcm_s16le','reference.wav'],tmp,session.check,timeout=45)
            verify_wav(tmp/'reference.wav',True)
            speakers=[]
            for i in ids:
                candidate=scenes[i].get('speaker',-1)
                if candidate not in range(RECORD_VOICE):candidate=doc.get('voice',DEFAULT_VOICE)
                speakers.append(candidate if candidate in range(RECORD_VOICE) else DEFAULT_VOICE)
            job=dict(lines=[(scenes[i].get('readAs') or scenes[i]['subtitle']) for i in ids],
                     speakers=speakers,profile=doc.get('profile','clear'))
            ext='.wav'
        else:
            w,h=doc['size']
            longest=min(1920,max(1280,w,h))
            dims=[max(256,round(longest*n/max(w,h))) for n in (w,h)]
            from scene58 import context
            prompts=context(doc)
            lines=[prompts[i] for i in ids]
            from scene58 import seed
            job=dict(lines=lines,width=dims[0],height=dims[1],seed=seed(doc['title']) if index is None else secrets.randbits(30))
            if args.get('look'):
                job.update(look=args['look'],ids=ids,title=doc['title'],previous=[prompts[i-1] if i else '' for i in ids])
            ext='.png'
        invoke(session,pack,tmp,job)
        vector_layers={}
        if pack=='art' and args.get('automatic') and not job.get('look'):
            import scene58, illustration
            for i,text in zip(ids,lines):
                session.check()
                if scenes[i].get('vectors') or scene58.season(text) or any(w in text.lower() for w in illustration.WORDS):continue
                try:vector_layers[i]=scene58.vector_art(text,session.check)
                except (ValueError,RuntimeError,KeyError,OSError,TypeError):session.check()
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
            result.append([i,str(output),vector_layers[i]] if i in vector_layers else [i,str(output)])
        return result
