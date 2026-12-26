"""RAINY 6 billing. One persistent service, one worker, no buyer secrets in Telegram."""
import hashlib,hmac,json,os,re,secrets,sqlite3,sys,threading,time,logging
from contextlib import contextmanager,asynccontextmanager
from pathlib import Path
import httpx
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import HTMLResponse,RedirectResponse,JSONResponse
from pydantic import BaseModel,Field,StrictInt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'commercial'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from serial6 import parse_pc,MONTHS,PLAN_LABEL,display,save
from issuer6 import issue,unlock
from google_auth import GoogleAuth
logging.getLogger('httpx').setLevel(logging.WARNING)

def digest(value):return hashlib.sha256(value.encode()).hexdigest()
def check_url(url):
    if not isinstance(url,str) or not re.fullmatch(r'https://pay\.wire\.mn/c/[A-Za-z0-9_-]+',url):raise ValueError('checkout')
    return url

def wire_key():
    return os.environ.get('WIRE_API_KEY') or os.environ.get('WIRE_MN_API_KEY') or ''

class Provider:
    def __init__(self,key,bot):
        self.key=key
        self.bot=bot
        self.client=httpx.Client(timeout=12,follow_redirects=False,trust_env=False)
    def wire(self,path,body=None,idem=None):
        headers={'Authorization':'Bearer '+self.key}
        if idem:headers['Idempotency-Key']=idem
        r=self.client.request('GET' if body is None else 'POST','https://api.wire.mn/v1/'+path,headers=headers,json=body)
        r.raise_for_status()
        return r.json()
    def telegram(self,method,**body):
        r=self.client.post('https://api.telegram.org/bot'+self.bot+'/'+method,json=body,timeout=32)
        data=r.json()
        if not data.get('ok'):raise RuntimeError('Telegram request failed')
        return data['result']

