"""Build host only. Fetch immutable models, never execute remote Python."""
import hashlib, urllib.request
from pathlib import Path
REV='1be2e319a10a88ff2d268eb1ec2977740df729f2'
URL='https://huggingface.co/moonbox-dev/OpenVoiceV2-ONNX/resolve/'+REV+'/'
FILES={'converter.onnx':'17c254cb33ca437f192d80e3bdc9cfdde39620aeb995a472345352e393955b64',
       'ref_encoder.onnx':'2e8b8b34c880b6f5759b31e7a8ee4ac0a5eeeca2362ec5d1270c10793703ad02'}
def download(dest):
    dest.mkdir(exist_ok=True,parents=True)
    for name,digest in FILES.items():
        data=urllib.request.urlopen(URL+'int8/'+name,timeout=120).read(34000000)
        if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Voice file checksum mismatch')
        (dest/name).write_bytes(data)
    license=urllib.request.urlopen('https://raw.githubusercontent.com/myshell-ai/OpenVoice/main/LICENSE',timeout=40).read().decode()
    if 'Permission is hereby granted' not in license:raise ValueError('Check license')
    (dest/'LICENSE.txt').write_text('OpenVoice V2 by MyShell. ONNX INT8 conversion by Moonbox (MIT).\n'+URL+'\n'+license,encoding='utf8')
if __name__=='__main__':download(Path('dist/tone'))
