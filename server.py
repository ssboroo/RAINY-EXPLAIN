import hashlib, logging, time, shutil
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
from movie import render
from narration import STYLES,PRESETS,neural,synthesize
import tempfile,threading
import billing

ROOT=Path(os.getenv('DATA_DIR','data')).resolve()
ROOT.mkdir(exist_ok=True)
KEY=os.environ['TEACHER_KEY']
if len(KEY)<24 or not KEY.isascii(): raise RuntimeError("Set a long ASCII TEACHER_KEY")
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
app.mount('/static',StaticFiles(directory='static'))
worker=ThreadPoolExecutor(max_workers=1)

def db():
    con=sqlite3.connect(ROOT/'lessons.db',timeout=10,isolation_level=None)
    con.row_factory=sqlite3.Row
    return con

with closing(db()) as c:
    c.executescript("""
    CREATE TABLE IF NOT EXISTS lesson(id TEXT PRIMARY KEY,title TEXT,mode INTEGER,cards TEXT,state TEXT);
    CREATE TABLE IF NOT EXISTS pupil(token TEXT PRIMARY KEY,parent TEXT UNIQUE,lid TEXT,alias TEXT,answers TEXT,UNIQUE(lid,alias));
    CREATE TABLE IF NOT EXISTS teachers(id TEXT PRIMARY KEY,label TEXT,active INTEGER);
    CREATE TABLE IF NOT EXISTS work(token TEXT PRIMARY KEY,body TEXT,feedback TEXT);
    CREATE TABLE IF NOT EXISTS payments(id TEXT PRIMARY KEY,owner TEXT,amount INTEGER,paid INTEGER,qr TEXT,invoice TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS plans(owner TEXT PRIMARY KEY,expires INTEGER);

    """)

    if 'owner' not in [r[1] for r in c.execute('PRAGMA table_info(lesson)')]:
        c.execute("ALTER TABLE lesson ADD COLUMN owner TEXT DEFAULT 'root'")

    c.execute('BEGIN IMMEDIATE')
    for col,default in [('style','lesson'),('preset','auto')]:
        if col not in [r[1] for r in c.execute('PRAGMA table_info(lesson)')]:
            c.execute(f"ALTER TABLE lesson ADD COLUMN {col} TEXT NOT NULL DEFAULT '{default}'")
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
        'Content-Security-Policy':"default-src 'self'; connect-src 'self' blob:; img-src 'self' data:; media-src blob: 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        'X-Content-Type-Options':'nosniff'})
    return r

@app.get('/')
def home(): return FileResponse('static/index.html')

@app.get('/api')
def index(x_key:str=Header()):
    with closing(db()) as c:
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
        return dict(role=role,styles={k:v[0] for k,v in STYLES.items()},
                    presets={k:v[0] for k,v in PRESETS.items()} if neural() else {},admin=owner=='root',billing=billing.enabled() and role=='teacher' and owner!='root',
                    expires=billing.expiry(c,owner),staff=[dict(r) for r in c.execute('SELECT * FROM teachers')] if owner=='root' else [],lessons=[dict(r) for r in rows],modes=MODES,ai=bool(os.getenv('OLLAMA_MODEL')),voice=bool(os.getenv('BORODUB_WORKER') or os.getenv('ESPEAK_BIN')))

def film(lid,title,cards):
    state='failed'
    try:
        with closing(db()) as c:
            prefs=one(c,'SELECT style,preset FROM lesson WHERE id=?',lid)
        render(ROOT/lid,title,[a['line'] for a in cards],**prefs)
        state='ready'
    except Exception as exc:
        logging.error('Export %s failed (%s)',lid,type(exc).__name__)
    finally:
        with closing(db()) as c: c.execute('UPDATE lesson SET state=? WHERE id=?',(state,lid))

@app.post('/api/draft')
def draft(title:str,mode:int,x_key:str=Header()):
    owner=teacher(x_key)
    if billing.enabled() and owner!='root':
        with closing(db()) as c:
            if billing.expiry(c,owner)<=time.time():raise HTTPException(402,'Багшийн эрх сунгана уу.')
    if not title.strip() or len(title)>70 or not 0<=mode<len(MODES):raise HTTPException(422)
    if title.strip().casefold()=='усны эргэлт':
        from demo import WATER
        return dict(lines=WATER,source='library',warning=False)
    cards=generate(title,mode,topic=True)
    lines=[c['line'] for c in cards]
    sets=[set(s.lower().split()) for s in lines]
    repeated=any(len(a&b)/max(1,len(a|b))>.45 for i,a in enumerate(sets) for b in sets[i+1:])
    return dict(lines=lines,source='model',warning=repeated or any('...' in s for s in lines))

