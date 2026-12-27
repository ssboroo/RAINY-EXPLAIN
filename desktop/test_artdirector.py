import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import artdirector as art

class ArtTests(TestCase):
    @patch.object(art.rt,'installed_model',return_value=False)
    def test_cues(self,_):
        p=lambda line:art.prompt(line,'','', 'film',0,lambda:None)
        self.assertIn('Bactrian camel',p('Говийн тэмээ.'))
        self.assertIn('aerial view',p('Хөвсгөл нуурыг дээрээс харна.'))
        self.assertNotIn('mountain',p('Роботтой уулзлаа.'))
        self.assertNotIn('sunrise',p('Нуурын мандал.'))
        with self.assertRaises(ValueError):p('Юу ч алга.')
        self.assertIn('blue porcelain',p('blue porcelain teapot'))

    @patch.object(art.rt,'installed_model',return_value=True)
    @patch.object(art.rt,'infer',return_value={'shot':'eagle over a canyon'})
    def test_context(self,infer,_):
        self.assertEqual(art.describe('Тэр ниснэ.','Аялал','Бүргэд',lambda:None),'eagle over a canyon')
        self.assertIn('Previous: Бүргэд',infer.call_args.args[0])
        infer.side_effect=InterruptedError
        with self.assertRaises(InterruptedError):art.describe('Тэр ниснэ.','','',lambda:None)

    def test_corrupt_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            weights=root/'test.model'
            weights.write_bytes(b'partial')
            with self.assertRaises(ValueError),patch.object(art.rt,'execute') as run:
                art.paint({},root,lambda:None,lambda n:None,weights,weights)
            run.assert_not_called()

    def test_adjacent_project_images(self):
        import json
        from workspace import fresh,read_project
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp).resolve()
            path=folder/'demo.rainy'
            doc=fresh('Тал',['Нар мандав.','Үдэш болов.'])
            doc['scenes'][0].update(aiArt=True,picture='0.png')
            doc['scenes'][1].update(aiArt=True,picture='../1.png')
            path.write_text(json.dumps(doc))
            (folder/'0.png').touch()
            shots=read_project(path)['scenes']
            self.assertEqual(shots[0]['picture'],str(folder/'0.png'))
            self.assertEqual(shots[1]['picture'],'../1.png')

    def test_snow_moves_and_is_seekable(self):
        from creative_engine import canvas_frames, timeline, heuristic_plan
        from PIL import Image
        with tempfile.TemporaryDirectory() as temp:
            name=Path(temp)/'frame.png'
            Image.new('RGB',(320,180),'#002038').save(name)
            lines=['Цас орно.']
            plan=heuristic_plan('Өвөл',lines)
            plan[0].update(aiArt=True,camera=[[0,0,0,100],[100,0,0,100]])
            movie=timeline('Өвөл',lines,plan,[30],(320,180),0,{0:str(name)},False)
            with canvas_frames(movie) as frame:
                first=frame(0)
                self.assertNotEqual(first,frame(22))
                self.assertEqual(first,frame(0))
