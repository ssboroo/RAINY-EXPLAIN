"""Mongolian spoken forms, scene-level synthesis and mastering."""
import json, os, re, subprocess as sp, tempfile, wave
from array import array
from functools import lru_cache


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
    # Apply spoken forms only to synthesis, never to subtitles or titles.
    abbreviations={"MCP":"эм си пи","CPU":"си пи юү","GPU":"жи пи юү","API":"эй пи ай",
                   "3D":"гурван хэмжээст","2D":"хоёр хэмжээст","4K":"дөрвөн кэй","AI":"эй ай","SVG":"эс ви жи","PNG":"пи эн жи","JPEG":"жэй пэг",
                   "MP3":"эм пи гурав","MP4":"эм пи дөрөв","WAV":"вэйв","PDF":"пи ди эф",
                   "QR":"кью ар","USB":"юу эс би","IT":"ай ти","SMS":"эс эм эс",
                   "HD":"эйч ди","ChatGPT":"чат жи пи ти","OpenAI":"өү пэн эй ай",
                   "YouTube":"юү түб","Facebook":"фэйсбүүк","RAINY":"рэйни","EXPLAIN":"эксплэйн"}
    for word,value in abbreviations.items():
        text=re.sub(r'(?<!\w)'+word+r'(?!\w)',value,text,flags=re.I)
    def date_words(m):
        from datetime import date
        year,month,day=map(int,m.groups())
        try: date(year,month,day)
        except ValueError: return m[0]
        ordinal=['нэгдүгээр','хоёрдугаар','гуравдугаар','дөрөвдүгээр','тавдугаар',
                 'зургаадугаар','долдугаар','наймдугаар','есдүгээр','аравдугаар',
                 'арван нэгдүгээр','арван хоёрдугаар'][month-1]
        return number(year,True)+' оны '+ordinal+' сарын '+number(day)
    text=re.sub(r'(?<!\d)(\d{4})[-./](\d{1,2})[-./](\d{1,2})(?!\d)',date_words,text)
    text=re.sub(r'(?i)(утас|дугаар|холбоо барих)\s*[:.]?\s*(\d{4})[ -]?(\d{4})(?!\d)',
                lambda m:m[1]+' '+', '.join(' '.join(DIGITS[int(n)] for n in part) for part in m.groups()[1:]),text)
    def clock(m):
        hour,minute=map(int,m.groups())
        phrase=number(hour,True)+' цаг'
        return phrase+(' '+number(minute,True)+' минут' if minute else '')
    text=re.sub(r'(?<![\d:])([01]?[0-9]|2[0-3]):([0-5][0-9])(?![\d:])',clock,text)
    for symbol,unit in [('км²','квадрат километр'),('см²','квадрат сантиметр'),('см³','шоо сантиметр'),
                        ('мг','миллиграмм'),('кВт','киловатт'),('Гц','герц'),('л','литр'),('г','грамм')]:
        text=re.sub(r'(?<=\d)\s*'+symbol+r'(?!\w)',' '+unit,text)
    text=re.sub(r'\b([0-9]{4})[–—]([0-9]{4})(?=\s+он)',r'\1 оноос \2',text)
    text=re.sub(r'(?<=\d)\s*°\s*([CС])', ' хэм',text)
    text=re.sub(r'(?<!\w)НҮБ(?!\w)','Нэгдсэн Үндэстний Байгууллага',text)
    text=re.sub(r'(?<!\w)УБ(?!\w)','Улаанбаатар',text)
    text=re.sub(r'(?<=\d)\s*м²',' квадрат метр',text)
    text=re.sub(r'(?<=\d)\s*м³',' шоо метр',text)
    text=text.replace('MP4','эм пи дөрөв').replace('°С','°C')
    text=re.sub(r'([0-9]+(?:\.[0-9]+)?)\s*км/ц(?:аг)?(?!\w)',r'цагт \1 километр',text)
    text=re.sub(r'([0-9]+(?:\.[0-9]+)?)\s*м/с(?!\w)',r'секундэд \1 метр',text)
    if '=' in text:
        text=re.sub(r'(?<=\d)\s*([*/])\s*(?=\d)',lambda m:' үржих ' if m[1]=='*' else ' хуваах ',text)
    def ordinal(m):
        n=int(m[1])
        suffix=m[2]
        if suffix=='р':
            suffix='дүгээр' if n%10 in (1,4,9) or n%100==40 else 'дугаар'
        return number(n)+suffix
    text=re.sub(r'\b([0-9]{1,4})\s*-\s*(р|дугаар|дүгээр)\b',ordinal,text)
    text=re.sub(r'(?<!\w)[-−](?=\d)','хасах ',text)
    text=re.sub(r'(?<=\d)\s*(?=кг|км|см|мм|мл|м\b)',' ',text)
    def fraction(m):
        denominator=['аравны','зууны','мянганы'][len(m[2])-1]
        return number(int(m[1]))+' бүхэл '+denominator+' '+number(int(m[2]))
    text=re.sub(r'(?<![\w.])([0-9]{1,12})\.([0-9]{1,3})(?![\d.]\d|\d)',fraction,text)
    text=re.sub(r'(?<=\d)\s*−\s*(?=\d)',' хасах ',text)
    text=re.sub(r'(?<=\d)\s*-\s*(?=\d)',' хасах ' if '=' in text else ' болон ',text)
    text=re.sub(r'(?<!\w)[-−](?=\d)','хасах ',text)
    text=re.sub(r'(?<=\d),(?=\d{3}(?:\D|$))','',text)
    def convert(m):
        raw=m[0]
        if len(raw)>12 or (len(raw)>1 and raw.startswith('0')):
            return ' '.join(DIGITS[int(x)] for x in raw)
        units=r'\s*(?:он|жил|сар|өдөр|хүн|хэм|герц|киловатт|литр|грамм|миллиграмм|километр|метр|квадрат|шоо|минут|цаг|секунд|төгрөг|кг|км|см|мм|мл|м\b|%|₮|°C|ширхэг|удаа|сурагч)'
        return number(int(raw),bool(re.match(units,text[m.end():])))
    text=re.sub(r'(?<!\w)([0-9]{1,12})\.([0-9]+)',lambda m:number(int(m[1]))+' бүхэл '+ ' '.join(DIGITS[int(x)] for x in m[2]),text)
    text=re.sub('[0-9]+',convert,text)
    for key,value in WORDS.items():
        pattern=r'(?<!\w)'+re.escape(key)+r'(?!\w)' if key.isalnum() else re.escape(key)
        text=re.sub(pattern,' '+value+' ',text)
    return re.sub(r'\s+([.,!?])',r'\1',' '.join(text.split()))