@app.post('/api')
async def create(request:Request,title:str,mode:int,x_key:str=Header(),topic:bool=False,style:str="lesson",preset:str="auto"):
    validate_voice(style,preset)
    owner=teacher(x_key)
    if billing.enabled() and owner!='root':
        with closing(db()) as c:
            if billing.expiry(c,owner)<=time.time():raise HTTPException(402,'Багшийн эрх сунгана уу.')
    if not 0<=mode<len(MODES) or not 1<=len(title.strip())<=70: raise HTTPException(422,'Гарчиг эсвэл төрөл буруу.')
    if topic:raise HTTPException(422,'Нооргоо эхлээд шалгаж батална уу.')
    raw=bytearray()
    async for part in request.stream():
        if len(raw)+len(part)>10_000_000: raise HTTPException(413,'10 МБ хүртэл файл сонгоно уу.')
        raw.extend(part)
    text=await run_in_threadpool(extract,bytes(raw)) if request.headers.get('content-type')=='application/pdf' else raw.decode(errors='replace')[:24000]
    cards=await run_in_threadpool(generate,title if topic else text,mode,topic)
    lid=secrets.token_hex(10)
    with closing(db()) as c:
        c.execute('INSERT INTO lesson(id,title,mode,cards,state,owner,style,preset) VALUES(?,?,?,?,?,?,?,?)',(lid,title.strip(),mode,json.dumps(cards),'rendering',owner,style,preset))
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
        cards=json.loads(d.pop('cards'))
        cue=ROOT/lid/'cues.json'
        if d['state']=='ready' and cue.exists():
            d['cues']=json.loads(cue.read_text())
            d['audio']=(ROOT/lid/'lesson.m4a').is_file()
            d['subtitles']=(ROOT/lid/'lesson.srt').exists()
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
            answers=json.loads(p['answers'])
            for i,a in enumerate(cards):
                item=dict(task=a['task'],example=a['example']) if role=='student' else {}
                for k in ('game','test'):
                    q,correct,*others=a[k]
                    if k in answers:
                        item[k]=[q,answers[k][i],correct]
                    elif role=='student':
                        choices=[correct,*others]
                        random.shuffle(choices)
                        item[k]=[q,*choices]
                d['cards'].append(item)
        return d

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
        a[kind]=body.answers
        c.execute('UPDATE pupil SET answers=? WHERE token=?',(json.dumps(a),p['token']))
        c.commit()

@app.get('/api/{lid}/movie')
def movie(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key,lid)
        if not p:teacher(x_key,lid)
        if p and (p['lid']!=lid or role=='parent'): raise HTTPException(403)
        if one(c,'SELECT state FROM lesson WHERE id=?',lid)['state']!='ready': raise HTTPException(409)
    return FileResponse(ROOT/lid/'lesson.mp4',media_type='video/mp4')

@app.get('/api/{lid}/subtitles')
def subtitles(lid:str,x_key:str=Header()):
    movie(lid,x_key)
    path=ROOT/lid/'lesson.srt'
    if not path.is_file():raise HTTPException(404)
    return FileResponse(path,media_type='application/x-subrip',filename='lesson.srt')

@app.get('/api/{lid}/audio')
def audio(lid:str,x_key:str=Header()):
    movie(lid,x_key)
    path=ROOT/lid/'lesson.m4a'
    if not path.is_file():raise HTTPException(404)
    return FileResponse(path,media_type='audio/mp4',filename='lesson.m4a')

sample_lock=threading.Lock()

def validate_voice(style,preset):
    if style not in STYLES or preset not in PRESETS or (preset!='auto' and not neural()):
        raise HTTPException(422,'Дууны тохиргоог шалгана уу.')

@app.get('/api/voice/sample/wav')
def sample(style:str='lesson',preset:str='auto',x_key:str=Header()):
    teacher(x_key)
    validate_voice(style,preset)
    name=f"sample-v3-{style}-{preset}-{'vits' if neural() else 'base'}.wav"
    out=ROOT/name
    if not out.is_file():
        if not sample_lock.acquire(blocking=False):raise HTTPException(429,'Өөр жишээ бэлтгэж байна. Түр хүлээнэ үү.')
        try:
            with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                paths=synthesize(Path(tmp),['Сайн байна уу? Өнөөдөр бид усны эргэлтийн тухай хичээл үзнэ.'],style,preset)
                if not paths:raise HTTPException(503,'Дууны хөдөлгүүр тохируулаагүй байна.')
                paths[0].replace(out)
        finally:sample_lock.release()
    return FileResponse(out,media_type='audio/wav')

@app.post('/api/{lid}/narrate')
def narrate(lid:str,style:str,preset:str,x_key:str=Header()):
    owner=teacher(x_key,lid)
    validate_voice(style,preset)
    with closing(db()) as c:
        if billing.enabled() and owner!='root' and billing.expiry(c,owner)<=time.time():raise HTTPException(402)
        row=c.execute("UPDATE lesson SET state='rendering',style=?,preset=? WHERE id=? AND state!='rendering' RETURNING title,cards",
                      (style,preset,lid)).fetchone()
        if not row:raise HTTPException(409,'Видео боловсруулж байна.')
        worker.submit(film,lid,row['title'],json.loads(row['cards']))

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
        c.execute('UPDATE teachers SET active=1-active WHERE id=?',(tid,))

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
        if one(c,'SELECT state FROM lesson WHERE id=?',lid)['state']=='rendering':raise HTTPException(409,'Видео боловсруулж байна.')
        c.execute('DELETE FROM work WHERE token IN (SELECT token FROM pupil WHERE lid=?)',(lid,))
        c.execute('DELETE FROM pupil WHERE lid=?',(lid,))
        c.execute('DELETE FROM lesson WHERE id=?',(lid,))
        c.commit()
    if (ROOT/lid).exists():shutil.rmtree(ROOT/lid)

@app.post('/api/billing/start')
def pay(x_key:str=Header()):
    with closing(db()) as c:return billing.start(c,teacher(x_key))

@app.post('/api/billing/check')
def check(x_key:str=Header()):
    with closing(db()) as c:return billing.check(c,teacher(x_key))

@app.post('/payment/{reference}')
def callback(reference:str):
    with closing(db()) as c:
        row=c.execute('SELECT owner FROM payments WHERE id=?',(reference,)).fetchone()
        if not row:raise HTTPException(404)
        return billing.check(c,row[0],reference)

def resume():
    with closing(db()) as c:
        for row in c.execute("SELECT * FROM lesson WHERE state='rendering'"):
            worker.submit(film,row['id'],row['title'],json.loads(row['cards']))
resume()
