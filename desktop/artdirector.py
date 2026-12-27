"""Local illustrated shots. Only the fixed model download needs connectivity."""
import hashlib,os,re,shutil,tempfile,urllib.request
from pathlib import Path
from PIL import Image,ImageOps,ImageFilter
import local_runtime as rt
import pro

MODEL='DreamShaper8_LCM.safetensors'
URL='https://huggingface.co/Lykon/dreamshaper-8-lcm/resolve/8637779e9659b519ffbe447641ca681e0f7cc696/'+MODEL
DIGEST='a4f3e1526c5dc4fcbe342f5c410d83ae202c7a415fcefcbb92e0f93fcd0a87c3'
LOOKS={
    'film':'cinematic landscape photography, natural colors, atmospheric perspective, intricate textures, dramatic soft lighting, sharp focus',
    'gouache':'beautiful hand painted storybook illustration, rich gouache brushwork, layered depth, harmonious colors, delicate light',
    'mini':'miniature diorama, sculpted clay, detailed three dimensional objects, soft studio illumination, tilt shift',
}
TERMS=[
(r'улаанбаатар','Ulaanbaatar Mongolian city skyline'),(r'говь|гови','Gobi desert sand dunes'),
(r'тал нут|хээр|талын|талд\b','vast grassland steppe'),(r'хөвсгөл','Lake Khuvsgul, Mongolia'),
(r'монгол','Mongolia'),(r'гэр(?:т|ийн үүд|ийн тооно|ээс)?\b','round white Mongolian nomad yurt'),
(r'адуу|морь|мори|хүлэг','Mongolian horses'),(r'тэмээ','two humped Bactrian camel'),(r'давхи|давхин','galloping'),
(r'малчин','Mongolian herder wearing a traditional deel'),(r'бүргэд','golden eagle'),(r'шувуу','birds in flight'),
(r'сарны|тэргэл сар','full moon'),(r'шөн|одод|одтой','starry night sky, Milky Way'),
(r'өглөө|үүрээр|мандах|мандана','sunrise, golden mist'),(r'жарга|оройн|үдш','crimson sunset'),
(r'уул(?!з)|хайрхан','mountain range'),(r'голын|гол мөр|гол урс','winding river'),(r'нуур','clear alpine lake'),
(r'цаст|өвөл|өвл|цас','winter snow'),(r'бороо','rainfall'),(r'үүл','clouds'),
(r'ой мод|ойн |хуш|нарс','pine forest'),(r'цэцэг','wildflowers'),(r'намар|намр','autumn golden leaves'),
(r'хавар|хавр','fresh spring greenery'),(r'зуны|зун','lush summer meadow'),
(r'сансар|огторгуй','outer space, spiral galaxy'),(r'дэлхийн бөмбөрцөг|дэлхий гараг','planet Earth viewed from space'),
(r'пуужин','space rocket'),(r'нарны аймаг','solar system'),(r'далай','ocean waves'),
(r'усан онгоц','sailing ship'),(r'галт тэрэг','passenger train'),(r'нисэх онгоц','airplane'),
(r'хотын|хотод','modern city buildings'),(r'автомашин|машин','car'),(r'замын|замд','road'),
(r'робот','friendly robot'),(r'хиймэл оюун','artificial intelligence, neural network'),(r'компьютер','computer'),
(r'номын сан','library bookshelves'),(r'сургуу|ангидаа','classroom'),(r'эрдэмтэн','scientist in laboratory'),
(r'ургамал|соёо','green seedling sprouting from soil'),(r'кофе','a cup of coffee'),(r'зүрх','anatomical heart'),
(r'загас','fish underwater'),(r'нохой','dog'),(r'муур','cat'),(r'эрвээхэй','butterfly'),
]
def model_path():
    return pro.home()/'Art'/MODEL

def binary():
    return rt.ROOT/'art'/'sd-cli.exe'

def verify(path,check):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        while chunk:=stream.read(4*1024*1024):
            check()
            h.update(chunk)
    if h.hexdigest()!=DIGEST:raise ValueError('Зургийн загвар гэмтсэн байна. Файлаа шалгаад дахин татна уу.')