@lru_cache(maxsize=1)
def voices():
    if not os.getenv('BORODUB_WORKER') or os.getenv('VOICE_ENGINE')!='vits':
        return ()
    from voice_pack import prepare
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        model=prepare(os.environ['VOICE_MODEL'],Path(tmp)/'vits')
        data=sp.check_output([os.getenv('BORODUB_PYTHON','python'),os.environ['BORODUB_WORKER'],'list-voices',model],timeout=240)
        names=json.loads(data.decode().splitlines()[-1])['result']['voices']
        if not names:raise ValueError('No Mongolian voices installed')
        return tuple(names)

def check_audio(file):
    with wave.open(str(file)) as wav:
        frames=wav.getnframes()
        if wav.getframerate()!=48000 or wav.getnchannels()!=1 or not 4800<frames<=89*48000:
            raise ValueError('Invalid speech duration or format')
        if max(array('h',wav.readframes(frames)),default=0)<300:
            raise ValueError('Silent speech')

def phrases_for(line):
    # Keep short clauses together. Long sentences break at punctuation or a word boundary.
    text=spoken(line)
    parts=[]
    # Keep an audible pause at internal sentence boundaries even in short scenes.
    chunks=re.split(r'(?<=[!?…])\s+|(?<=\.)\s+(?=[А-ЯӨҮа-яөү])',text)
    if len(chunks)>1 and all(len(c)>3 for c in chunks):
        return [v for c in chunks for v in _split_phrase(c)]
    return _split_phrase(text)

