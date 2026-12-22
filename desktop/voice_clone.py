"""OpenVoice V2 local tone transfer. Only derived embeddings are persisted."""
import json,os,re,subprocess,sys,tempfile,uuid,wave
from pathlib import Path
from functools import lru_cache
import numpy as np

ROOT=Path(os.getenv('LOCALAPPDATA',Path.home()))/'RainyExplain'/'Voices'
PACK=(Path(sys.executable) if getattr(sys,'frozen',False) else Path(__file__)).resolve().parent/'openvoice'
RATE=22050

@lru_cache(2)
def session(name):
    import onnxruntime as ort
    config=ort.SessionOptions()
    config.intra_op_num_threads=4
    config.inter_op_num_threads=1
    config.log_severity_level=3
    return ort.InferenceSession(str(PACK/(name+'.onnx')),config,providers=['CPUExecutionProvider'])

def samples(file,encoder,reference=False):
    data=subprocess.check_output([encoder,'-v','error','-nostdin','-protocol_whitelist','file,pipe',
        '-i',str(Path(file).resolve()),'-vn','-t','30' if reference else '90','-ac','1',
        '-ar',str(RATE),'-f','f32le','pipe:1'],timeout=60,stderr=subprocess.DEVNULL)
    a=np.frombuffer(data,dtype='<f4')
    if len(a)<(RATE*5 if reference else 1024) or not np.isfinite(a).all() or np.max(abs(a))<.008:
        raise ValueError('Тод, чимээгүй орчинд бичсэн 5–30 секундийн яриа сонгоно уу.')
    if reference:
        frames=a[:len(a)//441*441].reshape(-1,441)
        if (np.max(abs(frames),axis=1)>.025*np.max(abs(a))).sum()<120:
            raise ValueError('Яриа хэт богино байна. Илүү урт, тод бичлэг сонгоно уу.')
    return a*(.92/np.max(abs(a)))

def spectrum(x):
    windows=np.lib.stride_tricks.sliding_window_view(np.pad(x,384,mode='reflect'),1024)[::256]
    bins=np.fft.rfft(windows*np.hanning(1025)[:-1],axis=1)
    return np.ascontiguousarray(np.sqrt(np.abs(bins)**2+1e-6).T[None],dtype=np.float32)

def embed(spec):
    features=session('ref_encoder').run(None,{'spec':np.ascontiguousarray(spec.transpose(0,2,1))})[0]
    if features.size!=256 or not np.isfinite(features).all():raise ValueError('Дууны загварыг шалгана уу.')
    return features.reshape(1,256,1).astype(np.float32)

def location(key):
    if not isinstance(key,str) or not re.fullmatch('[0-9a-f]{32}',key):raise ValueError('Хоолойн дугаар буруу байна.')
    return ROOT/(key+'.json')

def profile(key):
    path=location(key)
    if not path.is_file():raise ValueError('Хадгалсан хоолой олдсонгүй. Миний хоолой хэсгээс дахин сонгоно уу.')
    data=json.loads(path.read_text(encoding='utf8'))
    values=np.asarray(data['embedding'],dtype=np.float32).reshape(1,256,1)
    if not np.isfinite(values).all() or np.max(abs(values))>100:raise ValueError('Хоолойн өгөгдөл буруу байна.')
    return str(data['name'])[:50],values

def listing():
    result={}
    for file in ROOT.glob('*.json'):
        try:result[file.stem]=profile(file.stem)[0]
        except (ValueError,KeyError,TypeError,OSError):continue
    return result

def create(name,file,encoder):
    name=name.strip()
    if not 1<=len(name)<=50:raise ValueError('Хоолойдоо 1–50 тэмдэгттэй нэр өгнө үү.')
    if name.casefold() in {n.casefold() for n in listing().values()}:raise ValueError('Энэ нэрийг ашигласан байна.')
    features=embed(spectrum(samples(file,encoder,True)))
    key=uuid.uuid4().hex
    ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        path=Path(tmp)/'voice.json'
        path.write_text(json.dumps(dict(name=name,embedding=features.flatten().tolist()),ensure_ascii=False),encoding='utf8')
        os.replace(path,location(key))
    return key

def transfer(source,dest,key,encoder):
    target=profile(key)[1]
    spec=spectrum(samples(source,encoder))
    noise=np.random.default_rng(0).standard_normal((1,192,spec.shape[-1])).astype(np.float32)
    args=dict(spec=spec,src_se=embed(spec),tgt_se=target,noise=noise)
    output=session('converter').run(None,args)[0].reshape(-1)
    if not np.isfinite(output).all() or np.max(abs(output))<.001:raise ValueError('Хоолойг хөрвүүлж чадсангүй.')
    pcm=(output*(30000/np.max(abs(output)))).astype('<i2')
    with wave.open(str(dest),'wb') as fp:
        fp.setparams((1,2,RATE,0,'NONE',''))
        fp.writeframes(pcm.tobytes())
