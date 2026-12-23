"""Offline signed entitlements. No signing material in client deployments."""
import base64,calendar,datetime as dt,hashlib,os,re,struct,tempfile,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
PRODUCT=b'RAINY EXPLAIN Commercial/v6/'
FORMAT='>16s12sQQB'
MONTHS=(1,6,12)
def end_date(start,months):
    if months not in MONTHS:raise ValueError('1, 6 эсвэл 12 сар сонгоно уу.')
    d=dt.datetime.fromtimestamp(start,dt.timezone(dt.timedelta(hours=8)))
    y,m=divmod(d.year*12+d.month-1+months,12)
    return int(d.replace(year=y,month=m+1,day=min(d.day,calendar.monthrange(y,m+1)[1])).timestamp())

def display(ts):
    return dt.datetime.fromtimestamp(ts,dt.timezone(dt.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')+' УБ'

def machine_code(raw):
    ident=hashlib.sha256(PRODUCT+b'device/'+raw).digest()[:16]
    body=base64.b32encode(ident).decode().rstrip('=')
    return 'PC6-'+body+'-'+hashlib.sha256(ident).hexdigest()[:6].upper()

def parse_pc(code):
    try:
        code=code.strip().upper()
        ident=base64.b32decode(code.split('-')[1]+'======')
        body=base64.b32encode(ident).decode().rstrip('=')
        if len(ident)==16 and code=='PC6-'+body+'-'+hashlib.sha256(ident).hexdigest()[:6].upper():return ident
    except (IndexError,ValueError):pass
    raise ValueError('Компьютерийн код буруу байна. PC6- кодыг бүтнээр хуулна уу.')

def pc():
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\Cryptography',0,winreg.KEY_READ|winreg.KEY_WOW64_64KEY) as key:
        guid=winreg.QueryValueEx(key,'MachineGuid')[0].strip().lower()
    if not re.fullmatch('[0-9a-f-]{36}',guid):raise ValueError('Windows таних кодыг уншиж чадсангүй.')
    return machine_code(guid.encode('ascii'))

def verify(serial,public,device,now=None):
    now=int(time.time()) if now is None else now
    try:
        code=''.join(serial.split())
        if not re.fullmatch('RE6-[A-Za-z0-9_-]{146}',code):raise ValueError()
        raw=base64.urlsafe_b64decode(code[4:]+'==')
        if base64.urlsafe_b64encode(raw).decode().rstrip('=')!=code[4:]:raise ValueError()
        payload,sig=raw[:-64],raw[-64:]
        Ed25519PublicKey.from_public_bytes(public).verify(sig,PRODUCT+payload)
        ident,order,issued,expires,months=struct.unpack(FORMAT,payload)
        if months not in MONTHS or issued>=expires:raise ValueError()
    except (ValueError,InvalidSignature,struct.error):
        raise ValueError('Сериалын гарын үсэг таарахгүй байна. Кодоо шалгана уу.') from None
    if ident!=parse_pc(device):raise ValueError('Энэ лиценз өөр компьютерт бүртгэлтэй.')
    if issued>now+300:raise ValueError('Компьютерийн огноо, цагийг шалгана уу.')
    if now>=expires:raise ValueError('Лицензийн хугацаа дууссан. Шинэ код оруулна уу.')
    return dict(order=order.hex(),issued=issued,expires=expires,months=months)

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:os.replace(f.name,path)
    finally:Path(f.name).unlink(missing_ok=True)