class Store:
    def __init__(self,root,key,provider,admin,prices,origin,secret='',google=None,web=''):
        if type(admin)!=int or admin<0:raise ValueError('TELEGRAM_ADMIN_ID')
        if set(prices)!=set(MONTHS) or any(type(n)!=int or not 0<n<=10**9 for n in prices.values()):raise ValueError('prices')
        if not re.fullmatch(r'https://[a-z0-9.-]+(?::\d{1,5})?',origin):raise ValueError('PUBLIC_ORIGIN')
        if web and not re.fullmatch(r'https://[a-z0-9.-]+(?::\d{1,5})?',web):raise ValueError('PUBLIC_WEB')
        self.root,self.key,self.api,self.admin,self.prices,self.origin,self.secret=root,key,provider,admin,prices,origin,secret
        self.google,self.web=google,web.rstrip('/')
        self.lock=threading.RLock()
        self.pending=threading.Event()
        with self.db() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS billing(id TEXT PRIMARY KEY,claim TEXT UNIQUE,device TEXT,months INTEGER,amount INTEGER,created INTEGER,intent TEXT UNIQUE,url TEXT,state TEXT,serial TEXT,notified INTEGER DEFAULT 0,checked INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS progress(id INTEGER PRIMARY KEY,offset INTEGER);
            CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY,name TEXT,sub TEXT,created INTEGER,seen INTEGER);
            CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,email TEXT,created INTEGER,expires INTEGER);
            CREATE TABLE IF NOT EXISTS oauth_states(state TEXT PRIMARY KEY,created INTEGER,desktop_port INTEGER,desktop_nonce TEXT,return_to TEXT);
            CREATE TABLE IF NOT EXISTS handoffs(code TEXT PRIMARY KEY,token TEXT,nonce TEXT,expires INTEGER);
            CREATE INDEX IF NOT EXISTS current_state ON billing(state,checked);
            ''')
            try:db.execute('ALTER TABLE billing ADD COLUMN email TEXT')
            except sqlite3.OperationalError:pass
            db.execute('CREATE INDEX IF NOT EXISTS billing_email ON billing(email)')
    @contextmanager
    def db(self):
        db=sqlite3.connect(self.root/'wire.sqlite',timeout=12)
        db.row_factory=sqlite3.Row
        try:
            with db:yield db
        finally:db.close()
    def find(self,field,value):
        if field not in ('id','intent','claim'):raise ValueError()
        with self.db() as db:return db.execute('SELECT * FROM billing WHERE '+field+'=?',(value,)).fetchone()
    def create(self,pc,months,claim,email=None):
        parse_pc(pc)
        if months not in MONTHS or not re.fullmatch('[0-9a-f]{64}',claim):raise ValueError()
        if email:email=email.strip().lower()
        token=digest(claim)
        with self.lock:
            order=self.find('claim',token)
            if not order:
                with self.db() as db:
                    if db.execute('SELECT count(*) FROM billing WHERE device=? AND created>?',(pc,int(time.time())-600)).fetchone()[0]>=5:raise HTTPException(429)
                    db.execute("INSERT INTO billing(id,claim,device,months,amount,created,state,email) VALUES(?,?,?,?,?,?,'pending',?)",
                               (secrets.token_hex(16),token,pc,months,self.prices[months],int(time.time()),email))
                order=self.find('claim',token)
            if order['device']!=pc or order['months']!=months:raise HTTPException(409)
            if email and order['email'] and order['email']!=email:raise HTTPException(409)
            if email and not order['email']:
                with self.db() as db:db.execute('UPDATE billing SET email=? WHERE id=?',(email,order['id']))
                order=self.find('claim',token)
            if order['url']:return order['url']
            ref=order['id']
            pi=order['intent']
            if not pi:
                intent=self.api.wire('payment_intents',dict(amount=order['amount'],currency='MNT',description=f'RAINY EXPLAIN 6.0 / {PLAN_LABEL[months]}',metadata=dict(order_id=ref,product='rainy6')),ref+'-pi')
                pi=intent['id']
                if not re.fullmatch(r'pi_[A-Za-z0-9]+',pi) or not self.matches(order,intent):raise ValueError('Unexpected payment intent')
                with self.db() as db:db.execute('UPDATE billing SET intent=? WHERE id=?',(pi,ref))
            data=self.api.wire('checkout/sessions',dict(payment_intent=pi,success_url=self.origin+'/complete',cancel_url=self.origin+'/cancel'),ref+'-checkout')
            if data['payment_intent']!=pi:raise ValueError('checkout mismatch')
            url=check_url(data['url'])
            with self.db() as db:db.execute('UPDATE billing SET url=? WHERE id=?',(url,ref))
            self.pending.set()
            return url
    def matches(self,o,pi):
        return (pi.get('object')=='payment_intent' and (not o['intent'] or o['intent']==pi.get('id')) and pi.get('livemode') is True and
                pi.get('currency')=='MNT' and type(pi.get('amount'))==int and pi['amount']==o['amount'] and
                pi.get('metadata',{}).get('order_id')==o['id'] and pi['metadata'].get('product')=='rainy6')
    def refresh(self,ref,approve=False):
        with self.lock:
            o=self.find('id',ref)
            if not o or not o['intent'] or o['state'] in ('active','canceled'):return
            if approve and o['state'] not in ('paid','pending'):return
            with self.db() as db:db.execute('UPDATE billing SET checked=? WHERE id=?',(int(time.time()),ref))
            pi=self.api.wire('payment_intents/'+o['intent'])
            if not self.matches(o,pi):return
            if pi.get('status')=='canceled':
                with self.db() as db:db.execute("UPDATE billing SET state='canceled' WHERE id=?",(ref,))
                return
            if pi.get('status')!='succeeded':return
            sale=issue(self.root,self.key,'WIRE-'+ref,o['email'],o['device'],o['months'],True,wire=True)
            with self.db() as db:db.execute("UPDATE billing SET state='active',serial=? WHERE id=?",(sale['serial'],ref))
            if self.admin and not o['notified']:
                try:
                    text=f"✅ QPay · {o['amount']:,} ₮ төлөгдлөө\nRAINY EXPLAIN 6.0  •  {PLAN_LABEL[o['months']]}\n{o['device']}\n{o['intent']}\nЛиценз автоматаар олгогдсон"
                    self.api.telegram('sendMessage',chat_id=self.admin,text=text)
                    with self.db() as db:db.execute('UPDATE billing SET notified=1 WHERE id=?',(ref,))
                except Exception:
                    logging.warning('Telegram notice failed for %s',ref)
            return sale
    def callback(self,q):
        msg=q.get('message',{})
        if not self.admin or q.get('from',{}).get('id')!=self.admin or msg.get('chat',{}).get('id')!=self.admin or msg['chat'].get('type')!='private':return
        m=re.fullmatch(r'grant:([0-9a-f]{32})',q.get('data',''))
        if not m:return
        ref=m[1]
        try:self.api.telegram('answerCallbackQuery',callback_query_id=q['id'],text='QPay төлбөрийг дахин шалгаж байна')
        except Exception:pass
        self.refresh(ref,True)
        o=self.find('id',ref)
        if o and o['state']=='active':
            self.api.telegram('editMessageText',chat_id=self.admin,message_id=msg['message_id'],text=msg.get('text','')+'\n✓ Эрх олгосон')
        else:self.api.telegram('sendMessage',chat_id=self.admin,text='Баталгаажсангүй. QPay төлбөрийг шалгана уу.')
    def reconcile(self,stop):
        while not stop.is_set():
            self.pending.clear()
            now=int(time.time())
            with self.db() as db:
                rows=db.execute("""SELECT id FROM billing WHERE intent IS NOT NULL AND
                ((state='pending' AND created>? AND checked<?) OR (state='active' AND notified=0 AND checked<?))
                ORDER BY checked LIMIT 40""",(now-172800,now-14,now-14)).fetchall()
            for o in rows:
                if stop.is_set():return
                try:self.refresh(o['id'])
                except Exception:logging.warning('Wire reconciliation retry %s',o['id'])
            self.pending.wait(8)
    def telegram_loop(self,stop):
        with self.db() as db:row=db.execute('SELECT offset FROM progress WHERE id=1').fetchone()
        offset=row[0] if row else 0
        while not stop.is_set():
            try:
                items=self.api.telegram('getUpdates',offset=offset,timeout=18,allowed_updates=['callback_query'])
                for item in items:
                    if 'callback_query' in item:self.callback(item['callback_query'])
                    offset=item['update_id']+1
                    with self.db() as db:db.execute('INSERT OR REPLACE INTO progress VALUES(1,?)',(offset,))
            except Exception:
                logging.warning('Telegram unavailable. Retrying.')
                stop.wait(8)
    def webhook(self,body,sig):
        if not self.secret:raise HTTPException(404)
        fields=dict(p.strip().split('=',1) for p in sig.split(',') if '=' in p)
        stamp=fields.get('t','')
        if not re.fullmatch('[0-9]{10}',stamp) or abs(time.time()-int(stamp))>=300:raise HTTPException(401)
        expected=hmac.digest(self.secret.encode(),stamp.encode()+b'.'+body,'sha256').hex()
        if not hmac.compare_digest(fields.get('v1',''),expected):raise HTTPException(401)
        e=json.loads(body)
        if e.get('type')=='payment_intent.succeeded':
            o=self.find('intent',e['data']['id'])
            if o and o['state']=='pending':
                with self.db() as db:db.execute('UPDATE billing SET checked=0 WHERE id=?',(o['id'],))
                self.pending.set()
        return {'received':True}

    def remember_user(self,profile):
        now=int(time.time())
        with self.db() as db:
            db.execute('INSERT INTO users(email,name,sub,created,seen) VALUES(?,?,?,?,?) ON CONFLICT(email) DO UPDATE SET name=excluded.name,sub=excluded.sub,seen=excluded.seen',
                       (profile['email'],profile.get('name') or '',profile.get('sub') or '',now,now))

    def open_session(self,email):
        token=secrets.token_hex(32)
        now=int(time.time())
        with self.db() as db:
            db.execute('INSERT INTO sessions VALUES(?,?,?,?)',(digest(token),email,now,now+30*86400))
        return token

    def session_email(self,token):
        if not token or not re.fullmatch('[0-9a-f]{64}',token):return None
        now=int(time.time())
        with self.db() as db:
            row=db.execute('SELECT email,expires FROM sessions WHERE token=?',(digest(token),)).fetchone()
        if not row or row['expires']<now:return None
        return row['email']

    def begin_oauth(self,desktop_port=None,desktop_nonce='',return_to=''):
        if not self.google:raise HTTPException(503,'Google нэвтрэлт тохируулаагүй')
        state=secrets.token_hex(24)
        with self.db() as db:
            db.execute('DELETE FROM oauth_states WHERE created<?',(int(time.time())-600,))
            db.execute('INSERT INTO oauth_states VALUES(?,?,?,?,?)',(state,int(time.time()),desktop_port,desktop_nonce or '',return_to or ''))
        return self.google.authorize_url(state)

    def finish_oauth(self,code,state):
        if not self.google:raise HTTPException(503,'Google нэвтрэлт тохируулаагүй')
        if not code or not state:raise HTTPException(400,'Google нэвтрэлт дутуу')
        with self.db() as db:
            row=db.execute('SELECT * FROM oauth_states WHERE state=?',(state,)).fetchone()
            db.execute('DELETE FROM oauth_states WHERE state=?',(state,))
        if not row or row['created']<int(time.time())-600:raise HTTPException(401,'Google state буруу')
        try:profile=self.google.profile(code)
        except ValueError as exc:
            if str(exc)=='unverified':raise HTTPException(403,'Google имэйл баталгаажаагүй')
            raise HTTPException(401,'Google нэвтрэлт амжилтгүй')
        except Exception:
            raise HTTPException(502,'Google нэвтрэлт амжилтгүй')
        self.remember_user(profile)
        token=self.open_session(profile['email'])
        return token,profile,row

    def make_handoff(self,token,nonce):
        code=secrets.token_hex(24)
        with self.db() as db:
            db.execute('INSERT INTO handoffs VALUES(?,?,?,?)',(digest(code),token,nonce or '',int(time.time())+180))
        return code

    def take_handoff(self,code,nonce=''):
        if not code or not re.fullmatch('[0-9a-f]{48}',code):raise HTTPException(400)
        with self.db() as db:
            row=db.execute('SELECT * FROM handoffs WHERE code=?',(digest(code),)).fetchone()
            db.execute('DELETE FROM handoffs WHERE code=?',(digest(code),))
        if not row or row['expires']<int(time.time()):raise HTTPException(401)
        if row['nonce'] and row['nonce']!=nonce:raise HTTPException(401)
        email=self.session_email(row['token'])
        if not email:raise HTTPException(401)
        return dict(token=row['token'],email=email)

    def licenses_for(self,email):
        now=int(time.time())
        with self.db() as db:
            rows=db.execute("SELECT device,months,serial,state FROM billing WHERE email=? AND state='active' AND serial IS NOT NULL ORDER BY created DESC",(email,)).fetchall()
        out=[]
        for row in rows:
            try:info=__import__('serial6').verify(row['serial'],self.key.public_key().public_bytes_raw(),row['device'],now)
            except ValueError:continue
            out.append(dict(device=row['device'],months=row['months'],plan=PLAN_LABEL[row['months']],serial=row['serial'],expires=info['expires'],until=display(info['expires'])))
        return out

    def account(self,email):
        licenses=self.licenses_for(email)
        active=licenses[0] if licenses else None
        return dict(email=email,licenses=licenses,plan=active['plan'] if active else '',until=active['until'] if active else '',device=active['device'] if active else '')

    def sync(self,email,device):
        parse_pc(device)
        licenses=self.licenses_for(email)
        mine=[row for row in licenses if row['device']==device]
        if mine:
            best=max(mine,key=lambda row:row['expires'])
            return dict(email=email,serial=best['serial'],plan=best['plan'],until=best['until'],expires=best['expires'],device=device)
        if licenses:
            return dict(email=email,serial=None,other_device=True,plan=licenses[0]['plan'],until=licenses[0]['until'],device=licenses[0]['device'])
        return dict(email=email,serial=None,plan='',until='',device=device)

def configured():
    env=os.environ
    root=Path(env.get('RAINY_DATA','/data'))
    root.mkdir(parents=True,exist_ok=True)
    pw=env['RAINY_KEY_PASSWORD']
    if len(pw)<20:raise ValueError('RAINY_KEY_PASSWORD')
    key=unlock(root,pw,not (root/'owner-private.pem').is_file())
    secret=wire_key()
    if not secret:raise ValueError('WIRE_API_KEY')
    origin=env['PUBLIC_ORIGIN'].rstrip('/')
    provider=Provider(secret,env.get('TELEGRAM_BOT_TOKEN',''))
    admin=int(env['TELEGRAM_ADMIN_ID']) if env.get('TELEGRAM_ADMIN_ID') else 0
    google=None
    client_id=env.get('GOOGLE_CLIENT_ID','').strip()
    client_secret=env.get('GOOGLE_CLIENT_SECRET','').strip()
    if client_id and client_secret:
        google=GoogleAuth(client_id,client_secret,origin+'/auth/google/callback')
    web=env.get('PUBLIC_WEB','').strip().rstrip('/')
    return Store(root,key,provider,admin,{m:int(env['PRICE_'+str(m)]) for m in MONTHS},origin,env.get('WIRE_MN_WEBHOOK_SECRET',''),google,web)

@asynccontextmanager
async def life(app):
    global store
    store=configured()
    stop=threading.Event()
    workers=[threading.Thread(target=store.reconcile,args=(stop,),daemon=True)]
    if store.admin and getattr(store.api,'bot',None):
        workers.append(threading.Thread(target=store.telegram_loop,args=(stop,),daemon=True))
    for worker in workers:worker.start()
    yield
    stop.set()
    store.pending.set()

app=FastAPI(lifespan=life,docs_url=None,redoc_url=None,openapi_url=None)
store=None

class Claim(BaseModel):
    claim:str=Field(pattern='^[a-f0-9]{64}$')
class Order(Claim):
    device:str=Field(max_length=50)
    months:StrictInt
    amount:StrictInt

@app.middleware('http')
async def no_cache(request,call_next):
    if int(request.headers.get('content-length','0'))>65536:return HTMLResponse('',413)
    response=await call_next(request)
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    return response

@app.get('/health')
def health():
    return {'ready':store is not None}

@app.get('/v6/plans')
def plans():
    return dict(prices=store.prices,public=store.key.public_key().public_bytes_raw().hex())

def request_token(request:Request):
    auth=request.headers.get('authorization') or ''
    if auth.lower().startswith('bearer '):return auth.split(' ',1)[1].strip()
    return request.cookies.get('rainy_session') or ''

def request_email(request:Request):
    return store.session_email(request_token(request))

def allowed_origin(origin):
    return origin in {store.origin, store.web} - {''}

@app.middleware('http')
async def cors(request,call_next):
    origin=request.headers.get('origin','')
    if request.method=='OPTIONS' and allowed_origin(origin):
        response=JSONResponse({})
    else:
        response=await call_next(request)
    if allowed_origin(origin):
        response.headers['Access-Control-Allow-Origin']=origin
        response.headers['Access-Control-Allow-Credentials']='true'
        response.headers['Access-Control-Allow-Headers']='Authorization, Content-Type'
        response.headers['Access-Control-Allow-Methods']='GET, POST, OPTIONS'
        response.headers['Vary']='Origin'
    return response

@app.post('/v6/start')
def start(order:Order, request:Request):
    if os.getenv('WIRE_SALES_ENABLED')!='true':raise HTTPException(503,'Борлуулалт нээгдээгүй')
    if order.amount!=store.prices.get(order.months):raise HTTPException(409)
    email=request_email(request)
    if store.google and not email:raise HTTPException(401,'Google-ээр нэвтэрнэ үү')
    try:return dict(url=store.create(order.device,order.months,order.claim,email))
    except ValueError:raise HTTPException(400)
    except httpx.HTTPError:raise HTTPException(502)

@app.post('/v6/status')
def status(q:Claim):
    o=store.find('claim',digest(q.claim))
    if not o:raise HTTPException(404)
    if o['state'] in ('pending','paid'):
        store.refresh(o['id'])
        o=store.find('claim',digest(q.claim))
    return dict(state=o['state'],serial=o['serial'] if o['state']=='active' else None)

@app.post('/v6/wire')
async def hook(request:Request):
    return store.webhook(await request.body(),request.headers.get('WirePayment-Signature',''))

@app.get('/complete',response_class=HTMLResponse)
def complete():
    return '<meta charset="utf-8"><title>RAINY EXPLAIN</title><h2>RAINY EXPLAIN 6.0</h2><p>Программдаа буцна уу. QPay төлбөр баталгаажмагц лиценз автоматаар идэвхжинэ.</p>'
@app.get('/cancel',response_class=HTMLResponse)
def cancel():
    return '<meta charset="utf-8"><p>RAINY EXPLAIN программдаа буцаж захиалгын төлөв шалгана уу.</p>'

def set_session(response,token):
    response.set_cookie('rainy_session',token,httponly=True,secure=True,samesite='lax',max_age=30*86400,path='/')
    return response

@app.get('/auth/google')
def google_start(port:int|None=None,nonce:str='',return_to:str=''):
    if port is not None and not 1024<=port<=65535:raise HTTPException(400)
    if nonce and not re.fullmatch('[0-9a-f]{16,64}',nonce):raise HTTPException(400)
    allowed={store.origin, store.origin+'/', store.origin+'/account'}
    if store.web:allowed.update({store.web, store.web+'/'})
    if return_to and return_to not in allowed:raise HTTPException(400)
    return RedirectResponse(store.begin_oauth(port,nonce,return_to),status_code=302)

@app.get('/auth/google/callback')
def google_callback(code:str='',state:str=''):
    token,profile,row=store.finish_oauth(code,state)
    if row['desktop_port']:
        handoff=store.make_handoff(token,row['desktop_nonce'])
        target=f"http://127.0.0.1:{int(row['desktop_port'])}/rainy-auth?code={handoff}"
        return set_session(RedirectResponse(target,status_code=302),token)
    dest=row['return_to'] or (store.web or store.origin)+'/'
    if store.web and dest.rstrip('/')==store.web:
        handoff=store.make_handoff(token,'')
        join='&' if '?' in dest else '?'
        dest=dest+join+'handoff='+handoff
    return set_session(RedirectResponse(dest,status_code=302),token)

class Handoff(BaseModel):
    code:str=Field(pattern='^[a-f0-9]{48}$')
    nonce:str=Field(default='',max_length=64)

@app.post('/auth/handoff')
def handoff(body:Handoff):
    return store.take_handoff(body.code,body.nonce)

@app.post('/auth/logout')
def logout(request:Request):
    token=request_token(request)
    if token:
        with store.db() as db:db.execute('DELETE FROM sessions WHERE token=?',(digest(token),))
    response=JSONResponse({'ok':True})
    response.delete_cookie('rainy_session',path='/')
    return response

@app.get('/v6/account')
def account(request:Request):
    email=request_email(request)
    if not email:raise HTTPException(401,'Google-ээр нэвтэрнэ үү')
    return store.account(email)

class Device(BaseModel):
    device:str=Field(max_length=50)

@app.post('/v6/sync')
def sync(body:Device, request:Request):
    email=request_email(request)
    if not email:raise HTTPException(401,'Google-ээр нэвтэрнэ үү')
    try:return store.sync(email,body.device)
    except ValueError:raise HTTPException(400)

@app.get('/account',response_class=HTMLResponse)
def account_page():
    return '''<!doctype html><meta charset="utf-8"><title>RAINY EXPLAIN · Бүртгэл</title>
