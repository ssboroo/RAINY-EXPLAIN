"""Build host only. Fetch immutable models, never execute remote Python."""
import hashlib, time, urllib.error, urllib.request
from pathlib import Path
REV='1be2e319a10a88ff2d268eb1ec2977740df729f2'
URL='https://huggingface.co/moonbox-dev/OpenVoiceV2-ONNX/resolve/'+REV+'/'
FILES={'converter.onnx':'17c254cb33ca437f192d80e3bdc9cfdde39620aeb995a472345352e393955b64',
       'ref_encoder.onnx':'2e8b8b34c880b6f5759b31e7a8ee4ac0a5eeeca2362ec5d1270c10793703ad02'}
RETRY=(429,500,502,503,504)

def fetch(url, timeout, limit=None):
    last=None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                return response.read() if limit is None else response.read(limit)
        except urllib.error.HTTPError as exc:
            last=exc
            if exc.code not in RETRY or attempt==4:
                raise
        except urllib.error.URLError as exc:
            last=exc
            if attempt==4:
                raise
        time.sleep(2 ** attempt)
    raise last

def download(dest):
    dest.mkdir(exist_ok=True,parents=True)
    for name,digest in FILES.items():
        data=fetch(URL+'int8/'+name,120,34000000)
        if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Voice file checksum mismatch')
        (dest/name).write_bytes(data)
    license=fetch('https://raw.githubusercontent.com/myshell-ai/OpenVoice/main/LICENSE',40).decode()
    if 'Permission is hereby granted' not in license:raise ValueError('Check license')
    (dest/'LICENSE.txt').write_text('OpenVoice V2 by MyShell. ONNX INT8 conversion by Moonbox (MIT).\n'+URL+'\n'+license,encoding='utf8')
if __name__=='__main__':download(Path('dist/tone'))