def _split_phrase(text):
    parts=[]
    while len(text)>115:
        end=max(text.rfind(c,42,112) for c in (',',';','.',':','?','!'))
        cut=end+1 if end>=0 else text.rfind(' ',40,110)
        if cut<=0:cut=110
        parts.append(text[:cut].strip())
        text=text[cut:].strip()
    return parts+[text] if text else parts

def master(raws,dest,speed,encoder='ffmpeg',pitch=0,profile='neutral'):
    args=[encoder,'-nostdin','-loglevel','error','-y']
    filters=[]
    for j,raw in enumerate(raws):
        args.extend(['-i',raw])
        gap=',apad=pad_dur=0.19' if j<len(raws)-1 else ''
        filters.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=mono,asetpts=PTS-STARTPTS{gap}[v{j}]')
    join=''.join(f'[v{j}]' for j in range(len(raws)))
    # Compensate pitch changes in tempo so the speed control stays independent.
    ratio=2**(pitch/12)
    eq={"neutral":"","warm":"equalizer=f=210:t=q:w=1:g=2,",
        "clear":"equalizer=f=3000:t=q:w=1:g=2.5,",
        "lively":"equalizer=f=4500:t=q:w=1:g=1.8,"}[profile]
    tuning=f'asetrate={round(48000*ratio)},aresample=48000,' if pitch else ''
    filters.append(join+f'concat=n={len(raws)}:v=0:a=1,highpass=f=65,lowpass=f=10000,adeclick,'
                    f'{eq}{tuning}atempo={speed/100/ratio},acompressor=threshold=0.14:ratio=2:attack=10:release=120,'
                    'loudnorm=I=-17:TP=-2:LRA=8,aresample=48000,afade=t=in:d=0.012,adelay=210:all=1[out]')
    sp.run([*args,'-filter_complex',';'.join(filters),'-map','[out]','-c:a','pcm_s16le',dest],check=True,timeout=90)
    check_audio(dest)

def synthesize(folder,lines,speaker=None,speed=100):
    engine=os.getenv('VOICE_ENGINE','oron')
    worker=os.getenv('BORODUB_WORKER')
    fallback=os.getenv('ESPEAK_BIN')
    if not worker and not fallback:return []
    groups=[phrases_for(line) for line in lines]
    phrases=[part for group in groups for part in group]
    if any(not group for group in groups):raise ValueError('Empty speech')
    if worker:
        runtime=os.getenv('BORODUB_PYTHON','python')
        model=os.environ['VOICE_MODEL']
        if engine=="vits":
            from voice_pack import prepare
            model=prepare(model,folder/"vits")
        speaker=speaker or os.getenv('SPEAKER')
        if engine=='vits' and not speaker:
            speaker=voices()[int(os.getenv('VOICE_INDEX','0'))]
        script=folder/'script.json'
        script.write_text(json.dumps([dict(id=i,text=s) for i,s in enumerate(phrases)]))
        sp.run([runtime,worker,'synthesize-batch',engine,script,folder,model,'--speaker',speaker or 'female'],
               check=True,timeout=900,stdout=sp.DEVNULL)
    sources=[]
    for i,phrase in enumerate(phrases):
        raw=folder/f'line_{i:05d}.wav'
        if not worker:
            sp.run([fallback,'-v','mn','-s','142','-p','44','-g','3','-w',raw,'--stdin'],
                   input=phrase.encode(),check=True,timeout=30)
        sources.append(raw)
    files=[]
    offset=0
    for i,group in enumerate(groups):
        mastered=folder/f'voice{i}.wav'
        master(sources[offset:offset+len(group)],mastered,speed)
        offset+=len(group)
        files.append(mastered)
    return files