<body style="margin:0;background:#090d14;color:#f4f7fe;font:16px/1.5 Segoe UI,sans-serif">
<main style="max-width:640px;margin:48px auto;padding:0 20px">
<h1>RAINY EXPLAIN 6.0</h1>
<p id="status">Бүртгэл шалгаж байна…</p>
<p><a id="google" href="/auth/google?return_to=ACCOUNT" style="display:inline-block;background:#6aedd4;color:#08251f;padding:12px 18px;border-radius:10px;text-decoration:none;font-weight:700">Google-ээр нэвтрэх</a></p>
<div id="buy" hidden>
<label>Компьютерийн код <input id="device" style="width:100%;margin:8px 0 16px;padding:10px"></label>
<p><button data-plan="1">1 сар · QPay-ээр төлөх</button> <button data-plan="6">6 сар · QPay-ээр төлөх</button> <button data-plan="12">1 жил · QPay-ээр төлөх</button></p>
</div>
</main>
<script>
const status=document.getElementById('status'),buy=document.getElementById('buy');
document.getElementById('google').href='/auth/google?return_to='+encodeURIComponent(location.origin+'/account');
async function load(){
  const r=await fetch('/v6/account',{credentials:'include'});
  if(!r.ok){status.textContent='Лицензээ Gmail хаяг дээр бүртгүүлэхийн тулд Google-ээр нэвтэрнэ үү.';return}
  const data=await r.json();
  status.textContent=data.email+(data.until?' · '+data.plan+' · '+data.until:' · Идэвхтэй лиценз алга');
  buy.hidden=false;
}
for(const b of document.querySelectorAll('[data-plan]'))b.onclick=async()=>{
  const plans=await (await fetch('/v6/plans')).json();
  const months=+b.dataset.plan,amount=plans.prices[months];
  const claim=[...crypto.getRandomValues(new Uint8Array(32))].map(x=>x.toString(16).padStart(2,'0')).join('');
  const r=await fetch('/v6/start',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({claim,device:device.value.trim(),months,amount})});
  const data=await r.json();
  if(!r.ok){status.textContent=data.detail||'Захиалга үүссэнгүй';return}
  location.href=data.url;
};
load();
</script>'''
