"""Install verified 256x144 previews inside the portable HTML."""
import base64,gzip,json,re
from pathlib import Path
files=sorted(Path("checks").rglob("*.webp"))
images={int(f.stem):f for f in files}
assert set(images)==set(range(1,134)),sorted(set(range(1,134))-set(images))
p=Path('out/Rainy-Explain-MN.html')
text=p.read_text(encoding='utf8')
needle=re.search(r'<script id="source" type="text/plain">([^<]+)</script>',text)
data=json.loads(gzip.decompress(base64.b64decode(needle[1])))
for r in data['catalog']:
    img=images[r['i']].read_bytes()
    assert img.startswith(b'RIFF') and img[8:12]==b'WEBP'
    r['cuts']=json.loads(images[r['i']].with_suffix('.cuts').read_text())
    r['image']=base64.b64encode(img).decode()
assert len(data['catalog'])==len(data['scenes'])==len(images)
payload=base64.b64encode(gzip.compress(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)).decode()
p.write_text(text[:needle.start(1)]+payload+text[needle.end(1):],encoding='utf8')
print('Packaged',len(files),'previews and',len(data['model']),'local text features.')
