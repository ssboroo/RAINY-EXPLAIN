"""Seller-side issuance and delivery. Ship separately from RAINY."""
import os,sqlite3,time,hashlib,struct,base64,re,ssl,smtplib
from pathlib import Path
from email.message import EmailMessage
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from serial6 import PRODUCT,FORMAT,PLAN_LABEL,end_date,parse_pc,verify,display,save
ROOT=Path(os.getenv('LOCALAPPDATA',Path.home()))/'RainySeller6'
def unlock(root,password,create=False):
    root.mkdir(parents=True,exist_ok=True)
    path=root/'owner-private.pem'
    if create:
        if len(password)<14:raise ValueError('Нууц үгээ 14-өөс цөөнгүй тэмдэгтээр зохионо уу.')
        if (root/'sales.sqlite').exists() or (root/'rainy-public.txt').exists():raise ValueError('Өмнөх түлхүүрээ нөөцөөс сэргээнэ үү.')
        key=Ed25519PrivateKey.generate()
        data=key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.BestAvailableEncryption(password.encode()))
        with path.open('xb') as f:f.write(data)
    try:key=ser.load_pem_private_key(path.read_bytes(),password.encode())
    except (ValueError,TypeError):raise ValueError('Түлхүүр эсвэл нууц үг буруу байна.') from None
    pub=key.public_key().public_bytes_raw()
    dest=root/'rainy-public.txt'
    if dest.exists() and dest.read_text().strip()!=pub.hex():raise ValueError('Нийтийн түлхүүр зөрж байна.')
    save(dest,pub.hex().encode())
    return key

def address(value):
    if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}",value) or len(value)>254:raise ValueError('Имэйл хаяг буруу байна.')
    return value

def connect(root):
    db=sqlite3.connect(root/'sales.sqlite',timeout=10)
    db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS orders (ref TEXT PRIMARY KEY,email TEXT,pc TEXT,months INTEGER,issued INTEGER,expires INTEGER,serial TEXT,sent INTEGER)')
    return db

def issue(root,key,ref,email,device,months,paid,now=None,wire=False):
    if paid is not True:raise ValueError('Эхлээд төлбөр орсныг шалгаж баталгаажуулна уу.')
    ref=ref.strip().upper()
    if not re.fullmatch(r'[A-Z0-9._-]{3,64}',ref):raise ValueError('Гүйлгээний дугаар 3–64 латин үсэг, тоо эсвэл . _ - агуулна.')
    if wire:email=address(email.strip()) if email else 'wire:'+device.strip().upper()
    else:email=address(email.strip())
    device=device.strip().upper()
    ident=parse_pc(device)
    now=int(time.time()) if now is None else now
    db=connect(root)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            old=db.execute('SELECT * FROM orders WHERE ref=?',(ref,)).fetchone()
            if old:
                if (old['email'],old['pc'],old['months'])!=(email,device,months):raise ValueError('Энэ гүйлгээ өөр захиалгад ашиглагдсан байна.')
                return dict(old)
            if wire:last=db.execute('SELECT max(expires) FROM orders WHERE pc=?',(device,)).fetchone()[0]
            else:last=db.execute('SELECT max(expires) FROM orders WHERE pc=? AND email=? COLLATE NOCASE',(device,email)).fetchone()[0]
            expires=end_date(max(now,last or 0),months)
            payload=struct.pack(FORMAT,ident,hashlib.sha256(ref.encode()).digest()[:12],now,expires,months)
            token='RE6-'+base64.urlsafe_b64encode(payload+key.sign(PRODUCT+payload)).decode().rstrip('=')
            verify(token,key.public_key().public_bytes_raw(),device,now)
            db.execute('INSERT INTO orders VALUES (?,?,?,?,?,?,?,NULL)',(ref,email,device,months,now,expires,token))
            return dict(db.execute('SELECT * FROM orders WHERE ref=?',(ref,)).fetchone())
    finally:db.close()

def message(order,user):
    m=EmailMessage()
    m['To']=address(order['email'])
    m['From']=address(user)
    m['Subject']='RAINY EXPLAIN 6.0 · '+PLAN_LABEL[order['months']]+' лиценз'
    m.set_content(f"""Сайн байна уу?

Таны төлбөр баталгаажлаа. Захиалга {order['ref']}.

RAINY EXPLAIN 6.0 Commercial программыг {order['pc']} кодтой компьютер дээр нээж, доорх кодыг бүтнээр хуулан «Идэвхжүүлэх» товч дарна уу. Эсвэл хавсаргасан .rainylic файлыг сонгоорой.

{order['serial']}

Хүчинтэй хугацаа {display(order['expires'])} хүртэл. Автоматаар төлбөр суутгахгүй. Сунгалт эсвэл Windows дахин суулгасны дараа тусламж авах бол энэ захидалд хариулаарай.

Boroo Boldkhuu
RAINY EXPLAIN""")
    m.add_attachment(order['serial'].encode(),maintype='application',subtype='octet-stream',filename='RAINY-6.rainylic')
    return m

def deliver(root,order,host,port,user,secret):
    m=message(order,user)
    if not secret or port not in (465,587):raise ValueError('SMTP нууц үг болон портоо шалгана уу.')
    ctx=ssl.create_default_context()
    smtp=smtplib.SMTP_SSL(host,465,timeout=25,context=ctx) if port==465 else smtplib.SMTP(host,587,timeout=25)
    with smtp as session:
        if port==587:session.starttls(context=ctx)
        session.login(user,secret)
        if session.send_message(m):raise ValueError('Имэйл сервер хаягийг хүлээж авсангүй.')
    db=connect(root)
    try:
        with db:db.execute('UPDATE orders SET sent=? WHERE ref=?',(int(time.time()),order['ref']))
    finally:db.close()