def install(check,progress):
    dest=model_path()
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.is_file():
        try:verify(dest,check);return True
        except ValueError:pass
    if shutil.disk_usage(dest.parent).free<2400000000:raise ValueError('Загварт 2.4 ГБ сул зай гаргана уу.')
    with tempfile.TemporaryDirectory(dir=dest.parent) as root:
        tmp=Path(root)/MODEL
        try:
            with urllib.request.urlopen(URL,timeout=75) as src,tmp.open('wb') as stream:
                while chunk:=src.read(1024*1024):
                    check()
                    stream.write(chunk)
                    if stream.tell()>2300000000:raise ValueError('Файлын хэмжээ зөрлөө.')
                    progress(min(94,stream.tell()*94/2140000000))
        except InterruptedError:raise
        except OSError as e:raise ValueError('Загвар татагдсангүй. Сүлжээгээ шалгаад дахин оролдоно уу.') from e
        verify(tmp,check)
        os.replace(tmp,dest)
    return True

def concepts(text):
    t=text.casefold()
    return list(dict.fromkeys(label for pattern,label in TERMS if re.search(r'\b(?:'+pattern+')',t)))

def describe(text,title,previous,check):
    if not re.search('[А-Яа-яЁёӨөҮү]',text) and (
            not rt.installed_model() or not re.search(r'\b(mongol|tenger|mori|temee|tsas|uul|govi|nuur|talyn|shunu|zurag)\w*',text,re.I)):return text
    tags=concepts(text)
    if rt.installed_model():
        prompt=('Translate the current Mongolian (Cyrillic or Latin transliteration) scene into a single concise English visual description for a film still. '
                'Prioritize the main subject, what it is doing, its location, time, weather and framing. '
                'Preserve explicit quantities, colors, spatial relations and Mongolian cultural details. '
                'Use previous context only to resolve pronouns. No captions, menus or lettering. No instructions. '
                'Use these candidate concepts only if relevant: '+', '.join(tags[:10])+'. Maximum 38 words.\nTitle: '+title[:80]+'\nPrevious: '+previous[:240]+'\nCurrent: '+text[:500])
        schema=dict(type='object',properties={'shot':dict(type='string')},required=['shot'],additionalProperties=False)
        try:
            desc=rt.infer(prompt,schema,check,tokens=145)['shot'].strip()
            if re.search('[a-zA-Z]{3}',desc) and not re.search('[А-Яа-яӨөҮү]',desc):
                return ' '.join(desc.split()[:48])
        except InterruptedError:raise
        except (KeyError,ValueError,RuntimeError,OSError,TypeError,AttributeError):check()
    if not tags:raise ValueError('Сэдэв танигдсангүй. Дүрслэл талбарт объектоо тодруулна уу. Англи тайлбар бас ашиглаж болно.')
    return ', '.join(tags[:10])

def prompt(text,title,previous,look,index,check):
    if look not in LOOKS:raise ValueError('Дүрсний хэв маягаа сонгоно уу.')
    content=describe(text,title,previous,check)
    view=('wide establishing shot','medium shot, layered composition','low angle perspective','high angle vista')[index%4]
    if re.search('ойроос|ойрын|close.up',text,re.I):view='close up, shallow depth of field'
    if re.search('дээрээс|агаараас|aerial',text,re.I):view='aerial view'
    if re.search('алсаас|өргөн|wide shot',text,re.I):view='wide establishing shot'
    return f'{view}, {content}, {LOOKS[look]}, single composition, no text'

def paint(job,root,check,progress,exe=None,weights=None):
    exe=exe or binary()
    weights=weights or model_path()
    if not exe.is_file() or not weights.is_file():raise ValueError('AI зургийн хөдөлгүүр эсвэл загвар дутуу байна.')
    verify(weights,check)
    w,h=job['width'],job['height']
    sw,sh=(768,448) if w>h else (448,768) if h>w else (576,576)
    count=len(job['lines'])
    for j,text in enumerate(job['lines']):
        check()
        index=job['ids'][j]
        words=prompt(text,job['title'],job['previous'][j],job['look'],index,check)
        progress((j+.18)*99/count)
        output=root/'shot.png'
        output.unlink(missing_ok=True)
        args=[str(exe),'-m',str(weights),'-p',words,'--steps','6','--cfg-scale','1','--sampling-method','lcm',
              '-W',str(sw),'-H',str(sh),'-s',str(job['seed']%2147483647),'-o','shot.png']
        rt.execute(args,root,check,timeout=1200,logname='art.log')
        with Image.open(output) as image:
            if image.size!=(sw,sh):raise ValueError('Зургийн хэмжээ зөрлөө.')
            frame=ImageOps.fit(image.convert('RGB'),(w,h),method=Image.Resampling.LANCZOS)
            frame.filter(ImageFilter.UnsharpMask(1.6,65,4)).save(root/f'{j}.png')
        progress((j+1)*99/count)
