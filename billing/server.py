"""RAINY 6 billing. One persistent service, one worker, no buyer secrets in Telegram."""
import hashlib,hmac,json,os,re,secrets,sqlite3,sys,threading,time,logging
from contextlib import contextmanager,asynccontextmanager
from pathlib import Path
import httpx
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel,Field,StrictInt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'commercial'))
from serial6 import parse_pc,MONTHS,PLAN_LABEL,display,save
from issuer6 import issue,unlock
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
    def __init__(self,root,key,provider,admin,prices,origin,secret=''):
        if type(admin)!=int or admin<0:raise ValueError('TELEGRAM_ADMIN_ID')
        if set(prices)!=set(MONTHS) or any(type(n)!=int or not 0<n<=10**9 for n in prices.values()):raise ValueError('prices')
        if not re.fullmatch(r'https://[a-z0-9.-]+(?::\d{1,5})?',origin):raise ValueError('PUBLIC_ORIGIN')
        self.root,self.key,self.api,self.admin,self.prices,self.origin,self.secret=root,key,provider,admin,prices,origin,secret
        self.lock=threading.RLock()
        self.pending=threading.Event()
        with self.db() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS billing(id TEXT PRIMARY KEY,claim TEXT UNIQUE,device TEXT,months INTEGER,amount INTEGER,created INTEGER,intent TEXT UNIQUE,url TEXT,state TEXT,serial TEXT,notified INTEGER DEFAULT 0,checked INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS progress(id INTEGER PRIMARY KEY,offset INTEGER);
            CREATE INDEX IF NOT EXISTS current_state ON billing(state,checked);
            ''')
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
    def create(self,pc,months,claim):
        parse_pc(pc)
        if months not in MONTHS or not re.fullmatch('[0-9a-f]{64}',claim):raise ValueError()
        token=digest(claim)
        with self.lock:
            order=self.find('claim',token)
            if not order:
                with self.db() as db:
                    if db.execute('SELECT count(*) FROM billing WHERE device=? AND created>?',(pc,int(time.time())-600)).fetchone()[0]>=5:raise HTTPException(429)
                    db.execute("INSERT INTO billing(id,claim,device,months,amount,created,state) VALUES(?,?,?,?,?,?,'pending')",
                               (secrets.token_hex(16),token,pc,months,self.prices[months],int(time.time())))
                order=self.find('claim',token)
            if order['device']!=pc or order['months']!=months:raise HTTPException(409)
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
            sale=issue(self.root,self.key,'WIRE-'+ref,None,o['device'],o['months'],True,wire=True)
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
    return Store(root,key,provider,admin,{m:int(env['PRICE_'+str(m)]) for m in MONTHS},origin,env.get('WIRE_MN_WEBHOOK_SECRET',''))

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

@app.post('/v6/start')
def start(order:Order):
    if os.getenv('WIRE_SALES_ENABLED')!='true':raise HTTPException(503,'Борлуулалт нээгдээгүй')
    if order.amount!=store.prices.get(order.months):raise HTTPException(409)
    try:return dict(url=store.create(order.device,order.months,order.claim))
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
