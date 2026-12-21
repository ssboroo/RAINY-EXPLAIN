"""Test the pinned upstream model in an isolated environment. Never package weights."""
from pathlib import Path
import os,tempfile,wave
from huggingface_hub import snapshot_download
from narration import synthesize, voices

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    model=snapshot_download('Bokhbat/mongolian-vits-tts',
             revision='61ec0fb022be472719954a2ee29949da33c32cfd',
             allow_patterns=['config.json','best_model.pth','speakers.pth'])
    os.environ.update(VOICE_MODEL=model,VOICE_ENGINE='vits')
    names=voices()
    assert names
    files=synthesize(root,['Усны эргэлт хэрхэн явагддаг вэ?','Ус хөрөхөд жижиг дуслууд үүснэ.'],speaker=names[0],speed=95)
    assert len(files)==2
    for file in files:
        with wave.open(str(file)) as wav:
            assert wav.getframerate()==48000 and wav.getnframes()>24000
            print('Verified duration',wav.getnframes()/48000)
    if os.getenv('RENDER_SAMPLE')=='1':
        from movie import render
        from demo import SEEDS
        render(Path('data/neural-demo'),'Үрийн соёололт',[c['line'] for c in SEEDS])
