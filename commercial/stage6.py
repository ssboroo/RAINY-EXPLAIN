"""CI uses a fresh test key. A seller build only consumes the public verification bytes."""
from pathlib import Path
import os,sys,tempfile,re,shutil,subprocess
from serial6 import pc
from issuer6 import issue,Ed25519PrivateKey
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'desktop'))
import licensing6 as lic

def stage():
    seller=os.environ.get('RAINY_ISSUER_PUBLIC','').strip()
    origin=os.environ.get('RAINY_BILLING_ORIGIN','').strip().rstrip('/')
    if not origin and (ROOT/'commercial/billing-origin.txt').is_file():origin=(ROOT/'commercial/billing-origin.txt').read_text().strip().rstrip('/')
    if origin and not re.fullmatch(r'https://[a-z0-9.-]+(?::\d{1,5})?',origin):raise ValueError('Expected HTTPS billing origin')
    pinned=ROOT/'commercial/rainy-public.txt'
    if not seller and pinned.is_file():seller=pinned.read_text().strip()
    owner_file=ROOT/'commercial/owner-test-public.txt'
    owner=owner_file.read_text().strip() if owner_file.is_file() else ''
    if owner:
        if seller or origin:raise ValueError('Owner test and commercial configuration must be separate')
        if not re.fullmatch('[0-9a-f]{64}',owner) or len(set(owner))<8:raise ValueError('Invalid owner-test public key')
        seller=owner
    elif seller:
        if not origin:raise ValueError('Set RAINY_BILLING_ORIGIN')
        if not re.fullmatch('[0-9a-f]{64}',seller) or len(set(seller))<8:raise ValueError('Expected rainy-public.txt contents only')
    else:
        key=Ed25519PrivateKey.generate()
        seller=key.public_key().public_bytes_raw().hex()
        with tempfile.TemporaryDirectory() as tmp:
            order=issue(Path(tmp),key,'TEST-6','test@example.org',pc(),1,True)
            (ROOT/'test-activation.tmp').write_text(order['serial'],encoding='ascii')
    (ROOT/'desktop/trust6.py').write_text('PUBLIC=bytes.fromhex("'+seller+'")\nORIGIN='+repr(origin)+'\n',encoding='ascii')
    (ROOT/'dist/EULA.txt').write_text((ROOT/'commercial/EULA.mn.txt').read_text('utf8'),encoding='utf-8-sig')
    with open(os.environ['GITHUB_OUTPUT'],'a') as out:print('mode='+('owner-test' if owner else 'test' if (ROOT/'test-activation.tmp').exists() else 'seller'),file=out)

def expire_trial():
    import time
    import trial6
    from trust6 import PUBLIC
    folder=lic.directory()
    device=pc()
    now=int(time.time())
    current=trial6.read(folder,device,PUBLIC,now)
    if current:
        trial6.write(folder,dict(current,expires=now-1,seen=now),device,PUBLIC)

def smoke(app):
    from trust6 import PUBLIC
    def probe(expected):
        rc=subprocess.run([app,'--license-check'],timeout=90).returncode
        if rc!=expected:raise RuntimeError(f'Activation check {rc} instead of {expected}')
    probe(0)
    f=ROOT/'test-activation.tmp'
    if f.exists():
        token=f.read_text('ascii')
        lic.check(token,public=PUBLIC)
        probe(0)
        data=lic.directory()/'license.json'
        original=data.read_bytes()
        data.write_text('{"token":"invalid","seen":0}')
        expire_trial()
        probe(6)
        data.write_bytes(original)
        probe(0)
        print('Tested trial, valid and invalid license on installed app.')
    elif (ROOT/'commercial/owner-test-public.txt').is_file():
        # This CI-only test validates both active and expired trial on the
        # owner-key package, then restores the original active trial for
        # offline renderer tests. User licenses are signed outside CI.
        import trial6
        device=pc()
        folder=lic.directory()
        original=trial6.read(folder,device,PUBLIC)
        assert original is not None
        try:
            expire_trial()
            probe(6)
        finally:
            trial6.write(folder,original,device,PUBLIC)
        probe(0)
        print('Verified owner test package gate; device-bound owner serial signed separately.')
    else:
        expire_trial()
        probe(6)
        print('Verified trial then locked customer installation. Private key remains with seller.')
if __name__=='__main__':
    if sys.argv[1]=='stage':stage()
    elif sys.argv[1]=='smoke':smoke(sys.argv[2])
