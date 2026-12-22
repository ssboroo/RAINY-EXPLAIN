"""Offline shot planning and optional open-ended geometry via local Ollama."""
import hashlib,json,re
from functools import lru_cache

PLACES={
 'space':'сансар|сарны|гариг|оддын|space|planet|moon|космос',
 'city':'хот|гудамж|барилга|улаанбаатар|city|street|город',
 'snow':'цас|өвөл|мөс|snow|winter|снег',
 'forest':r'ой мод|\bой\b|ойд|ойн |модон дунд|ширэнгэ|forest|woods|лесу',
 'desert':'говь|элс|цөл|desert|dune|пустын',
 'island':'далай|арал|тэнгис|эрэг дээр|ocean|island|beach|море',
 'steppe':'хөдөө|хээр|тал нутаг|нутаг|малчин|гэрийн гадаа|steppe|grassland|степь'}
ACTORS={'creature':r'\bлуу(?:ны|г|тай)?\b|мангас|амьтан|харь гаригийн|үлгэрийн|dragon|creature|alien|monster',
        'robot':'робот|robot|дроид','fox':'үнэг|fox|лиса','horse':'морь|морин|морид|адуу|horse|конь',
        'rocket':'пуужин|сансрын хөлөг|rocket|spaceship','human':'хүн|хүүхэд|хүү|охин|аялагч|малчин|залу[уү]|boy|girl|person|traveler|child|человек'}
ACTIONS={'jump':'үсэр|үср|харай|jump|прыга','run':r'\bгүй|давхи|уралд|run|gallop|бежит',
         'wave':'далла|мэндчил|мэндэл|wave|greet|машет','fly':'нис|хөөр|дүүл|fly|flies|launch|летит',
         'walk':'алх|явж|аялж|walk|идёт','idle':'зогс|амар|харна|rest|stand'}
COLORS={'#f35442':'улаан|red|красн','#45bfe9':'цэнхэр|хөх|blue|синий','#ffc149':'шар|алтлаг|gold|yellow',
        '#41ca90':'ногоон|green','#bf8cff':'нил ягаан|purple','#fbf8ef':'цагаан|white'}
SHAPES=('box','ball','cone','tube')
MOTIONS=('still','spin','float','orbit','bounce')
CAMERAS=('track','push','orbit')
def seed(text):
    return int.from_bytes(hashlib.blake2s(text.encode(),digest_size=4).digest(),'little')

def find(table,text,default):
    return next((k for k,pattern in table.items() if re.search(pattern,text,re.I)),default)

def check(spec):
    if not isinstance(spec,dict):raise ValueError('3D өгөгдөл буруу байна.')
    for key,options in [('place',PLACES),('actor',(*ACTORS,'none')),('action',ACTIONS),('camera',CAMERAS)]:
        if spec.get(key) not in options:raise ValueError('3D сонголт буруу байна. '+key)
    def color(c):return isinstance(c,str) and re.fullmatch('#[a-fA-F0-9]{6}',c)
    if not color(spec.get('color')):raise ValueError('3D өнгө буруу байна.')
    if type(spec.get('design',0))!=int:raise ValueError('3D загварын дугаар буруу байна.')
    parts=spec.get('parts',[])
    if not isinstance(parts,list) or len(parts)>64:raise ValueError('3D хэсгийн тоог шалгана уу.')
    for p in parts:
        if not isinstance(p,dict) or p.get('shape') not in SHAPES or p.get('motion') not in MOTIONS or not color(p.get('color')):
            raise ValueError('3D биетийн тохиргоо буруу байна.')
        for key,low,high in [('at',-10,10),('size',.02,8)]:
            vec=p.get(key)
            if not isinstance(vec,list) or len(vec)!=3 or any(type(v) not in (float,int) or not low<=v<=high for v in vec):
                raise ValueError('3D координат буруу байна.')
    if spec['actor']=='none' and not parts:raise ValueError('Үндсэн дүр эсвэл биет шаардлагатай.')
    return spec

@lru_cache(1)
def vectors():
    from director import embed
    return embed([v.replace('|',', ') for table in (PLACES,ACTORS,ACTIONS) for v in table.values()])

