import hashlib, logging, time, shutil, tempfile
from fastapi.responses import Response
from narration import voices, synthesize
from scenes import main_scene
from typing import Literal
import io
import os, secrets, sqlite3, json, random
from pathlib import Path
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from lessons import generate, extract, MODES
from subjects import detect_mode
from movie import render
import billing
import maintenance
import threading
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    stop=threading.Event()
    thread=threading.Thread(target=maintenance.schedule,args=(ROOT,stop),daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()

signup_lock=threading.Lock()
requests_by_host={}
invoice_lock=threading.Lock()

ROOT=Path(os.getenv('DATA_DIR','data')).resolve()
ROOT.mkdir(exist_ok=True)
KEY=os.environ['TEACHER_KEY']
if len(KEY)<24 or not KEY.isascii(): raise RuntimeError("Set a long ASCII TEACHER_KEY")
app=FastAPI(lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)
app.mount('/static',StaticFiles(directory='static'))
worker=ThreadPoolExecutor(max_workers=1)

def db():
    con=sqlite3.connect(ROOT/'lessons.db',timeout=10,isolation_level=None)
    con.row_factory=sqlite3.Row
    return con

with closing(db()) as c:
    c.executescript("""
    CREATE TABLE IF NOT EXISTS lesson(id TEXT PRIMARY KEY,title TEXT,mode INTEGER,cards TEXT,state TEXT);
    CREATE TABLE IF NOT EXISTS creations(lid TEXT PRIMARY KEY,job TEXT,status TEXT,draft TEXT,live TEXT);
    CREATE TABLE IF NOT EXISTS pupil(token TEXT PRIMARY KEY,parent TEXT UNIQUE,lid TEXT,alias TEXT,answers TEXT,UNIQUE(lid,alias));
    CREATE TABLE IF NOT EXISTS teachers(id TEXT PRIMARY KEY,label TEXT,active INTEGER);
    CREATE TABLE IF NOT EXISTS work(token TEXT PRIMARY KEY,body TEXT,feedback TEXT);
    CREATE TABLE IF NOT EXISTS payments(id TEXT PRIMARY KEY,owner TEXT,amount INTEGER,paid INTEGER,qr TEXT,invoice TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS applications(id TEXT PRIMARY KEY,created INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS races(lid TEXT PRIMARY KEY,round_id TEXT NOT NULL,deadline REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS moves(lid TEXT NOT NULL,round_id TEXT NOT NULL,token TEXT NOT NULL,
        idx INTEGER NOT NULL,answer TEXT NOT NULL,at REAL NOT NULL,
        PRIMARY KEY(lid,round_id,token,idx));
    CREATE TABLE IF NOT EXISTS plans(owner TEXT PRIMARY KEY,expires INTEGER);

    """)

    if 'owner' not in [r[1] for r in c.execute('PRAGMA table_info(lesson)')]:
        c.execute("ALTER TABLE lesson ADD COLUMN owner TEXT DEFAULT 'root'")

    c.execute('BEGIN IMMEDIATE')
    for column,spec in [('studio','TEXT'),('speaker','TEXT'),('speed','INTEGER DEFAULT 100'),('media',"TEXT DEFAULT ''"),('voice_failed','INTEGER DEFAULT 0')]:
        if column not in [r[1] for r in c.execute('PRAGMA table_info(lesson)')]:
            c.execute(f'ALTER TABLE lesson ADD COLUMN {column} {spec}')
    if 'student_key' not in [r[1] for r in c.execute('PRAGMA table_info(pupil)')]:
        c.execute("ALTER TABLE pupil ADD COLUMN student_key TEXT")
        c.execute("ALTER TABLE pupil ADD COLUMN parent_key TEXT")
        c.execute("UPDATE pupil SET student_key=token,parent_key=parent")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS student_enrollment ON pupil(student_key,lid)")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS parent_enrollment ON pupil(parent_key,lid)")
    c.commit()

def identity(c,key):
    if key.isascii() and secrets.compare_digest(key,KEY): return 'root'
    digest=hashlib.sha256(key.encode()).hexdigest()
    if c.execute('SELECT 1 FROM teachers WHERE id=? AND active=1',(digest,)).fetchone():return digest

def teacher(key,lid=None):
    with closing(db()) as c:
        owner=identity(c,key)
        if not owner:raise HTTPException(403,'Багшийн түлхүүр буруу.')
        if lid and one(c,'SELECT owner FROM lesson WHERE id=?',lid)['owner']!=owner:
            raise HTTPException(403)
        return owner

def one(c,sql,arg):
    row=c.execute(sql,(arg,)).fetchone()
    if not row: raise HTTPException(404,'Олдсонгүй.')
    return dict(row)

def access(c,key,lid=None):
    if identity(c,key): return 'teacher',None
    p=c.execute('SELECT * FROM pupil WHERE (student_key=?1 OR parent_key=?1) AND (?2 IS NULL OR lid=?2)',(key,lid)).fetchone()
    if not p:raise HTTPException(404,'Түлхүүр эсвэл хичээл олдсонгүй.')
    return ('parent' if key==p['parent_key'] else 'student'),dict(p)

