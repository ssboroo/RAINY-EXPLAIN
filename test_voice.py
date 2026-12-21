import unittest,tempfile,wave,math,json
from pathlib import Path
from array import array
from narration import spoken
from speech_audio import choose,inspect_take
from voice_pack import prepare

class Voice(unittest.TestCase):
    def test_reading(self):
        for source,target in [('1/2','хоёрны нэг'),('3-р анги','гуравдугаар анги'),('12:30','арван хоёр цаг гучин минут'),
            ('4.05','дөрөв бүхэл зууны тав'),('60 км/ц','цагт жаран километр'),('7*3=21','долоо үржих гурав тэнцүү хорин нэг'),
            ('39,900₮','гучин есөн мянган есөн зуун төгрөг')]:
            with self.subTest(source=source):self.assertEqual(spoken(source),target)
    def test_select(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name,seconds in [('silent',0),('good',1),('drag',3)]:
                with wave.open(str(root/name),'wb') as w:
                    w.setparams((1,2,16000,0,'NONE',''))
                    w.writeframes(bytes(16000)+array('h',[int(6000*math.sin(i*.08)) for i in range(seconds*16000)]).tobytes()+bytes(32000))
            reading=choose([root/'silent',root/'drag',root/'good'],'Монгол хэлээр',11)
            self.assertEqual(reading.source.name,'good')
            self.assertGreater(reading.start,.35)
            self.assertLess(reading.end,1.7)
            with self.assertRaises(ValueError):inspect_take(root/'silent','тест')
    def test_inference_settings(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in ['best_model.pth','speakers.pth']:(root/name).touch()
            (root/'config.json').write_text('{"model_args":{}}')
            path=Path(prepare(root,root/'pack',1.12,.51,.55))
            self.assertEqual(json.loads((path/'config.json').read_text())['model_args']['length_scale'],1.12)
            self.assertEqual(json.loads((root/'config.json').read_text())['model_args'],{})
