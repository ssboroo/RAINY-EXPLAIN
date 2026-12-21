"""Compare voice indices on fixed public prompts, never on classroom data."""
import os, re, json, tempfile, logging
from pathlib import Path
from statistics import mean
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from huggingface_hub import snapshot_download
import torch
from voice_pack import prepare
from narration import spoken

PROMPTS=['Нарны дулаанаар ус ууршиж агаарт дэгдэнэ.',
         'Өнөөдөр бид шинэ хичээл үзэж, хамтдаа бодлого бодно.']
HOLDOUT='Монголын эзэнт гүрэн 1206 онд байгуулагдсан.'
ASR='bayartsogt/wav2vec2-large-xlsr-mongolian-v1'

def norm(text):
    return re.sub('[^а-яөүё]','',text.lower())

def error(expected,actual):
    a,b=norm(expected),norm(actual)
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        curr=[i]
        for j,y in enumerate(b,1):
            curr.append(min(curr[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=curr
    return prev[-1]/max(1,len(a))

def measure(path):
    x,sr=sf.read(path)
    if x.ndim==2:x=x.mean(axis=1)
    x=resample_poly(x,16000,sr).astype('float32')
    x=x[:len(x)//320*320]
    rms=np.mean(x.reshape(-1,320)**2,axis=1)**.5
    active=np.flatnonzero(rms>max(.001,rms.max()*.014))
    if not len(active):raise ValueError('No audible speech')
    cut=x[max(0,active[0]-3)*320:(active[-1]+5)*320]
    gap=max(0,np.diff(active).max(initial=1)-1)*.02
    return cut,float(gap)

def main():
    from TTS.utils.synthesizer import Synthesizer
    from transformers import Wav2Vec2Processor,Wav2Vec2ForCTC
    import random
    torch.set_num_threads(3)
    torch.manual_seed(42)
    np.random.seed(42)
    random.seed(42)
    out=Path('data/voices')
    out.mkdir(parents=True,exist_ok=True)
    model=snapshot_download('Bokhbat/mongolian-vits-tts',revision='61ec0fb022be472719954a2ee29949da33c32cfd',
        allow_patterns=['config.json','best_model.pth','speakers.pth'])
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        pack=Path(prepare(model,root/'model'))
        synth=Synthesizer(str(pack/'best_model.pth'),str(pack/'config.json'),str(pack/'speakers.pth'),use_cuda=False)
        names=synth.tts_model.speaker_manager.speaker_names
        indices=np.linspace(0,len(names)-1,16,dtype=int).tolist()
        for i in indices:
            for j,s in enumerate(PROMPTS+[HOLDOUT]):
                wav=synth.tts(spoken(s),speaker_name=names[i])
                synth.save_wav(wav,str(root/f'{i}-{j}.wav'))
            print('Rendered index',i,flush=True)
        del synth
        processor=Wav2Vec2Processor.from_pretrained(ASR)
        net=Wav2Vec2ForCTC.from_pretrained(ASR).eval()
        results=[]
        for i in indices:
            rows=[]
            for j,s in enumerate(PROMPTS+[HOLDOUT]):
                x,gap=measure(root/f'{i}-{j}.wav')
                words=spoken(s)
                feat=processor(x[:16000*20],sampling_rate=16000,return_tensors='pt')
                with torch.inference_mode():
                    logits=net(feat.input_values).logits
                heard=processor.batch_decode(logits.argmax(dim=-1))[0]
                rows.append(dict(cer=round(error(words,heard),4),seconds=round(len(x)/16000,3),
                                 gap=round(gap,2),rate=round(len(norm(words))*16000/len(x),2),heard=heard))
            score=mean(r['cer']+.02*abs(r['rate']-11)+.3*max(r['gap']-.45,0) for r in rows[:-1])
            results.append(dict(index=i,score=round(score,4),samples=rows))
            print('MEASURE',i,round(score,4),rows,flush=True)
        results.sort(key=lambda r:r['score'])
        (out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
        for i in {0,*[r['index'] for r in results[:4]]}:
            samples=[measure(root/f'{i}-{j}.wav')[0] for j in range(3)]
            sf.write(out/f'voice-{i}.wav',np.concatenate([np.r_[x,np.zeros(6400)] for x in samples]),16000)

if __name__=='__main__':main()
