"""Compact OpenVoice V2 inference over a local Rainy track. No network or remote code."""
import wave
from pathlib import Path
from functools import lru_cache
import numpy as np

RATE=22050

def spectrum(path):
    with wave.open(str(path)) as f:
        if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(RATE,1,2):
            raise ValueError('22050 Гц моно PCM шаардлагатай.')
        x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float32')/32768
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,384,mode='reflect'),1024)[::256]
    window=np.hanning(1025)[:-1]
    return np.sqrt(abs(np.fft.rfft(frames*window,axis=-1))**2+1e-6).astype('float32')[None]

@lru_cache(maxsize=1)
def models(folder):
    import onnxruntime as ort
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=3
    return tuple(ort.InferenceSession(str(folder/(name+'.onnx')),opts,providers=['CPUExecutionProvider'])
                 for name in ('ref_encoder','converter'))

def infer(model,values):
    inputs={v.name:values[v.name].astype(np.float16 if v.type=='tensor(float16)' else np.float32)
            for v in model.get_inputs()}
    return model.run(None,inputs)[0].astype('float32')

def convert(folder,reference,sources,check,progress):
    encoder,converter=models(folder)
    def embed(spec):
        return infer(encoder,dict(spec=spec)).reshape(1,256,1)
    target=embed(spectrum(reference))
    for i,(source,dest) in enumerate(sources):
        check()
        spec=spectrum(source)
        src=embed(spec)
        noise=np.random.default_rng(42).standard_normal((1,192,spec.shape[1]),dtype=np.float32)
        y=infer(converter,dict(spec=spec.transpose(0,2,1),noise=noise,src_se=src,tgt_se=target)).ravel()
        if not np.isfinite(y).all() or not len(y) or abs(y).max()<.001:
            raise ValueError('Хоолой хөрвүүлж чадсангүй. Жишээ бичлэгээ солино уу.')
        y-=y.mean()
        fade=min(len(y)//2,int(RATE*.012))
        if fade:
            ramp=np.linspace(0,1,fade)
            y[:fade]*=ramp
            y[-fade:]*=ramp[::-1]
        y*=.91/max(.01,abs(y).max())
        with wave.open(str(dest),'wb') as w:
            w.setparams((1,2,RATE,0,'NONE',''))
            w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
        progress(40+59*(i+1)/len(sources))
