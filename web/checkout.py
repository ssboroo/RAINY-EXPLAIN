"""Optional website API. The existing licensing service owns payment, approval and issuance.
Run one worker with a persistent data directory outside the public website.
"""
import hashlib
import logging
import os
import re
import secrets
import smtplib
import sqlite3
import ssl
import threading
import time
from contextlib import asynccontextmanager, contextmanager
from email.message import EmailMessage
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, StrictInt

PRICES = {1:39000, 6:195000, 12:351000}
SENDER = 'business@rainy.studio'
WIRE_URL = r'https://pay\.wire\.mn/[A-Za-z0-9_./?&=%-]+'
ROOT = Path(os.environ.get('WEB_ORDER_DATA', '/data/rainy-web'))
lock = threading.Lock()

def enabled():
    env = os.environ
    return bool(env.get('WEB_CHECKOUT_ENABLED') == 'true'
                and re.fullmatch(r'https://[a-z0-9.-]+(?::\d+)?', env.get('WEB_LICENSE_ORIGIN',''))
                and env.get('WEB_SMTP_HOST') and env.get('WEB_SMTP_PASSWORD')
                and env.get('WEB_SMTP_PORT','465') in ('465','587'))

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def upstream(action, payload=None):
    url = os.environ['WEB_LICENSE_ORIGIN'] + '/v6/' + action
    try:
        with httpx.Client(follow_redirects=False, timeout=18, trust_env=False) as client:
            r = client.get(url) if payload is None else client.post(url, json=payload)
            if r.status_code in (400,409,422,429,503):
                raise HTTPException(r.status_code)
            r.raise_for_status()
            return r.json()
    except (httpx.HTTPError,ValueError):
        raise HTTPException(502) from None

