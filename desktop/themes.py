"""Project design tokens and reusable layout presets."""
import json,os,re
from pathlib import Path

THEMES={
 'Технологи':('#06152b','#103866','#55eafa','grid'),
 'Санхүү':('#091e23','#13493c','#7af0bd','bars'),
 'Кофе':('#231312','#663c27','#ffcb86','rings'),
 'Тансаг':('#171419','#463139','#f6d899','plain'),
 'Байгаль':('#09221c','#305036','#d0f193','waves'),
 'Сургалт':('#121c3a','#303477','#ffda73','grid'),
 'Эрүүл мэнд':('#032637','#0c5763','#9ff4ed','waves'),
 'Сансар':('#0d0928','#402562','#dcaeff','rings'),
 'Хөгжим':('#200b34','#672151','#ff9bce','bars'),
 'Спорт':('#101d22','#333940','#c3ff4d','stripes'),
 'Аялал':('#09243b','#146079','#ffe596','waves'),
 'Хямдрал':('#2c0d20','#821c32','#ffdf85','stripes'),
}
KEYWORDS=['технолог|хиймэл оюун|программ|tech|digital','санхүү|банк|мөнгө|finance|money',
          'кофе|coffee|espresso','гоёл|тансаг|luxury|beauty','байгаль|мод|forest|nature',
          'сургалт|хичээл|тайлбар|lesson|learn','эрүүл|эмнэл|health','сансар|гариг|атом|planet|space',
          'хөгжим|подкаст|music|audio','спорт|fitness|sport','аял|tour|travel','хямдрал|захиал|sale|discount']
PATTERNS=('plain','grid','rings','bars','waves','stripes')
def recommendations(title,text):
    scores={name:3*bool(re.search(rx,title,re.I))+bool(re.search(rx,text,re.I))
            for name,rx in zip(THEMES,KEYWORDS)}
    return sorted(THEMES,key=lambda name:-scores[name])

def validate(theme):
    if not isinstance(theme,(list,tuple)) or len(theme)!=4 or theme[3] not in PATTERNS:
        raise ValueError('Загварын төрөл буруу байна.')
    if not all(isinstance(c,str) and re.fullmatch('#[0-9a-fA-F]{6}',c) for c in theme[:3]):
        raise ValueError('Өнгийг #RRGGBB хэлбэрээр оруулна уу.')
    return tuple(theme)

def template(data):
    from frames import FORMATS,STYLES
    if (not isinstance(data,dict) or data.get('style') not in STYLES or
        data.get('aspect') not in FORMATS or data.get('transition') not in (0,6,12,24)):
        raise ValueError('Загварын тохиргоог шалгана уу.')
    return dict(theme=validate(data['theme']),style=data['style'],
                aspect=data['aspect'],transition=data['transition'])

def save_template(path,settings):
    import tempfile
    path=Path(path)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        f=Path(tmp)/'template.json'
        f.write_text(json.dumps(template(settings),ensure_ascii=False,indent=2),encoding='utf8')
        os.replace(f,path)

def load_template(path):
    return template(json.loads(Path(path).read_text(encoding='utf-8-sig')))
