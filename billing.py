"""Optional teacher subscriptions. Only a verified merchant response grants time."""
from decimal import Decimal, InvalidOperation
import os, secrets, time
import httpx
from fastapi import HTTPException

PRICE=29900

def enabled():
    return os.getenv('QPAY_ENABLED')=='1'

def expiry(c,owner):
    row=c.execute('SELECT expires FROM plans WHERE owner=?',(owner,)).fetchone()
    return row[0] if row else 0

def request(endpoint,payload):
    if not enabled():raise HTTPException(404)
    try:
        with httpx.Client(base_url=os.environ['QPAY_URL'].rstrip('/')+'/',timeout=15,trust_env=False) as client:
            if client.base_url.scheme!='https':raise ValueError()
            token=client.post('auth/token',auth=(os.environ['QPAY_USER'],os.environ['QPAY_PASSWORD'])).raise_for_status().json()['access_token']
            return client.post(endpoint,json=payload,headers={'Authorization':'Bearer '+token}).raise_for_status().json()
    except (KeyError,ValueError,httpx.HTTPError,TypeError):
        raise HTTPException(502,'QPay холболтыг шалгана уу.')

def start(c,owner):
    if not enabled() or owner=='root':raise HTTPException(403)
    row=c.execute('SELECT qr FROM payments WHERE owner=? AND paid=0',(owner,)).fetchone()
    if row:return row[0]
    ref=secrets.token_hex(16)
    if not os.getenv('PUBLIC_URL','').startswith('https://') or not os.getenv('QPAY_CODE'):
        raise HTTPException(503,'Төлбөрийн тохиргоо дутуу.')
    result=request('invoice',dict(invoice_code=os.environ['QPAY_CODE'],sender_invoice_no=ref,
        invoice_receiver_code=owner[:20],invoice_description='Тоглоод сур • Багш 30 хоног',
        amount=PRICE,callback_url=os.environ['PUBLIC_URL'].rstrip('/')+'/payment/'+ref))
    if not result.get('invoice_id') or not result.get('qr_image'):raise HTTPException(502)
    c.execute('INSERT INTO payments VALUES(?,?,?,0,?,?)',(ref,owner,PRICE,result['qr_image'],result['invoice_id']))
    return result['qr_image']

def check(c,owner,ref=None):
    if not enabled():raise HTTPException(404)
    row=c.execute('SELECT * FROM payments WHERE owner=? AND id=coalesce(?,id) ORDER BY rowid DESC LIMIT 1',(owner,ref)).fetchone()
    if not row:raise HTTPException(404)
    if row['paid']:return True
    status=request('payment/check',dict(object_type='INVOICE',object_id=row['invoice'],offset=dict(page_number=1,page_limit=100)))
    try:
        confirmed=any(p['payment_status']=='PAID' and p['payment_currency']=='MNT'
            and Decimal(str(p['payment_amount']))==row['amount'] for p in status['rows'])
    except (TypeError,KeyError,InvalidOperation):
        raise HTTPException(502,'Гүйлгээний мэдээлэл дутуу.')
    if not confirmed:return False
    c.execute('BEGIN IMMEDIATE')
    if c.execute('UPDATE payments SET paid=1,qr=NULL WHERE id=? AND paid=0',(row['id'],)).rowcount:
        until=max(int(time.time()),expiry(c,owner))+30*86400
        c.execute('INSERT OR REPLACE INTO plans VALUES(?,?)',(owner,until))
    c.commit()
    return True