@app.middleware('http')
async def headers(request,call_next):
    r=await call_next(request)
    r.headers.update({'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
        'Content-Security-Policy':"default-src 'self'; connect-src 'self' blob:; img-src 'self' data: blob:; media-src blob: 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        'X-Content-Type-Options':'nosniff'})
    return r

@app.get('/')
def home(): return FileResponse('static/index.html')

class Registration(BaseModel):
    alias:str=Field(min_length=2,max_length=25)

@app.post('/api/register')
def register(body:Registration,request:Request):
    alias=' '.join(body.alias.split())
    if len(alias)<2:raise HTTPException(422,'Нэрээ бүтэн бичнэ үү.')
    host=request.client.host if request.client else 'local'
    now=time.time()
    with signup_lock, closing(db()) as c:
        for addr in list(requests_by_host):
            if requests_by_host[addr][-1]<now-3600:del requests_by_host[addr]
        hits=[stamp for stamp in requests_by_host.get(host,[]) if stamp>now-3600]
        if len(hits)>=5:raise HTTPException(429,'Хүсэлтийн хязгаарт хүрлээ. Нэг цагийн дараа оролдоно уу.')
        c.execute('BEGIN IMMEDIATE')
        c.execute('DELETE FROM teachers WHERE id IN (SELECT id FROM applications WHERE created<?)',(int(now)-7*86400,))
        c.execute('DELETE FROM applications WHERE created<?',(int(now)-7*86400,))
        if c.execute('SELECT count(*) FROM applications').fetchone()[0]>=100:
            raise HTTPException(503,'Хүсэлтийн жагсаалт дүүрсэн байна.')
        key=secrets.token_urlsafe(32)
        uid=hashlib.sha256(key.encode()).hexdigest()
        c.execute('INSERT INTO teachers VALUES(?,?,0)',(uid,alias))
        c.execute('INSERT INTO applications VALUES(?,?)',(uid,int(now)))
        c.commit()
        requests_by_host[host]=hits+[now]
    return dict(key=key,code=uid[:8])

def admin_only(key):
    if teacher(key)!='root':raise HTTPException(403)

@app.get('/api/admin/status')
def system_status(x_key:str=Header()):
    admin_only(x_key)
    files=maintenance.archives(ROOT)
    with closing(db()) as c:
        counts=dict(c.execute('SELECT state,count(*) FROM lesson GROUP BY state'))
        pending=c.execute('SELECT count(*) FROM payments WHERE paid=0').fetchone()[0]
    return dict(counts=counts,pending=pending,free=shutil.disk_usage(ROOT).free,
                backup=int(files[0].stat().st_mtime) if files else None,backups=len(files),
                billing=billing.enabled(),busy=maintenance.lock.locked())

@app.post('/api/admin/backup')
def backup(x_key:str=Header()):
    admin_only(x_key)
    if not maintenance.lock.acquire(blocking=False):raise HTTPException(409,'Нөөцлөлт явагдаж байна.')
    try:
        return maintenance.snapshot(ROOT)
    except (OSError,sqlite3.Error,ValueError) as err:
        raise HTTPException(503,'Нөөцлөлт амжилтгүй. Дискний зай болон файлуудыг шалгана уу.') from err
    finally:
        maintenance.lock.release()

@app.get('/api')
def index(x_key:str=Header()):
    with closing(db()) as c:
        if c.execute('SELECT 1 FROM applications WHERE id=? AND created>=?',(hashlib.sha256(x_key.encode()).hexdigest(),int(time.time())-7*86400)).fetchone():
            raise HTTPException(403,'Бүртгэлийн хүсэлт админы зөвшөөрлийг хүлээж байна.')
        role,p=access(c,x_key)
        owner=identity(c,x_key)
        if p:
            lessons=[]
            for item in c.execute("""SELECT l.id,l.title,l.state,l.mode,l.cards,p.answers,p.alias,
                 w.token IS NOT NULL AS done,w.feedback IS NOT NULL AS reviewed
                 FROM pupil p JOIN lesson l ON l.id=p.lid LEFT JOIN work w ON p.token=w.token
                 WHERE p.student_key=?1 OR p.parent_key=?1 ORDER BY l.rowid DESC""",(x_key,)):
                record=dict(item)
                cards=json.loads(record.pop('cards'))
                record.update(total=len(cards),marks=score(record,cards))
                record.pop('answers')
                lessons.append(record)
            return dict(role=role,lessons=lessons,modes=MODES)
        rows=c.execute('SELECT id,title,state,mode FROM lesson WHERE owner=? ORDER BY rowid DESC',(owner,))
        return dict(role=role,admin=owner=='root',billing=billing.enabled() and role=='teacher' and owner!='root',
                    expires=billing.expiry(c,owner),staff=[dict(r) for r in c.execute('SELECT t.*,a.created AS pending FROM teachers t LEFT JOIN applications a ON t.id=a.id ORDER BY a.created DESC')] if owner=='root' else [],lessons=[dict(r) for r in rows],modes=MODES,ai=bool(os.getenv('OLLAMA_MODEL')),voice=bool(os.getenv('BORODUB_WORKER') or os.getenv('ESPEAK_BIN')))

def film(lid,title,cards):
    state='failed'
    try:
        with closing(db()) as c:
            options=one(c,'SELECT speaker,speed FROM lesson WHERE id=?',lid)
        render(ROOT/lid,title,[a['line'] for a in cards],**options)
        state='ready'
    except Exception as exc:
        logging.error('Export %s failed (%s)',lid,type(exc).__name__)
    finally:
        with closing(db()) as c: c.execute('UPDATE lesson SET state=? WHERE id=?',(state,lid))

def voice_options(speaker,speed):
    if speed not in (90,95,100,105,110):
        raise HTTPException(422,'Унших хурд буруу.')
    if speaker and speaker not in voices():
        raise HTTPException(422,'Сонгосон хоолой олдсонгүй.')

@app.get('/api/voices')
def available_voices(x_key:str=Header()):
    teacher(x_key)
    return dict(names=voices(),neural=bool(os.getenv('BORODUB_WORKER')))

class SceneOptions(BaseModel):
    speech:str=Field(default='',max_length=240)
    style:Literal['auto','focus','solar','cube','map','plant']='auto'

class Studio(BaseModel):
    scenes:list[SceneOptions]=Field(min_length=1,max_length=10)

@app.get('/api/{lid}/frame/{idx}')
def frame(lid:str,idx:int,style:Literal['auto','focus','solar','cube','map','plant']='auto',x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        item=one(c,'SELECT title,cards FROM lesson WHERE id=?',lid)
    cards=json.loads(item['cards'])
    if not 0<=idx<len(cards):raise HTTPException(404)
    image=main_scene(item['title'],cards[idx]['line'],idx,len(cards),style)(.7,1)
    buf=io.BytesIO()
    image.thumbnail((960,540))
    image.save(buf,'JPEG',quality=90)
    return Response(buf.getvalue(),media_type='image/jpeg')

@app.post('/api/preview')
def preview(body:SceneOptions|None=None,speed:int=100,speaker:str='',x_key:str=Header()):
    teacher(x_key)
    voice_options(speaker,speed)
    with tempfile.TemporaryDirectory() as temp:
        text=body.speech.strip() if body else ''
        files=synthesize(Path(temp),[text or 'Сайн байна уу? Өнөөдөр бид усны эргэлтийн тухай хамтдаа судалъя.'],speaker,speed)
        if not files:raise HTTPException(409,'Хоолой тохируулаагүй байна.')
        return Response(files[0].read_bytes(),media_type='audio/wav')

@app.post('/api/draft')
def draft(title:str,mode:int,x_key:str=Header()):
    owner=teacher(x_key)
    if billing.enabled() and owner!='root':
        with closing(db()) as c:
            if billing.expiry(c,owner)<=time.time():raise HTTPException(402,'Багшийн эрх сунгана уу.')
    if mode==-1:mode=detect_mode(title,'')
    if not title.strip() or len(title)>70 or not 0<=mode<len(MODES):raise HTTPException(422)
    if title.strip().casefold()=='үрийн соёололт':
        from demo import SEEDS
        return dict(lines=[c['line'] for c in SEEDS],source='library',warning=False)
    if title.strip().casefold()=='усны эргэлт':
        from demo import WATER
        return dict(lines=WATER,source='library',warning=False)
    cards=generate(title,mode,topic=True)
    lines=[c['line'] for c in cards]
    sets=[set(s.lower().split()) for s in lines]
    repeated=any(len(a&b)/max(1,len(a|b))>.45 for i,a in enumerate(sets) for b in sets[i+1:])
    return dict(lines=lines,source='model',warning=repeated or any('...' in s for s in lines))

async def read_material(request):
    raw=bytearray()
    async for part in request.stream():
        if len(raw)+len(part)>10_000_000: raise HTTPException(413,'10 МБ хүртэл файл сонгоно уу.')
        raw.extend(part)
    text=await run_in_threadpool(extract,bytes(raw)) if request.headers.get('content-type')=='application/pdf' else raw.decode(errors='replace')[:24000]
    return text

@app.post('/api/extract')
async def review_pdf(request:Request,x_key:str=Header()):
    teacher(x_key)
    if request.headers.get('content-type')!='application/pdf':raise HTTPException(415)
    return dict(text=await read_material(request))

@app.post('/api')
async def create(request:Request,title:str,mode:int,x_key:str=Header(),topic:bool=False,speaker:str='',speed:int=100):
    owner=teacher(x_key)
    await run_in_threadpool(voice_options,speaker,speed)
    if billing.enabled() and owner!='root':
        with closing(db()) as c:
            if billing.expiry(c,owner)<=time.time():raise HTTPException(402,'Багшийн эрх сунгана уу.')
    if not -1<=mode<len(MODES) or not 1<=len(title.strip())<=70: raise HTTPException(422,'Гарчиг эсвэл төрөл буруу.')
    if topic:raise HTTPException(422,'Нооргоо эхлээд шалгаж батална уу.')
    text=await read_material(request)
    if mode==-1:mode=detect_mode(title,text)
    cards=await run_in_threadpool(generate,title if topic else text,mode,topic)
    lid=secrets.token_hex(10)
    with closing(db()) as c:
        c.execute('INSERT INTO lesson(id,title,mode,cards,state,owner,speaker,speed) VALUES(?,?,?,?,?,?,?,?)',(lid,title.strip(),mode,json.dumps(cards),'rendering',owner,speaker or None,speed))
    worker.submit(film,lid,title,cards)
    return lid

class Name(BaseModel):
    alias:str=Field(min_length=1,max_length=25)

@app.post('/api/{lid}/invite')
def invite(lid:str,name:Name,x_key:str=Header()):
    teacher(x_key,lid)
    if not name.alias.strip():raise HTTPException(422)
    with closing(db()) as c:
        one(c,'SELECT id FROM lesson WHERE id=?',lid)
        try:
            c.execute('INSERT INTO pupil VALUES(?,?,?,?,?,?,?)',(secrets.token_urlsafe(24),secrets.token_urlsafe(24),lid,name.alias.strip(),'{}',secrets.token_urlsafe(24),secrets.token_urlsafe(24)))
        except sqlite3.IntegrityError: raise HTTPException(409,'Нэр давхардлаа.')

class Roster(BaseModel):
    source:str=Field(min_length=20,max_length=20)

@app.post('/api/{lid}/enroll')
def enroll(lid:str,body:Roster,x_key:str=Header()):
    teacher(x_key,lid)
    teacher(x_key,body.source)
    if body.source==lid:raise HTTPException(422)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        one(c,'SELECT id FROM lesson WHERE id=?',lid)
        added=0
        for row in c.execute('SELECT * FROM pupil WHERE lid=?',(body.source,)).fetchall():
            if c.execute('SELECT 1 FROM pupil WHERE lid=? AND student_key=?',(lid,row['student_key'])).fetchone():
                continue
            try:
                c.execute('INSERT INTO pupil VALUES(?,?,?,?,?,?,?)',(secrets.token_urlsafe(24),secrets.token_urlsafe(24),
                    lid,row['alias'],'{}',row['student_key'],row['parent_key']))
                added+=1
            except sqlite3.IntegrityError:
                raise HTTPException(409,'Ижил хочтой өөр сурагч байна. Ангийг хуулсангүй.')
        c.commit()
        return added

def score(p,cards):
    answers=json.loads(p['answers'])
    return {k:sum(v==a[k][1] for a,v in zip(cards,values)) for k,values in answers.items()}

@app.get('/api/{lid}')
def lesson(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key,lid)
        if p and p['lid']!=lid: raise HTTPException(403)
        d=one(c,'SELECT * FROM lesson WHERE id=?',lid)
        if not p:teacher(x_key,lid)
        d.pop('owner')
        studio=d.pop('studio')
        if not p:d['studio']=json.loads(studio) if studio else []
        if p:d.pop('speaker')
        raw=d.pop('cards')
        if not p:d['revision']=hashlib.sha256(raw.encode()).hexdigest()
        cards=json.loads(raw)
        folder=ROOT/lid/d.pop('media')
        cue=folder/'cues.json'
        if d['state']=='ready' and cue.exists():
            d['cues']=json.loads(cue.read_text())
            d['subtitles']=(folder/'lesson.srt').exists()
        d['people']=[]
        for row in c.execute('SELECT * FROM pupil WHERE lid=?',(lid,)):
            if role=='parent' and row['parent_key']!=x_key: continue
            work=None
            if role!='student' or p['token']==row['token']:
                data=c.execute('SELECT * FROM work WHERE token=?',(row['token'],)).fetchone()
                if data:work=dict(body=json.loads(data['body']),feedback=data['feedback'])
                if p:d['work']=work
            marks=score(row,cards)
            d['people'].append(dict(alias=row['alias'],marks=marks if role!='student' else {k:v for k,v in marks.items() if k=='game'},
                                   **(dict(token=row['student_key'],parent=row['parent_key'],work=work) if not p else {})))
        d['cards']=cards if not p else []
        if p:
            d['alias']=p['alias']
            d['marks']=score(p,cards)
            if role=='student' and 'game' not in d['marks']:
                d['checkpoint']=saved_moves(c,lid,'solo',p['token'])
            answers=json.loads(p['answers'])
            for i,a in enumerate(cards):
                item=dict(task=a['task'],example=a['example']) if role=='student' else {}
                for k in ('game','test'):
                    q,correct,*others=a[k]
                    if k in answers:
                        item[k]=[q,answers[k][i],correct]
                        if role=='student' and k=='game':
                            item['practice']=[q,*random.sample(a[k][1:],len(a[k])-1)]
                    elif role=='student':
                        choices=[correct,*others]
                        random.shuffle(choices)
                        item[k]=[q,*choices]
                d['cards'].append(item)
        return d

class Exercise(BaseModel):
    game:list[str]=Field(min_length=3,max_length=12)
    test:list[str]=Field(min_length=3,max_length=12)
    task:str
    example:str

class Assessment(BaseModel):
    revision:str
    cards:list[Exercise]=Field(min_length=1,max_length=10)

@app.post('/api/{lid}/assessment')
def edit_assessment(lid:str,body:Assessment,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        raw=one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards']
        if c.execute('SELECT 1 FROM pupil WHERE lid=?',(lid,)).fetchone():
            raise HTTPException(409,'Сурагчтай хичээлийн даалгаврыг засах боломжгүй.')
        if hashlib.sha256(raw.encode()).hexdigest()!=body.revision:
            raise HTTPException(409,'Өөр цонхонд өөрчилсөн байна. Хичээлээ дахин нээнэ үү.')
        cards=json.loads(raw)
        if len(cards)!=len(body.cards):raise HTTPException(422)
        for i,(card,edit) in enumerate(zip(cards,body.cards),1):
            for kind in ('game','test'):
                values=[v.strip() for v in getattr(edit,kind)]
                if len(values)!=len(card[kind]) or any(not v or len(v)>1200 for v in values):
                    raise HTTPException(422,f'{i}-р хэсгийн асуулт, сонголтоо шалгана уу.')
                if len(set(values[1:]))!=len(values)-1:
                    raise HTTPException(422,f'{i}-р хэсэгт хариулт давхардсан байна.')
                card[kind]=values
            for field in ('task','example'):
                value=getattr(edit,field).strip()
                if not 1<=len(value)<=1200:raise HTTPException(422,f'{i}-р дасгалаа шалгана уу.')
                card[field]=value
        c.execute('UPDATE lesson SET cards=? WHERE id=?',(json.dumps(cards),lid))
        c.commit()

class Attempt(BaseModel):
    answers:list[str]=Field(max_length=10)

@app.post('/api/{lid}/submit/{kind}')
def submit(lid:str,kind:str,body:Attempt,x_key:str=Header()):
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        role,p=access(c,x_key,lid)
        if role!='student' or p['lid']!=lid or kind not in ('game','test'): raise HTTPException(403)
        cards=json.loads(one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards'])
        a=json.loads(p['answers'])
        if kind in a: raise HTTPException(409,'Өмнө нь илгээсэн байна.')
        if len(cards)!=len(body.answers) or any(v not in card[kind][1:] for v,card in zip(body.answers,cards)): raise HTTPException(422)
        if kind=='game':
            moves=saved_moves(c,lid,'solo',p['token'])
            if any(body.answers[m['idx']]!=m['answer'] for m in moves):
                raise HTTPException(409,'Хадгалсан хариулт өөр байна. Хичээлээ дахин нээнэ үү.')
            c.execute("DELETE FROM moves WHERE token=? AND round_id='solo'",(p['token'],))
        a[kind]=body.answers
        c.execute('UPDATE pupil SET answers=? WHERE token=?',(json.dumps(a),p['token']))
        c.commit()

def saved_moves(c,lid,rid,token):
    return [dict(r) for r in c.execute(
        'SELECT idx,answer FROM moves WHERE lid=? AND round_id=? AND token=? ORDER BY at,rowid',
        (lid,rid,token))]

class Move(BaseModel):
    round_id:str=Field(min_length=1,max_length=32)
    idx:int=Field(ge=0,lt=10)
    answer:str=Field(min_length=1,max_length=1200)

@app.post('/api/{lid}/move')
def move(lid:str,body:Move,x_key:str=Header()):
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        role,p=access(c,x_key,lid)
        if role!='student':raise HTTPException(403)
        rid=body.round_id
        if rid=='solo':
            if 'game' in json.loads(p['answers']):raise HTTPException(409,'Дүн бүртгэгдсэн байна.')
        elif not c.execute('SELECT 1 FROM races WHERE lid=? AND round_id=? AND deadline>?',
                           (lid,rid,time.time())).fetchone():
            raise HTTPException(409,'Уралдаан дууссан байна.')
        cards=json.loads(one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards'])
        if body.idx>=len(cards) or body.answer not in cards[body.idx]['game'][1:]:
            raise HTTPException(422,'Сонголт буруу байна.')
        values=(lid,rid,p['token'],body.idx)
        prev=c.execute('SELECT answer FROM moves WHERE lid=? AND round_id=? AND token=? AND idx=?',values).fetchone()
        if prev and prev[0]!=body.answer:
            raise HTTPException(409,'Энэ асуултад хариулсан байна. Дахин нээнэ үү.')
        if not prev:
            c.execute('INSERT INTO moves VALUES(?,?,?,?,?,?)',(*values,body.answer,time.time()))
        c.commit()
        return True

class Race(BaseModel):
    seconds:Literal[60,120,300]=120

@app.post('/api/{lid}/race')
def start_race(lid:str,body:Race,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        if not c.execute('SELECT 1 FROM pupil WHERE lid=?',(lid,)).fetchone():
            raise HTTPException(409,'Эхлээд сурагч нэмнэ үү.')
        if c.execute('SELECT 1 FROM races WHERE lid=? AND deadline>?',(lid,time.time())).fetchone():
            raise HTTPException(409,'Уралдаан үргэлжилж байна.')
        rid=secrets.token_hex(10)
        c.execute("DELETE FROM moves WHERE lid=? AND round_id!='solo'",(lid,))
        c.execute('INSERT OR REPLACE INTO races VALUES(?,?,?)',(lid,rid,time.time()+body.seconds))
        c.commit()
        return rid

@app.post('/api/{lid}/race/{rid}/close')
def close_race(lid:str,rid:str,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        if not c.execute('UPDATE races SET deadline=0 WHERE lid=? AND round_id=?',(lid,rid)).rowcount:
            raise HTTPException(409)
    return True

@app.get('/api/{lid}/race')
def leaderboard(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        c.execute('BEGIN')
        role,p=access(c,x_key,lid)
        if role=='parent':raise HTTPException(403)
        if not p:teacher(x_key,lid)
        race=c.execute('SELECT * FROM races WHERE lid=?',(lid,)).fetchone()
        if not race:return None
        rid=race['round_id']
        cards=json.loads(one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards'])
        board={}
        rows=c.execute("""SELECT p.alias,m.idx,m.answer,m.at FROM moves m JOIN pupil p
          ON m.token=p.token AND m.lid=p.lid WHERE m.lid=? AND m.round_id=? ORDER BY m.at""",(lid,rid))
        for row in rows:
            entry=board.setdefault(row['alias'],dict(alias=row['alias'],points=0,count=0))
            entry['points']+=int(row['answer']==cards[row['idx']]['game'][1])
            entry['count']+=1
            entry['last']=row['at']
        ranking=sorted(board.values(),key=lambda r:(-r['points'],-r['count'],r['last']))
        for item in ranking:item.pop('last')
        return dict(id=rid,remaining=max(0,race['deadline']-time.time()),ranking=ranking,
                    moves=saved_moves(c,lid,rid,p['token']) if p else [])

@app.get('/api/{lid}/puzzle/{idx}')
def puzzle(lid:str,idx:int,x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key,lid)
        if role!='student' or 'game' not in json.loads(p['answers']):raise HTTPException(403)
        item=one(c,'SELECT title,cards,studio FROM lesson WHERE id=?',lid)
        cards=json.loads(item['cards'])
        if not 0<=idx<len(cards):raise HTTPException(404)
        studio=json.loads(item['studio']) if item['studio'] else None
        style=studio[idx]['style'] if studio else 'auto'
        img=main_scene(item['title'],cards[idx]['line'],idx,len(cards),style)(.82,1)
        out=io.BytesIO()
        img.resize((960,540)).save(out,'JPEG',quality=91)
        return Response(out.getvalue(),media_type='image/jpeg')

@app.get('/api/{lid}/movie')
def movie(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key,lid)
        if not p:teacher(x_key,lid)
        if p and (p['lid']!=lid or role=='parent'): raise HTTPException(403)
        item=one(c,'SELECT state,media FROM lesson WHERE id=?',lid)
        if item['state']!='ready': raise HTTPException(409)
    return FileResponse(ROOT/lid/item['media']/'lesson.mp4',media_type='video/mp4')

@app.get('/api/{lid}/subtitles')
def subtitles(lid:str,x_key:str=Header()):
    path=Path(movie(lid,x_key).path).with_name('lesson.srt')
    if not path.is_file():raise HTTPException(404)
    return FileResponse(path,media_type='application/x-subrip',filename='lesson.srt')

@app.post('/api/staff')
def add_teacher(name:Name,x_key:str=Header()):
    if teacher(x_key)!='root':raise HTTPException(403)
    key=secrets.token_urlsafe(32)
    with closing(db()) as c:
        c.execute('INSERT INTO teachers VALUES(?,?,1)',(hashlib.sha256(key.encode()).hexdigest(),name.alias))
    return key

@app.post('/api/staff/{tid}')
def toggle(tid:str,x_key:str=Header()):
    if teacher(x_key)!='root':raise HTTPException(403)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        app_row=c.execute('SELECT created FROM applications WHERE id=?',(tid,)).fetchone()
        if app_row and app_row[0]<time.time()-7*86400:raise HTTPException(409,'Хүсэлтийн хугацаа дууссан.')
        if not c.execute('UPDATE teachers SET active=1-active WHERE id=?',(tid,)).rowcount:raise HTTPException(404)
        c.execute('DELETE FROM applications WHERE id=?',(tid,))
        c.commit()

@app.post('/api/admin/reject/{tid}')
def reject(tid:str,x_key:str=Header()):
    admin_only(x_key)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        if not c.execute('DELETE FROM applications WHERE id=?',(tid,)).rowcount:raise HTTPException(409)
        c.execute('DELETE FROM teachers WHERE id=? AND active=0',(tid,))
        c.commit()

@app.post('/api/{lid}/work')
def homework(lid:str,body:Attempt,x_key:str=Header()):
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        role,p=access(c,x_key,lid)
        if role!='student' or p['lid']!=lid:raise HTTPException(403)
        cards=json.loads(one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards'])
        if len(body.answers)!=len(cards) or any(not a.strip() or len(a)>1200 for a in body.answers):raise HTTPException(422,'Дасгал бүрд хариулна уу.')
        if not c.execute('INSERT OR IGNORE INTO work VALUES(?,?,NULL)',(p['token'],json.dumps(body.answers))).rowcount:
            raise HTTPException(409,'Дасгалыг өмнө нь илгээсэн.')
        c.commit()

class Review(BaseModel):
    alias:str
    feedback:str=Field(min_length=1,max_length=1200)

@app.post('/api/{lid}/review')
def feedback(lid:str,body:Review,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        if not c.execute('UPDATE work SET feedback=? WHERE token IN (SELECT token FROM pupil WHERE alias=? AND lid=?)',(body.feedback,body.alias,lid)).rowcount:
            raise HTTPException(404)

@app.post('/api/{lid}/rotate')
def rotate(lid:str,name:Name,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        row=c.execute('SELECT student_key FROM pupil WHERE lid=? AND alias=?',(lid,name.alias)).fetchone()
        if not row:raise HTTPException(404)
        token=secrets.token_urlsafe(24)
        c.execute('UPDATE pupil SET student_key=?,parent_key=? WHERE student_key=?',(token,secrets.token_urlsafe(24),row[0]))
        c.commit()

def replace_voice(lid,title,lines,speaker,speed,studio=None):
    try:
        with closing(db()) as c:
            current=one(c,'SELECT media FROM lesson WHERE id=?',lid)['media']
        slot='voice-b' if current=='voice-a' else 'voice-a'
        stage=ROOT/lid/slot
        if stage.exists():shutil.rmtree(stage)
        render(stage,title,lines,speaker,speed,studio)
        if not all((stage/name).stat().st_size for name in ('lesson.mp4','lesson.srt','cues.json')):
            raise ValueError('Incomplete video')
        with closing(db()) as c:
            c.execute("UPDATE lesson SET state='ready',media=?,speaker=?,speed=?,studio=?,voice_failed=0 WHERE id=?",(slot,speaker,speed,json.dumps(studio) if studio else None,lid))
    except Exception:
        logging.exception('Voice replacement failed for %s',lid)
        with closing(db()) as c:
            c.execute("UPDATE lesson SET state='ready',voice_failed=1 WHERE id=?",(lid,))

@app.post('/api/{lid}/voice')
def revoice(lid:str,body:Studio|None=None,x_key:str=Header(),speaker:str='',speed:int=100):
    teacher(x_key,lid)
    if not (os.getenv('BORODUB_WORKER') or os.getenv('ESPEAK_BIN')) and (not body or any(s.speech.strip() for s in body.scenes)):
        raise HTTPException(409,'Хоолой тохируулаагүй байна.')
    voice_options(speaker,speed)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        item=one(c,'SELECT title,cards,studio FROM lesson WHERE id=?',lid)
        lines=[card['line'] for card in json.loads(item['cards'])]
        studio=json.loads(item['studio']) if item['studio'] else None
        if body:
            if len(body.scenes)!=len(lines):raise HTTPException(422)
            studio=[dict(style=s.style,speech=s.speech.strip()) for s in body.scenes]
        if not c.execute("UPDATE lesson SET state='revoicing' WHERE id=? AND state='ready'",(lid,)).rowcount:
            raise HTTPException(409,'Видео бэлэн болоогүй байна.')
        c.commit()
    worker.submit(replace_voice,lid,item['title'],lines,speaker or None,speed,studio)

@app.post('/api/{lid}/retry')
def retry(lid:str,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        if not c.execute("UPDATE lesson SET state='rendering' WHERE id=? AND state='failed'",(lid,)).rowcount:raise HTTPException(409)
        d=one(c,'SELECT * FROM lesson WHERE id=?',lid)
        worker.submit(film,lid,d['title'],json.loads(d['cards']))

@app.post('/api/{lid}/remove')
def remove(lid:str,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        if one(c,'SELECT state FROM lesson WHERE id=?',lid)['state'] in ('rendering','revoicing'):raise HTTPException(409,'Видео боловсруулж байна.')
        c.execute('DELETE FROM work WHERE token IN (SELECT token FROM pupil WHERE lid=?)',(lid,))
        c.execute('DELETE FROM pupil WHERE lid=?',(lid,))
        c.execute('DELETE FROM moves WHERE lid=?',(lid,))
        c.execute('DELETE FROM races WHERE lid=?',(lid,))
        c.execute("DELETE FROM creations WHERE lid=?",(lid,))
        c.execute('DELETE FROM lesson WHERE id=?',(lid,))
        c.commit()
    if (ROOT/lid).exists():shutil.rmtree(ROOT/lid)

@app.post('/api/billing/start')
def pay(x_key:str=Header()):
    owner=teacher(x_key)
    with invoice_lock,closing(db()) as c:return billing.start(c,owner)

@app.post('/api/billing/check')
def check(x_key:str=Header()):
    with closing(db()) as c:return billing.check(c,teacher(x_key))

@app.get('/payment/{reference}')
@app.post('/payment/{reference}')
def callback(reference:str):
    with closing(db()) as c:
        row=c.execute('SELECT owner FROM payments WHERE id=?',(reference,)).fetchone()
        if not row:raise HTTPException(404)
        return billing.check(c,row[0],reference)

def resume():
    with closing(db()) as c:
        c.execute("UPDATE lesson SET state='ready',voice_failed=1 WHERE state='revoicing'")
        for row in c.execute("SELECT * FROM lesson WHERE state='rendering'"):
            worker.submit(film,row['id'],row['title'],json.loads(row['cards']))
resume()

import foundry
creator=ThreadPoolExecutor(max_workers=1)
with closing(db()) as c:
    c.execute("UPDATE creations SET status='failed' WHERE status='building'")

class Idea(BaseModel):
    prompt:str=Field(default='',max_length=400)

def build_game(lid,job,brief):
    try:
        game=foundry.generate(brief)
        data=json.dumps(dict(revision=job,game=game))
        state='ready'
    except Exception as exc:
        logging.warning('Game creation failed (%s)',type(exc).__name__)
        data=None
        state='model_error' if isinstance(exc,(ValueError,foundry.httpx.HTTPError)) else 'failed'
    with closing(db()) as c:
        c.execute('UPDATE creations SET status=?,draft=COALESCE(?,draft) WHERE lid=? AND job=?',(state,data,lid,job))

def configured():
    return bool(os.getenv('OLLAMA_MODEL') and os.getenv('GA_CLI') and Path(os.environ['GA_CLI']).is_file())

@app.post('/api/{lid}/creative')
def create_game(lid:str,body:Idea,x_key:str=Header()):
    teacher(x_key,lid)
    if not configured():raise HTTPException(503,'AI горимоор серверээ асаана уу.')
    job=secrets.token_hex(12)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        lesson=one(c,'SELECT title,cards FROM lesson WHERE id=?',lid)
        if c.execute("SELECT 1 FROM creations WHERE status='building' AND lid=?",(lid,)).fetchone():
            raise HTTPException(409,'Тоглоом үүсгэж байна.')
        if c.execute("SELECT count(*) FROM creations WHERE status='building'").fetchone()[0]>=4:
            raise HTTPException(429,'Дараалал дүүрсэн байна.')
        brief=lesson['title']+' · '+body.prompt.strip()+' · '+' '.join(a['line'] for a in json.loads(lesson['cards']))[:1800]
        c.execute("""INSERT INTO creations(lid,job,status) VALUES(?,?,'building')
            ON CONFLICT(lid) DO UPDATE SET job=excluded.job,status='building'""",(lid,job))
        c.commit()
    creator.submit(build_game,lid,job,brief)
    return job

@app.get('/api/{lid}/creative')
def creative(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        role,_=access(c,x_key,lid)
        row=c.execute('SELECT * FROM creations WHERE lid=?',(lid,)).fetchone()
        live=json.loads(row['live']) if row and row['live'] else None
        if role=='student':return dict(game=live['game'] if live else None)
        teacher(x_key,lid)
        return dict(enabled=configured(),status=row['status'] if row else 'empty',
                    draft=json.loads(row['draft']) if row and row['draft'] else None,
                    published=live['revision'] if live else None)

class Publication(BaseModel):
    revision:str
    visible:bool

@app.post('/api/{lid}/creative/publish')
def publish(lid:str,body:Publication,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        c.execute('BEGIN IMMEDIATE')
        row=one(c,'SELECT draft,live FROM creations WHERE lid=?',lid)
        selected=row['draft'] if body.visible else row['live']
        if not selected or json.loads(selected)['revision']!=body.revision:
            raise HTTPException(409,'Хувилбар өөрчлөгдсөн тул дахин нээнэ үү.')
        c.execute('UPDATE creations SET live=? WHERE lid=?',(selected if body.visible else None,lid))
        c.commit()
    return True

@app.get('/api/{lid}/creative/html')
def download_game(lid:str,revision:str,x_key:str=Header()):
    teacher(x_key,lid)
    with closing(db()) as c:
        item=json.loads(one(c,'SELECT draft FROM creations WHERE lid=?',lid)['draft'] or '{}')
        if item.get('revision')!=revision:raise HTTPException(409)
        return foundry.standalone(item['game'])
