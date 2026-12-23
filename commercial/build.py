"""Build on the trusted Windows packaging host. No key files or passwords."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXE = 'RAINY-Video-Studio.exe'
SETUP = 'Rainy-Explain-5.0-Commercial-Setup-x64.exe'
NOTICES = ['GPL-3.txt','voice/NOTICE.txt','voice/LICENSE.txt','runtime/ai/Qwen-LICENSE.txt',
           'runtime/code2video/LICENSE','Three-LICENSE.txt','MDI-LICENSE.txt','Tabler-LICENSE.txt',
           'Motion-Canvas-LICENSE.txt','Motion-Canvas-2D-LICENSE.txt','Cinetic-LICENSE.txt',
           'runtime/ai/llama-LICENSE.txt','runtime/js/Node-LICENSE.txt','runtime/Chromium-LICENSE.txt',
           'runtime/js/HyperFrames-LICENSE.txt']

def required(path):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Missing or empty: {path}')
    return path

def run(*args):
    subprocess.run(list(map(str,args)),check=True)

def signed(file, thumb):
    required(file)
    run('signtool.exe','sign','/s','My','/sha1',thumb,'/fd','SHA256',
        '/tr','http://timestamp.digicert.com','/td','SHA256',file)
    run('signtool.exe','verify','/pa','/all','/tw','/v',file)
    # Verify the actual signer and require a timestamp, even if warnings are suppressed.
    run('powershell.exe','-NoProfile','-NonInteractive','-Command',
        "$s=Get-AuthenticodeSignature -LiteralPath '"+str(file).replace("'","''")+
        "'; if ($s.Status -ne 'Valid' -or !$s.TimeStamperCertificate -or "
        "$s.SignerCertificate.Thumbprint -ne '"+thumb+"') {exit 1}")

def build(root, owner, email, thumb, notices, approved):
    if not approved:
        raise ValueError('Confirm review of ownership, EULA and third-party distribution rights')
    if not re.fullmatch(r'[0-9A-Fa-f]{40}',thumb):
        raise ValueError('Expected certificate thumbprint')
    if not re.fullmatch(r'[\w .,&()-]{2,96}',owner) or not owner.strip():
        raise ValueError('Invalid publisher')
    if not re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',email):
        raise ValueError('Invalid support email')
    terms=(root/'commercial/EULA.mn.txt').read_text(encoding='utf-8')
    if owner != 'Boroo Boldkhuu' or email != 'apple.ssboroo@gmail.com' or owner not in terms or email not in terms:
        raise ValueError('Publisher does not match approved license')
    source=required(notices).read_text(encoding='utf-8-sig')
    if not source.strip():
        raise ValueError('Provide reviewed third-party notices and source instructions')
    for name in [EXE,*NOTICES]:
        required(root/'dist'/name)
    out=root/'commercial-output'
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)
        dist=stage/'dist'
        shutil.copytree(root/'dist',dist)
        shutil.copy2(root/'studio.ico',stage)
        (dist/'EULA.txt').write_text(terms,encoding='utf-8-sig')
        (dist/'ThirdParty.txt').write_text(source,encoding='utf-8-sig')
        script=stage/'desktop/installer.iss'
        script.parent.mkdir()
        base=(root/'desktop/installer.iss').read_text(encoding='utf-8-sig')
        for old,new in [('AppPublisher=Rainy Explain',f'AppPublisher={owner}\nAppCopyright=Copyright (C) 2026 {owner}\nLicenseFile=..\\dist\\EULA.txt'),
                        ('OutputBaseFilename=Rainy-Explain-5.0-Offline-Setup-x64','OutputBaseFilename='+Path(SETUP).stem)]:
            if base.count(old)!=1:
                raise ValueError('Review updated Inno Setup template')
            base=base.replace(old,new)
        script.write_text(base,encoding='utf-8-sig')
        signed(dist/EXE,thumb)
        run('ISCC.exe',script)
        release=stage/'release'
        setup=release/SETUP
        signed(setup,thumb)
        with setup.open('rb') as stream:
            digest=hashlib.file_digest(stream,'sha256').hexdigest()
        (release/'SHA256.txt').write_text(f'{digest}  {SETUP}\n',encoding='ascii')
        for name in ['EULA.txt','ThirdParty.txt']:
            shutil.copy2(dist/name,release)
        release.rename(out)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.set_defaults(owner='Boroo Boldkhuu',email='apple.ssboroo@gmail.com')
    for key in ['thumbprint','notices']:
        p.add_argument('--'+key,required=True)
    p.add_argument('--reviewed',action='store_true')
    a=p.parse_args()
    build(ROOT,a.owner,a.email,a.thumbprint,Path(a.notices),a.reviewed)
