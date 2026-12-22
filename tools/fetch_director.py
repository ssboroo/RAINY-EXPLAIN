"""Fetch only the two immutable, digest-checked model data files."""
from pathlib import Path
from hashlib import sha256
import subprocess

dest=Path('dist/director')
dest.mkdir(parents=True,exist_ok=True)
for path,name,digest in [
    ('onnx/model_quantized.onnx','model.onnx','f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193'),
    ('tokenizer.json','tokenizer.json','0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39')]:
    pending=dest/(name+'.tmp')
    url='https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/'+path
    subprocess.run(['curl','-fsSL','--retry','3','--max-time','180','-o',str(pending),url],check=True)
    if sha256(pending.read_bytes()).hexdigest()!=digest:raise ValueError(path)
    pending.replace(dest/name)

dest=Path('dist/openvoice')
dest.mkdir(parents=True,exist_ok=True)
for name,digest in [
    ('converter.onnx','22a79ab872d1fd3b9da5853f7725b97fddac1a6eee18f8478ea5d010973fa4c3'),
    ('ref_encoder.onnx','50742432520f98aabe70148674109fbe66a33f3a73fa5cd014edd600830b6321')]:
    pending=dest/(name+'.tmp')
    url='https://huggingface.co/moonbox-dev/OpenVoiceV2-ONNX/resolve/main/fp16/'+name
    subprocess.run(['curl','-fsSL','--retry','3','--max-time','180','-o',str(pending),url],check=True)
    if sha256(pending.read_bytes()).hexdigest()!=digest:raise ValueError(name)
    pending.replace(dest/name)
