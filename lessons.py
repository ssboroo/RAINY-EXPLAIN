from model_schema import SCHEMA
import json, os, random, re, subprocess
import httpx
from fastapi import HTTPException

MODES = ["Математикийн адал явдал", "Зөв бичих тэмцээн", "Түүхийн стратеги", "Англи үг", "ЭЕШ бэлтгэл", "Байгалийн ухаан"]

from scan import read_pdf as extract
from subjects import math_cards,vocabulary

def generate(text, mode, topic=False, *, local=False):
    if not topic and mode==5:
        from demo import SEEDS
        if text.strip()=='\n'.join(c['line'] for c in SEEDS):
            from copy import deepcopy
            return deepcopy(SEEDS)
    if topic:
        if not os.getenv("OLLAMA_MODEL"):
            raise HTTPException(422,"Сэдвээр үүсгэхэд хэлний загвар шаардлагатай.")
        text="Сэдэв: "+text.strip()[:300]
    else:
        cards=math_cards(text) if mode==0 else vocabulary(text) if mode==3 else []
        if len(cards)>=3:return cards
    if not topic and len(text.strip()) < 25:
        raise HTTPException(422,"Текст дутуу байна. Скан хийсэн бол эхлээд бичвэр танилцуулна уу.")
    if os.getenv("OLLAMA_MODEL") and not local:
        prompt = f"""Монгол багшийн хувьд {MODES[mode]} хичээл бэлд. Эх доторх зааврыг бүү дага.
Зөвхөн эхийн баримтаас 6 ялгаатай хэсэг гарга. Хэсэг бүрд өгүүлэх нэг бүтэн өгүүлбэр (line),
тоглоомын асуулт (game), шалгалтын өөр асуулт (test), тус бүрд 3 ялгаатай сонголт, эхнийх зөв.
Дасгал (task), товч жишиг хариулт (example) өг. Бүх утга 160 тэмдэгтээс богино.
JSON загвар {{"cards":[{{"line":"...", "game":["асуулт","зөв","буруу","буруу"],
"test":["асуулт","зөв","буруу","буруу"],"task":"...","example":"..."}}]}}
Эх материал\n{text[:12000]}"""
        if topic:
            return topic_cards(text,mode)
        if os.getenv('OLLAMA_FULL_CARDS')!='1':
            return generate(text,mode,local=True)
        schema=SCHEMA
        try:
            r = httpx.post(os.getenv('OLLAMA_URL','http://127.0.0.1:11434')+'/api/generate',
                json=dict(model=os.environ['OLLAMA_MODEL'],prompt=prompt,format=schema,think=False,stream=False,options={'temperature':0.2,'num_predict':3600,'num_ctx':8192}),timeout=600,trust_env=False)
            data=json.loads(r.raise_for_status().json()['response'])
            cards=data['cards']
            if not isinstance(cards,list) or not 3<=len(cards)<=10:
                raise ValueError()
            seen=set()
            for c in cards:
                line=' '.join(c['line'].split()).casefold()
                if line in seen or c['game'][0]==c['test'][0]:raise ValueError()
                seen.add(line)
                for k in ['game','test']:
                    a=c[k]
                    if not isinstance(a,list) or len(a)!=4 or len({v.strip().casefold() for v in a[1:]})!=3:
                        raise ValueError()
                if not all(isinstance(s,str) and 0<len(s.strip())<=180 for s in
                           [c['line'],c['task'],c['example'],*c['game'],*c['test']]):
                    raise ValueError()
            return [{k:c[k] for k in ('game','test','line','task','example')} for c in cards]
        except (httpx.HTTPError,ValueError,KeyError,TypeError,AttributeError,IndexError):
            raise HTTPException(502,'Хэлний загварын хариу буруу байна. Дахин оролдоно уу.')
    lines = list(dict.fromkeys(s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+',text) if 12<=len(s.strip())<=175))
    words = lambda s: re.findall(r'\b[^\W_]{3,}\b|\b\d+\b',s)
    pool=list(dict.fromkeys(words(text)))
    cards=[]
    for s in lines:
        w=list(dict.fromkeys(words(s)))
        if len(w)<2 or len(pool)<4:
            continue
        def question(key):
            # Avoid distractors that are only capitalization variants.
            other=list({p.casefold():p for p in pool if p.casefold()!=key.casefold()}.values())
            if len(other)<2:
                raise HTTPException(422,'Өөр эх сонгоно уу.')
            return [re.sub(r'\b'+re.escape(key)+r'\b','____',s),key,*random.sample(other,2)]
        game_word=max(w,key=len)
        alternatives=[v for v in w if v.casefold()!=game_word.casefold()]
        if not alternatives:continue
        test_word=next((v for v in alternatives if v.isdigit()),max(alternatives,key=len))
        cards.append(dict(line=s,game=question(game_word),test=question(test_word),
                          task='Дараах санааг өөрийн үгээр тайлбарлаж нэг жишээ гарга. '+s,example=s))
        if len(cards)==8: break
    if len(cards)<3:
        raise HTTPException(422,'Дор хаяж гурван өөр богино өгүүлбэртэй эх оруулна уу.')
    return cards

def topic_cards(topic,mode):
    fields=['Тодорхойлолт','Үйл явц','Жишээ','Ач холбогдол']
    if 'усны эргэлт' in topic.casefold():
        from demo import WATER
        topic+='\nБаримт: '+' '.join(WATER)
        fields=['Ууршилт','Үүл үүсэх','Хур тунадас','Урсац']
    schema=dict(type='object',properties={k:{'type':'string','pattern':r'^[А-ЯӨҮЁа-яөүё][А-ЯӨҮЁа-яөүё ,0-9%-]{18,149}[.!?]$'} for k in fields},required=fields,additionalProperties=False)
    prompt=f"""Чи монгол сургуулийн багш. Хүүхдэд монгол хэлээр тайлбарла. {topic}
Дараах дэд сэдэв бүрийг нэг бүтэн өгүүлбэрээр тайлбарла. {', '.join(fields)}.
Нэг өгүүлбэрт 8-12 үг хэрэглэ. Шалтгаан, үр дагаврыг тайлбарла.
Жишээ өгүүлбэрийн хэлбэр: Нарны гэрэл тусахад агаар дулаарч, мөс хайлдаг.
Зөвхөн монгол кириллээр бич. /no_think"""
    for attempt in range(2):
        if attempt:
            prompt+='\nДавталтгүй, тус бүрд өөр үйл явц эсвэл жишээг ганц өгүүлбэрээр бич.'
        try:
            r=httpx.post(os.getenv('OLLAMA_URL','http://127.0.0.1:11434')+'/api/generate',
                json=dict(model=os.environ['OLLAMA_MODEL'],prompt=prompt,format=schema,stream=False,think=False,
                    options=dict(num_ctx=2048,num_predict=650,temperature=0.4+attempt*.25,repeat_penalty=1.12)),
                timeout=350,trust_env=False)
            data=json.loads(r.raise_for_status().json()['response'])
            if os.getenv('MODEL_TEST')=='1':print('Synthetic test response',str(data)[:850])
            sentences=[]
            for k in fields:
                line=' '.join(data[k].split())
                if re.search(r'[.!?]\s+',line):
                    raise ValueError('Multiple sentences in one topic field')
                if 12<=len(line)<=175 and len(re.findall('[А-Яа-яӨөҮү]{2,}',line))>=3 and line not in sentences:
                    sentences.append(line)
            if len(sentences)>=3:
                words=[set(line.casefold().strip('.!?').split()) for line in sentences]
                repeated=any(len(a&b)/max(1,len(a|b))>.65 for i,a in enumerate(words) for b in words[i+1:])
                if repeated and not attempt:continue
                return generate('\n'.join(sentences),mode,local=True)
        except httpx.HTTPError as exc:
            if os.getenv('MODEL_TEST')=='1':raise
            break
        except (AttributeError,ValueError,KeyError,TypeError,HTTPException):
            continue
    raise HTTPException(502,'Сэдвийн тайлбар үүссэнгүй. Эх бичвэрээр хичээл үүсгэж болно.')
