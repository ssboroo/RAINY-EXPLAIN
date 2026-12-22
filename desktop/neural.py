"""Local grapheme-based VITS inference. No HTTP requests or remote model code."""
import json,sys,wave,re
from functools import lru_cache
from pathlib import Path
from narration import phrases_for
PACK=(Path(sys.executable) if getattr(sys,'frozen',False) else Path(__file__)).resolve().parent/'voice'

def encode(phrase,meta):
    chars=meta['chars']
    text=' '.join(phrase.lower().split())
    if re.search('[a-z]',text):
        raise ValueError('Гадаад үгийг монгол дуудлагаар бичнэ үү. '+text[:60])
    ids=[chars[c] for c in text if c in chars]
    if not ids or not any(i>=19 for i in ids):raise ValueError('Монгол үг оруулна уу.')
    if meta['blank'] is not None:
        seq=[meta['blank']]*(2*len(ids)+1)
        seq[1::2]=ids
        ids=seq
    if meta['bos'] is not None:ids=[meta['bos']]+ids+[meta['eos']]
    return ids

@lru_cache(maxsize=1)
def load():
    import onnxruntime as ort
    meta=json.loads((PACK/'voice.json').read_text(encoding='utf8'))
    if meta['phonemes'] or encode('Нарны дулаанаар ус ууршина.',meta)!=meta['reference']:
        raise ValueError('Дууны тохиргоо таарахгүй байна.')
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=4
    opt.inter_op_num_threads=1
    opt.log_severity_level=3
    return meta,ort.InferenceSession(str(PACK/'mn.onnx'),opt,providers=['CPUExecutionProvider'])

def synthesize(line,speaker,out):
    import numpy as np
    meta,session=load()
    rate=meta['rate']
    with wave.open(str(out),'wb') as w:
        w.setparams((1,2,rate,0,'NONE',''))
        for i,phrase in enumerate(phrases_for(line)):
            ids=encode(phrase,meta)
            inputs={'input':np.array([ids],np.int64),'input_lengths':np.array([len(ids)],np.int64),
                    'scales':np.array([.48,1,.34],np.float32),'sid':np.array([meta['speakers'][speaker]],np.int64)}
            # Compare two independent duration/prosody samples for the same speaker.
            candidates=[]
            for scales in ((.48,1,.34),(.54,.96,.48)):
                inputs['scales']=np.array(scales,np.float32)
                y=session.run(None,inputs)[0].reshape(-1)
                if not 1000<len(y)<rate*70 or not np.isfinite(y).all() or abs(y).max()<.002:continue
                block=round(rate*.02)
                peaks=np.max(np.abs(y[:len(y)//block*block].reshape(-1,block)),axis=1)
                nonzero=np.flatnonzero(peaks>max(.002,peaks.max()*.012))
                if len(nonzero)<5:continue
                y=y[max(0,nonzero[0]-4)*block:(nonzero[-1]+8)*block].copy()
                longest=max(0,np.diff(nonzero).max()-1)*.02
                pace=sum(c.isalnum() for c in phrase)*rate/len(y)
                penalty=abs(np.log(max(.01,pace)/11.5))+max(0,longest-.45)*1.45
                candidates.append((penalty,y))
            if not candidates:raise ValueError('Өөр хоолой сонгож дахин оролдоно уу.')
            y=min(candidates,key=lambda item:item[0])[1]
            if i:w.writeframes(bytes(2*int(rate*.18)))
            ramp=np.linspace(0,1,int(rate*.008))
            y[:len(ramp)]*=ramp
            y[-len(ramp):]*=ramp[::-1]
            w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())