def props(text,color):
    """Assemble landmarks from independent shapes in the set coordinate system."""
    result=[]
    def add(shape,x,y,z,w,h,d,tint,motion='still'):
        result.append(dict(shape=shape,at=[x,y,z],size=[w,h,d],color=tint,motion=motion))
    if re.search('цайз|шилтгээн|castle|palace',text,re.I):
        add('box',0,1.4,6,6,2.8,1.4,'#aaa4c8')
        for x in (-2.7,0,2.7):
            height=5 if not x else 3.8
            add('tube',x,height/2,5,1.6,height,1.6,'#f7dabc')
            add('cone',x,height+.85,5,2,1.8,2,color)
            add('box',x,height-.92,4.21,.31,.83,.14,'#344469')
    if re.search('бөмбөлөг|balloon',text,re.I):
        add('ball',-2.3,3.3,3.4,1.6,2,1.6,color,'float')
        add('box',-2.3,2,3.4,.56,.45,.56,'#b76943','float')
    if re.search('эрдэнэ|талст|болор|crystal|gem',text,re.I):
        for x,h in [(-2,1.2),(1.9,1),(2.4,1.65)]:
            add('cone',x,h/2,1.6,.65,h,.6,'#65e0ff','spin')
    return result

def story(title,lines):
    from director import PACK,embed
    scores=None
    if (PACK/'model.onnx').is_file():
        scores=embed([title+' '+s for s in lines])@vectors().T
    shots={}
    place=find(PLACES,title,None)
    actor=find(ACTORS,title,None)
    color=find(COLORS,title,list(COLORS)[seed(title)%len(COLORS)])
    for i,line in enumerate(lines):
        def infer(table,start,default):
            if scores is None:return default
            row=scores[i,start:start+len(table)]
            a,b=row.argsort()[-2:]
            return list(table)[b] if row[b]-row[a]>.012 else default
        place=find(PLACES,line,place or infer(PLACES,0,'steppe'))
        actor=find(ACTORS,line,actor or infer(ACTORS,len(PLACES),'human'))
        action=find(ACTIONS,line,find(ACTIONS,title,infer(ACTIONS,len(PLACES)+len(ACTORS),'fly' if actor=='rocket' else 'walk')))
        color=find(COLORS,line,color)
        camera=find({'orbit':'тойр|orbit','push':'ойрт|close.up','track':'дага|track'},line,CAMERAS[i%3])
        shots[i]=dict(place=place,actor=actor,action=action,color=color,camera=camera)
        if actor=='creature':
            shots[i]['design']=seed(title)
        parts=props(title+' '+line,color)
        if parts:shots[i]['parts']=parts
    return shots

def imagine(title,lines,model):
    """Accept geometry only, without executable code, URLs or file references."""
    import http.client
    if not re.fullmatch(r'[a-zA-Z0-9_./:-]{1,96}',model):raise ValueError('Загварын нэрийг шалгана уу.')
    system=f"""Design a stylized 3D scene matching the supplied idea. Return a JSON object with a shots array, exactly one object per line. Keep character design consistent. Each shot: place one of {list(PLACES)}, actor one of {[*ACTORS,'none']}, action one of {list(ACTIONS)}, camera one of {CAMERAS}, color #RRGGBB, parts array. Invent the requested objects or creatures out of 5 to 24 parts. For subjects outside the actor list use actor none and build the entire subject from parts. Each part requires shape one of {SHAPES}, at [x,y,z] center (Y up, ground y=0, positive z away, camera at [0,2,-6]), size [width,height,depth] 0.02 to 8, color #RRGGBB, motion one of {MOTIONS}. Frame the hero within x -1.3..1.3 y 0..2.5, z near 0. If built-in actor is present place props behind it. No code."""
    result={}
    for start in range(0,len(lines),3):
        batch=lines[start:start+3]
        body=dict(model=model,format='json',stream=False,messages=[
            dict(role='system',content=system),dict(role='user',content=json.dumps(dict(title=title,lines=batch),ensure_ascii=False))])
        con=http.client.HTTPConnection('127.0.0.1',11434,timeout=180)
        try:
            con.request('POST','/api/chat',json.dumps(body).encode(),{'Content-Type':'application/json'})
            reply=con.getresponse()
            if reply.status!=200:raise ValueError('Ollama загварын нэрийг шалгана уу.')
            rows=json.loads(json.loads(reply.read(2_000_000))['message']['content'])['shots']
            if not isinstance(rows,list) or len(rows)!=len(batch):raise ValueError('Үзэгдлийн тоо тохирсонгүй.')
            for j,row in enumerate(rows):result[start+j]=check(row)
        finally:con.close()
    return result
