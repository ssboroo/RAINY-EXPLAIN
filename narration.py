"""Mongolian spoken forms, scene-level synthesis and mastering."""
import json, os, re, subprocess as sp
from pronunciation import normalize
from speech_audio import choose, filters

STYLES={
    'lesson':('Тайлбар',1.00,.57,.65,11.5),
    'slow':('Удаан, тод',1.12,.51,.55,10.0),
    'brief':('Товч, хурдан',.91,.56,.64,13.0),
}
DEFAULT_INDEX=66
PRESETS={'auto':('Санал болгох',None),'original':('Хоолой 01',0),'bright':('Хоолой 11',10),'alt':('Хоолой 21',20)}

def neural():
    return bool(os.getenv('BORODUB_WORKER')) and os.getenv('VOICE_ENGINE')=='vits' and not os.getenv('SPEAKER')



DIGITS='тэг нэг хоёр гурав дөрөв тав зургаа долоо найм ес'.split()
ATTR='тэг нэг хоёр гурван дөрвөн таван зургаан долоон найман есөн'.split()
TENS='тэг арав хорь гуч дөч тавь жар дал ная ер'.split()
JOIN='тэг арван хорин гучин дөчин тавин жаран далан наян ерэн'.split()
WORDS={'AI':'эй ай','PDF':'пи ди эф','MP4':'эм пи дөрөв','МУ':'Монгол Улс','ЭЕШ':'элсэлтийн ерөнхий шалгалт',
       'км':'километр','см':'сантиметр','мм':'миллиметр','кг':'килограмм','мл':'миллилитр','м':'метр',
       '°C':'цельсийн хэм','%':'хувь','₮':'төгрөг','×':'үржих','+':'нэмэх','−':'хасах','=':'тэнцүү','÷':'хуваах'}

def number(n,attr=False):
    if n<10:return (ATTR if attr else DIGITS)[n]
    if n<100:
        a,b=divmod(n,10)
        return (JOIN if b or attr else TENS)[a]+(' '+number(b,attr) if b else '')
    for unit,plain,joined in [(10**9,'тэрбум','тэрбум'),(10**6,'сая','сая'),(1000,'мянга','мянган'),(100,'зуу','зуун')]:
        if n>=unit:
            a,b=divmod(n,unit)
            return number(a,True)+' '+(joined if b or attr else plain)+(' '+number(b,attr) if b else '')

def spoken(text):
    text=normalize(text,number)
    text=text.replace('MP4','эм пи дөрөв')
    text=re.sub(r'(?<=\d)\s*(?=кг|км|см|мм|мл|м\b)',' ',text)
    text=re.sub(r'(?<=\d)\s*−\s*(?=\d)',' хасах ',text)
    text=re.sub(r'(?<=\d)\s*-\s*(?=\d)',' хасах ' if '=' in text else ' болон ',text)
    text=re.sub(r'(?<!\w)[-−](?=\d)','хасах ',text)
    text=re.sub(r'(?<=\d),(?=\d{3}(?:\D|$))','',text)
    def convert(m):
        raw=m[0]
        if len(raw)>12 or (len(raw)>1 and raw.startswith('0')):
            return ' '.join(DIGITS[int(x)] for x in raw)
        units=r'\s*(?:он|жил|сар|өдөр|хүн|кг|км|см|мм|мл|м\b|%|₮|°C|ширхэг|удаа|сурагч|хавтгай|куб|километр|метр)'
        return number(int(raw),bool(re.match(units,text[m.end():])))
    def decimal(m):
        units={1:'аравны',2:'зууны',3:'мянганы'}
        whole=number(int(m[1]))+' бүхэл '
        if len(m[2]) in units:return whole+units[len(m[2])]+' '+number(int(m[2]))
        return whole+' '.join(DIGITS[int(x)] for x in m[2])
    text=re.sub(r'(?<![\w.])([0-9]{1,12})\.([0-9]+)(?![0-9]|\.\d)',decimal,text)
    text=re.sub('[0-9]+',convert,text)
    for key,value in WORDS.items():
        pattern=r'(?<!\w)'+re.escape(key)+r'(?!\w)' if key.isalnum() else re.escape(key)
        text=re.sub(pattern,' '+value+' ',text)
    return re.sub(r'\s+([.,!?])',r'\1',' '.join(text.split()))

def synthesize(folder,lines,style='lesson',preset='auto'):
    _,length,noise,rhythm,rate=STYLES[style]
    index=PRESETS[preset][1]
    engine=os.getenv('VOICE_ENGINE','oron')
    worker=os.getenv('BORODUB_WORKER')
    fallback=os.getenv('ESPEAK_BIN')
    if not worker and not fallback:return []
    phrases=[spoken(s) for s in lines]
    takes=2 if worker and engine=="vits" else 1
    if worker:
        runtime=os.getenv('BORODUB_PYTHON','python')
        model=os.environ['VOICE_MODEL']
        if engine=="vits":
            from voice_pack import prepare
            model=prepare(model,folder/"vits",length,noise,rhythm)
        speaker=os.getenv('SPEAKER')
        if engine=='vits' and not speaker:
            data=sp.check_output([runtime,worker,'list-voices',model],timeout=240)
            names=json.loads(data.decode().splitlines()[-1])['result']['voices']
            index=int(os.getenv('VOICE_INDEX') or DEFAULT_INDEX) if index is None else index
            if not 0<=index<len(names):raise ValueError('Invalid VOICE_INDEX')
            speaker=names[index]
        script=folder/'script.json'
        script.write_text(json.dumps([dict(id=i,text=s) for i,s in enumerate(phrases*takes)]))
        sp.run([runtime,worker,'synthesize-batch',engine,script,folder,model,'--speaker',speaker or 'female'],
               check=True,timeout=900,stdout=sp.DEVNULL)
    files=[]
    for i,phrase in enumerate(phrases):
        raw=folder/f'line_{i:05d}.wav'
        if not worker:
            sp.run([fallback,'-v','mn','-s',str(round(142/length)),'-p','44','-g','3','-w',raw,'--stdin'],
                   input=phrase.encode(),check=True,timeout=30)
        mastered=folder/f'voice{i}.wav'
        reading=choose([folder/f'line_{i+k*len(lines):05d}.wav' for k in range(takes)],phrase,rate)
        sp.run(['ffmpeg','-loglevel','error','-y','-i',reading.source,'-af',filters(reading),'-ac','1',mastered],check=True,timeout=60)
        files.append(mastered)
    return files
