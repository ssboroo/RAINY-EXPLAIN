"""Exercise packaged native dependencies on Windows using synthetic speech only."""
import tempfile
from pathlib import Path

def verify_install(app):
    from test_objects import verify_objects
    verify_objects()
    import voice_clone as vc
    import creative,vector_art
    from engine import audio,encoder,DEFAULT_VOICE
    base=vc.ROOT
    try:
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            vc.ROOT=p/'profiles'
            line='Өглөөний мэнд. Өнөөдөр бид шинэ аялалд гарч байна. Тэнгэр цэлмэг, нарлаг сайхан өдөр байна.'
            ref=audio(p,0,line,DEFAULT_VOICE,85,'')
            key=vc.create('Дотоод туршилт',ref,encoder())
            assert vc.listing()[key]=='Дотоод туршилт'
            clone=audio(p,1,'Сайн байна уу? Өнөөдөр бид аялна.',4,100,'',key)
            assert clone.stat().st_size>8000
            vc.location(key).unlink()
            assert not vc.listing()
            srt=p/'clip.srt'
            srt.write_text('1\n00:00:00,000 --> 00:00:01,000\nСайн уу\n',encoding='utf8')
            assert creative.import_lines(srt)=='Сайн уу'
            art=vector_art.animation(vector_art.illustration('Кофе','#4790ff'),(240,240),3)
            assert art(.1).tobytes()!=art(.5).tobytes()
    finally:vc.ROOT=base
