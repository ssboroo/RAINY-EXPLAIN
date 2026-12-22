"""Offline semantic ranking and scene-level decisions for the quick editor."""
import re,sys
from functools import lru_cache
from pathlib import Path
from frames import plan,FORMATS
from footage import PRESETS,resolve_media
from engine import DEFAULT_VOICE
from languages import OFFLINE

PACK=(Path(sys.executable) if getattr(sys,'frozen',False) else Path(__file__)).resolve().parent/'director'
TOPICS={
 'coffee':'Coffee beans, cafe, espresso, cappuccino. Кофе, кофены үр, кофе шоп, капучино.',
 'signal':'Podcast, voice recording, audio waveform, rhythm, music. Хөгжим, дуу хоолой, хэмнэл, подкаст.',
 'orbit':'Galaxy, planets, atoms and physics. Сансар, гариг, атом, тойрог зам, физик.',
 'aurora':'Northern lights, dreamy sky, dawn. Туйлын туяа, үүрийн гэгээ, мөрөөдөл.',
 'flow':'Step by step instructions and process. Үе шат, хийх заавар, дараалал.',
 'phone':'Mobile application or smartphone screen. Утас, аппликэйшн, гар утасны дэлгэц.',
 'route':'Parcel shipping to your home, directions and travel. Аяллын зам, тээвэр, хүргэлт.',
 'action':'Register, contact us, subscribe or buy now. Худалдан авах, захиалах, бүртгүүлэх уриалга.',
 'product':'Product features and business services. Бүтээгдэхүүний давуу тал, үйлчилгээ.',
 'type':'Storytelling, opinion or explanation. Түүх, тайлбар, хүүрнэл, бодол.',
}
@lru_cache(1)
def model():
    import onnxruntime as ort
    from tokenizers import Tokenizer
    options=ort.SessionOptions()
    options.intra_op_num_threads=3
    session=ort.InferenceSession(str(PACK/'model.onnx'),options,providers=['CPUExecutionProvider'])
    tok=Tokenizer.from_file(str(PACK/'tokenizer.json'))
    tok.enable_padding(pad_id=1,pad_token='<pad>')
    tok.enable_truncation(max_length=128)
    return session,tok

def embed(texts):
    import numpy as np
    session,tok=model()
    result=[]
    for offset in range(0,len(texts),8):
        batch=tok.encode_batch(['query: '+s for s in texts[offset:offset+8]])
        ids=np.array([e.ids for e in batch],dtype=np.int64)
        mask=np.array([e.attention_mask for e in batch],dtype=np.int64)
        inputs=dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids))
        hidden=session.run(None,{x.name:inputs[x.name] for x in session.get_inputs()})[0]
        pooled=(hidden*mask[:,:,None]).sum(1)/mask.sum(1,keepdims=True)
        result.append(pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-9))
    return np.vstack(result)

@lru_cache(1)
def prototypes():
    return embed(list(TOPICS.values()))

def rank(title,lines):
    if not (PACK/'model.onnx').is_file():return [None]*len(lines)
    scores=embed([title,*lines])@prototypes().T
    result=[]
    for row in scores[1:]:
        weighted=.88*row+.12*scores[0]
        second,first=weighted.argsort()[-2:]
        result.append(list(TOPICS)[first] if weighted[first]-weighted[second]>.018 else None)
    return result

@lru_cache(1)
def identifier():
    from langid.langid import LanguageIdentifier,model as data
    detector=LanguageIdentifier.from_modelstring(data)
    detector.set_languages([v.split('-')[0] for v in OFFLINE.values()])
    return detector

def speaker(text):
    if re.search('[өү]',text.lower()):return DEFAULT_VOICE
    lang=identifier().classify(text)[0]
    return next((k for k,v in OFFLINE.items() if k and v.split('-')[0]==lang),DEFAULT_VOICE)

def direct(title,lines,available=None):
    if available is None:
        available=set()
        for key in PRESETS:
            try:resolve_media(key)
            except ValueError:continue
            available.add(key)
    modes,media={},{}
    topics=rank(title,lines)
    for i,line in enumerate(lines):
        mode=plan(title,line,i,len(lines))
        topic=topics[i]
        text=(line+' '+(title if i==0 else '')).casefold()
        for key,pattern in [('coffee',r'кофе|coffee|espresso|cappuccino|кафе|kaffee'),
                            ('orbit',r'сансар|гариг|орбит|атом|galaxy|planet|solar system'),
                            ('signal',r'хөгжим|подкаст|дууны долгион|music|podcast|audio'),
                            ('aurora',r'туйлын туяа|aurora|northern lights')]:
            if re.search(pattern,text):
                topic=key
                break
        if mode in ('intro','product','type'):
            if topic in available and topic not in list(media.values())[-2:]:
                media[i]=topic
            elif topic in ('flow','phone','route','action','product','type') and (i or topic!='type'):
                mode=topic
            elif i and modes.get(i-1)==mode:
                mode='type' if mode=='product' else 'product'
        modes[i]=mode
    return modes,media

def settings(title,lines,aspect):
    text=' '.join(lines)
    if re.search(r'reels?|shorts?|tiktok|босоо|9:16',title,re.I):aspect=list(FORMATS)[1]
    elif re.search(r'дөрвөлжин|1:1',title,re.I):aspect=list(FORMATS)[2]
    educational=bool(re.search(r'тайлбар|хичээл|сургалт|lesson|tutorial',title,re.I))
    short=aspect==list(FORMATS)[1]
    return dict(aspect=aspect,speed=95 if educational else 105 if short else 100,
                transition=6 if short else 12,voice=speaker(text))
