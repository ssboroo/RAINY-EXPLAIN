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

def access(c,key):
    if identity(c,key): return 'teacher',None
    p=one(c,'SELECT * FROM pupil WHERE token=?1 OR parent=?1',key)
    return ('parent' if key==p['parent'] else 'student'),p

@app.middleware('http')
async def headers(request,call_next):
    r=await call_next(request)
    r.headers.update({'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
        'Content-Security-Policy':"default-src 'self'; img-src 'self' data:; media-src blob: 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        'X-Content-Type-Options':'nosniff'})
    return r

@app.get('/')
def home(): return FileResponse('static/index.html')

@app.get('/api')
def index(x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key)
        owner=identity(c,x_key)
        rows=c.execute('SELECT id,title,state FROM lesson WHERE owner=? ORDER BY rowid DESC',(owner,)) if not p else c.execute('SELECT id,title,state FROM lesson WHERE id=?',(p['lid'],))
        return dict(role=role,admin=owner=='root',billing=billing.enabled() and role=='teacher' and owner!='root',
                    expires=billing.expiry(c,owner),staff=[dict(r) for r in c.execute('SELECT * FROM teachers')] if owner=='root' else [],lessons=[dict(r) for r in rows],modes=MODES,ai=bool(os.getenv('OLLAMA_MODEL')),voice=bool(os.getenv('BORODUB_WORKER') or os.getenv('ESPEAK_BIN')))

def film(lid,title,cards):
    state='failed'
    try:
        render(ROOT/lid,title,[a['line'] for a in cards])
        state='ready'
    except Exception as exc:
        logging.error('Export %s failed (%s)',lid,type(exc).__name__)
    finally:
        with closing(db()) as c: c.execute('UPDATE lesson SET state=? WHERE id=?',(state,lid))

@app.post('/api')
async def create(request:Request,title:str,mode:int,x_key:str=Header(),topic:bool=False):
    owner=teacher(x_key)
    if billing.enabled() and owner!='root':
        with closing(db()) as c:
            if billing.expiry(c,owner)<=time.time():raise HTTPException(402,'Багшийн эрх сунгана уу.')
    if not 0<=mode<len(MODES) or not 1<=len(title.strip())<=70: raise HTTPException(422,'Гарчиг эсвэл төрөл буруу.')
    raw=bytearray()
    async for part in request.stream():
        if len(raw)+len(part)>10_000_000: raise HTTPException(413,'10 МБ хүртэл файл сонгоно уу.')
        raw.extend(part)
    text=await run_in_threadpool(extract,bytes(raw)) if request.headers.get('content-type')=='application/pdf' else raw.decode(errors='replace')[:24000]
    cards=await run_in_threadpool(generate,title if topic else text,mode,topic)
    lid=secrets.token_hex(10)
    with closing(db()) as c:
        c.execute('INSERT INTO lesson(id,title,mode,cards,state,owner) VALUES(?,?,?,?,?,?)',(lid,title.strip(),mode,json.dumps(cards),'rendering',owner))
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
            c.execute('INSERT INTO pupil VALUES(?,?,?,?,?)',(secrets.token_urlsafe(24),secrets.token_urlsafe(24),lid,name.alias.strip(),'{}'))
        except sqlite3.IntegrityError: raise HTTPException(409,'Нэр давхардлаа.')

def score(p,cards):
    answers=json.loads(p['answers'])
    return {k:sum(v==a[k][1] for a,v in zip(cards,values)) for k,values in answers.items()}

@app.get('/api/{lid}')
def lesson(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key)
        if p and p['lid']!=lid: raise HTTPException(403)
        d=one(c,'SELECT * FROM lesson WHERE id=?',lid)
        if not p:teacher(x_key,lid)
        d.pop('owner')
        cards=json.loads(d.pop('cards'))
        cue=ROOT/lid/'cues.json'
        if d['state']=='ready' and cue.exists():d['cues']=json.loads(cue.read_text())
        d['people']=[]
        for row in c.execute('SELECT * FROM pupil WHERE lid=?',(lid,)):
            if role=='parent' and row['token']!=x_key and row['parent']!=x_key: continue
            work=None
            if role!='student' or p['token']==row['token']:
                data=c.execute('SELECT * FROM work WHERE token=?',(row['token'],)).fetchone()
                if data:work=dict(body=json.loads(data['body']),feedback=data['feedback'])
                if p:d['work']=work
            marks=score(row,cards)
            d['people'].append(dict(alias=row['alias'],marks=marks if role!='student' else {k:v for k,v in marks.items() if k=='game'},
                                   **(dict(token=row['token'],parent=row['parent'],work=work) if not p else {})))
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
        role,p=access(c,x_key)
        if role!='student' or p['lid']!=lid or kind not in ('game','test'): raise HTTPException(403)
        cards=json.loads(one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards'])
        a=json.loads(p['answers'])
        if kind in a: raise HTTPException(409,'Өмнө нь илгээсэн байна.')
        if len(cards)!=len(body.answers) or any(v not in card[kind][1:] for v,card in zip(body.answers,cards)): raise HTTPException(422)
        a[kind]=body.answers
        c.execute('UPDATE pupil SET answers=? WHERE token=?',(json.dumps(a),x_key))
        c.commit()

@app.get('/api/{lid}/movie')
def movie(lid:str,x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key)
        if not p:teacher(x_key,lid)
        if p and (p['lid']!=lid or role=='parent'): raise HTTPException(403)
        if one(c,'SELECT state FROM lesson WHERE id=?',lid)['state']!='ready': raise HTTPException(409)
    return FileResponse(ROOT/lid/'lesson.mp4',media_type='video/mp4')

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
        role,p=access(c,x_key)
        if role!='student' or p['lid']!=lid:raise HTTPException(403)
        cards=json.loads(one(c,'SELECT cards FROM lesson WHERE id=?',lid)['cards'])
        if len(body.answers)!=len(cards) or any(not a.strip() or len(a)>1200 for a in body.answers):raise HTTPException(422,'Дасгал бүрд хариулна уу.')
        if not c.execute('INSERT OR IGNORE INTO work VALUES(?,?,NULL)',(x_key,json.dumps(body.answers))).rowcount:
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
        row=c.execute('SELECT token FROM pupil WHERE lid=? AND alias=?',(lid,name.alias)).fetchone()
        if not row:raise HTTPException(404)
        token=secrets.token_urlsafe(24)
        c.execute('UPDATE pupil SET token=?,parent=? WHERE token=?',(token,secrets.token_urlsafe(24),row[0]))
        c.execute('UPDATE work SET token=? WHERE token=?',(token,row[0]))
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
