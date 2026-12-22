import tempfile,wave
from pathlib import Path
from PIL import Image
import captions,vector_art,creative,voice_clone
from frames import compose,plan
from themes import generate,save_template,load_template
from engine import encoder

def verify():
    assert plan('','Хуримын урилга',0,1)=='invite'
    assert plan('','Хэрхэн эхлэх вэ?',0,1)=='question'
    assert plan('','19:00 цагт',1,2)=='calendar'
    assert generate('Title','Line',1)!=generate('Title','Line',2)
    line='Өнөөдрийн анхны хичээл эхэллээ.'
    for preset in captions.PRESETS.values():
        im=Image.new('RGB',(1080,1080))
        assert captions.layer(line,im.size,preset)(im,.45).getbbox()
    for font in captions.FONTS:
        assert captions.face(font,48).getlength('ӨҮ')>12
    for bad in [{'color':'#fff'},{'size':-1},{'font':'../file.ttf'}]:
        try:captions.validate(bad)
        except ValueError:pass
        else:raise AssertionError('Invalid caption accepted')
    assert captions.layer(line,(1080,1080),dict(visible=False))(Image.new('RGB',(1080,1080)),.2).getbbox() is None
    for bad in ['<svg><script/></svg>','<svg><image href="file:///tmp/x"/></svg>','<!DOCTYPE svg><svg/>']:
        try:vector_art.parse(bad)
        except ValueError:pass
        else:raise AssertionError('Unsafe SVG accepted')
    with tempfile.TemporaryDirectory() as folder:
        p=Path(folder)
        design=dict(theme=generate('A','B',2),caption=captions.PRESETS['Кино'],aspect='16:9  •  1080p',style='Урилга',transition=12)
        save_template(p/'test.rainytheme',design)
        assert load_template(p/'test.rainytheme')==design
        svg=p/'coffee.svg'
        svg.write_text(vector_art.illustration('кофе','#fecc45'),encoding='utf8')
        draw=compose('Кофе',[line],0,'auto',(1080,1080),str(svg))
        assert draw(.2,1).tobytes()!=draw(.6,1).tobytes()
        audio=p/'music.wav'
        creative.music(audio,line,'Тайван')
        with wave.open(str(audio)) as f:
            assert f.getnchannels()==2 and f.getframerate()==48000
        samples=voice_clone.samples(audio,encoder(),True)
        assert voice_clone.spectrum(samples[:22050]).shape==(1,513,86)
        try:voice_clone.location('../other')
        except ValueError:pass
        else:raise AssertionError('Invalid path accepted')
        srt=p/'test.srt'
        srt.write_text('1\n00:00:00,000 --> 00:00:01,000\nСайн уу\n',encoding='utf8')
        assert creative.import_lines(srt)=='Сайн уу'

if __name__=='__main__':verify()