@contextmanager
def db():
    conn = sqlite3.connect(ROOT/'web.sqlite',timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn: yield conn
    finally:
        conn.close()

def setup():
    ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS orders (
          token TEXT PRIMARY KEY, reference TEXT UNIQUE, upstream_token TEXT UNIQUE,
          buyer TEXT, device TEXT, months INTEGER, created INTEGER,
          state TEXT, url TEXT, next_poll INTEGER, failures INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS orders_due ON orders(state,next_poll);
        """)

def fetch(token):
    with db() as conn:
        return conn.execute('SELECT * FROM orders WHERE token=?',(token,)).fetchone()

def send(order, serial):
    if not re.fullmatch(r'RE6-[A-Za-z0-9_-]{146}', serial):
        raise ValueError('Invalid license response')
    mail = EmailMessage()
    mail['To'],mail['From'] = order['buyer'], SENDER
    mail['Subject'] = f"RAINY EXPLAIN · {order['months']} сарын лиценз"
    mail['Message-ID'] = f"<web-{order['reference']}@rainy.studio>"
    mail.set_content(f"""Сайн байна уу?

Таны {order['months']} сарын лиценз баталгаажлаа.
Захиалгын дугаар {order['reference']}

Rainy Explain 6.0-ийн лицензийн цонхонд доорх RE6 түлхүүрийг бүтнээр хуулж «Идэвхжүүлэх» дээр дарна уу. Эсвэл «Файл сонгох» товчоор хавсаргасан .rainylic файлыг нээнэ үү.

{serial}

RAINY EXPLAIN
business@rainy.studio · Telegram @boroobro · 90220101""")
    mail.add_attachment(serial.encode('ascii'),maintype='application',subtype='octet-stream',
                        filename='Rainy-Explain.rainylic')
    host,port = os.environ['WEB_SMTP_HOST'],int(os.getenv('WEB_SMTP_PORT','465'))
    ctx = ssl.create_default_context()
    connection = (smtplib.SMTP_SSL(host,port,timeout=20,context=ctx) if port==465
                  else smtplib.SMTP(host,port,timeout=20))
    with connection as smtp:
        if port==587: smtp.starttls(context=ctx)
        smtp.login(SENDER,os.environ['WEB_SMTP_PASSWORD'])
        if smtp.send_message(mail): raise ValueError('SMTP did not accept message')

def process(row):
    token = row['token']
    result = upstream('status',{'claim':row['upstream_token']})
    state = result.get('state')
    if state not in ('pending','paid','canceled','active'):
        raise ValueError('Unexpected state')
    if state=='active':
        with db() as conn:
            conn.execute("UPDATE orders SET state='sending' WHERE token=?",(token,))
        send(row,result['serial'])
        state = 'sent'
    with db() as conn:
        if state in ('sent','canceled'):
            conn.execute("""UPDATE orders SET buyer=NULL,device=NULL,url=NULL,upstream_token=NULL,
                            state=? WHERE token=?""",(state,token))
        else:
            delay = 12 if time.time()-row['created'] < 7200 else 300
            conn.execute('UPDATE orders SET state=?,next_poll=?,failures=0 WHERE token=?',
                         (state,int(time.time())+delay,token))

def poll(stop):
    while not stop.wait(5):
        try:
            now=int(time.time())
            with db() as conn:
                conn.execute("DELETE FROM orders WHERE state IN ('sent','canceled','creating') AND created<?",(now-30*86400,))
                rows=conn.execute("""SELECT * FROM orders WHERE state IN ('pending','paid','sending')
                                AND next_poll<=? ORDER BY next_poll LIMIT 15""",(now,)).fetchall()
            for row in rows:
                if stop.is_set():return
                try:process(row)
                except Exception:
                    logging.warning("Web order will retry %s",row['reference'])
                    delay = min(1800,30 * 2**min(row['failures'],6))
                    with db() as conn:
                        conn.execute("UPDATE orders SET next_poll=?,failures=failures+1 WHERE token=?",
                                     (int(time.time())+delay,row['token']))
        except Exception:
            logging.warning("Website queue unavailable, retrying")

@asynccontextmanager
async def lifespan(app):
    stop=threading.Event()
    if enabled():
        setup()
        threading.Thread(target=poll,args=(stop,),daemon=True).start()
    try:yield
    finally:stop.set()

app = FastAPI(lifespan=lifespan, docs_url=None,redoc_url=None,openapi_url=None)

class Claim(BaseModel):
    claim: str = Field(pattern='^[0-9a-f]{64}$')

class Purchase(Claim):
    email: str = Field(min_length=5,max_length=254)
    device: str = Field(pattern=r'^PC6-[A-Z2-7]{26}-[0-9A-F]{6}$')
    months: StrictInt
    amount: StrictInt

@app.middleware('http')
async def private(request, call_next):
    response = await call_next(request)
    response.headers['Cache-Control']='no-store'
    return response

@app.get('/api/checkout/plans')
def plans():
    available=False
    if enabled():
        try:
            values=upstream('plans')['prices']
            available=all(values.get(str(k))==v for k,v in PRICES.items())
        except (KeyError,HTTPException):pass
    return {'available':available,'prices':PRICES}

@app.post('/api/checkout/start')
def start(order: Purchase):
    if not enabled():raise HTTPException(503)
    if PRICES.get(order.months)!=order.amount:raise HTTPException(409)
    if ('..' in order.email or not re.fullmatch(
        r"[A-Za-z0-9_%+-]+(?:\.[A-Za-z0-9_%+-]+)*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,63}",order.email)):
        raise HTTPException(400)
    token=digest(order.claim)
    with lock:
        row=fetch(token)
        if not row:
            now=int(time.time())
            with db() as conn:
                if conn.execute("SELECT count(*) FROM orders WHERE device=? AND created>?",
                                (order.device,now-600)).fetchone()[0]>=5:raise HTTPException(429)
                conn.execute("""INSERT INTO orders (token,reference,upstream_token,buyer,device,months,created,state,next_poll)
                                VALUES(?,?,?,?,?,?,?,'creating',0)""",
                             (token,secrets.token_hex(10),secrets.token_hex(32),order.email,order.device,order.months,now))
            row=fetch(token)
        if (row['buyer'],row['device'],row['months'])!=(order.email,order.device,order.months):
            raise HTTPException(409)
        if row['state'] not in ('creating','pending'):raise HTTPException(409)
        if row['url']:return {'url':row['url']}
        result=upstream('start',{'device':order.device,'amount':order.amount,
                                  'months':order.months,'claim':row['upstream_token']})
        url=result.get('url','')
        if not isinstance(url,str) or not re.fullmatch(WIRE_URL,url):raise HTTPException(502)
        with db() as conn:
            conn.execute("UPDATE orders SET state='pending',url=? WHERE token=?",(url,token))
        return {'url':url}

@app.post('/api/checkout/status')
def status(query:Claim):
    if not enabled():raise HTTPException(503)
    row=fetch(digest(query.claim))
    if not row or row['state']=='creating':raise HTTPException(404)
    return {'state':row['state'],'reference':row['reference']}

