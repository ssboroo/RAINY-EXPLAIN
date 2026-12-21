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
    UPDATE lesson SET state='failed' WHERE state='rendering';
    """)

def teacher(key):
    if not key.isascii() or not secrets.compare_digest(key,KEY): raise HTTPException(403,'Багшийн түлхүүр буруу.')

def one(c,sql,arg):
    row=c.execute(sql,(arg,)).fetchone()
    if not row: raise HTTPException(404,'Олдсонгүй.')
    return dict(row)

def access(c,key):
    if key==KEY: return 'teacher',None
    p=one(c,'SELECT * FROM pupil WHERE token=?1 OR parent=?1',key)
    return ('parent' if key==p['parent'] else 'student'),p

@app.middleware('http')
async def headers(request,call_next):
    r=await call_next(request)
    r.headers.update({'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
        'Content-Security-Policy':"default-src 'self'; media-src blob: 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        'X-Content-Type-Options':'nosniff'})
    return r

@app.get('/')
def home(): return FileResponse('static/index.html')

@app.get('/api')
def index(x_key:str=Header()):
    with closing(db()) as c:
        role,p=access(c,x_key)
        rows=c.execute('SELECT id,title,state FROM lesson ORDER BY rowid DESC') if not p else c.execute('SELECT id,title,state FROM lesson WHERE id=?',(p['lid'],))
        return dict(role=role,lessons=[dict(r) for r in rows],modes=MODES,ai=bool(os.getenv('OLLAMA_MODEL')),voice=bool(os.getenv('BORODUB_WORKER')))

def film(lid,title,cards):
    state='failed'
    try:
        render(ROOT/lid,title,[a['line'] for a in cards])
        state='ready'
    finally:
        with closing(db()) as c: c.execute('UPDATE lesson SET state=? WHERE id=?',(state,lid))

@app.post('/api')
async def create(request:Request,title:str,mode:int,x_key:str=Header()):
    teacher(x_key)
    if not 0<=mode<len(MODES) or not 1<=len(title.strip())<=70: raise HTTPException(422,'Гарчиг эсвэл төрөл буруу.')
    raw=bytearray()
    async for part in request.stream():
        if len(raw)+len(part)>10_000_000: raise HTTPException(413,'10 МБ хүртэл файл сонгоно уу.')
        raw.extend(part)
    text=await run_in_threadpool(extract,bytes(raw)) if request.headers.get('content-type')=='application/pdf' else raw.decode(errors='replace')[:24000]
    cards=await run_in_threadpool(generate,text,mode)
    lid=secrets.token_hex(10)
    with closing(db()) as c:
        c.execute('INSERT INTO lesson VALUES(?,?,?,?,?)',(lid,title,mode,json.dumps(cards),'rendering'))
    worker.submit(film,lid,title,cards)
    return lid

class Name(BaseModel):
    alias:str=Field(min_length=1,max_length=25)

@app.post('/api/{lid}/invite')
def invite(lid:str,name:Name,x_key:str=Header()):
    teacher(x_key)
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
        cards=json.loads(d.pop('cards'))
        d['people']=[]
        for row in c.execute('SELECT * FROM pupil WHERE lid=?',(lid,)):
            if role=='parent' and row['token']!=x_key and row['parent']!=x_key: continue
            marks=score(row,cards)
            d['people'].append(dict(alias=row['alias'],marks=marks if role!='student' else {k:v for k,v in marks.items() if k=='game'},
                                   **(dict(token=row['token'],parent=row['parent']) if not p else {})))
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
        if p and (p['lid']!=lid or role=='parent'): raise HTTPException(403)
        if one(c,'SELECT state FROM lesson WHERE id=?',lid)['state']!='ready': raise HTTPException(409)
    return FileResponse(ROOT/lid/'lesson.mp4',media_type='video/mp4')
