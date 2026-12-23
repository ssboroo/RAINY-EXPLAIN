import unittest, tempfile, json, wave
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree
from workspace import normalize,fresh,read_project
import scene58,autodirect,generation,narration

class Story(unittest.TestCase):
    def test_context(self):
        doc=fresh('Өвөл зун хавар намар',['Хаврын эхний өдөр.','Ногоо ургана.','Намрын навч.','Навч унав.'])
        self.assertEqual(scene58.context(doc),['Хаврын эхний өдөр.','хавар. Ногоо ургана.','Намрын навч.','намар. Навч унав.'])
        doc['scenes'][1]['visualPrompt']='Өвлийн ой'
        self.assertEqual(scene58.context(doc)[1],'Өвлийн ой')

    def test_editable(self):
        doc=fresh('Дөрвөн улирал',[s+' хөдөө талд гэр байна.' for s in scene58.SEASONS])
        plan=[{} for s in doc['scenes']]
        self.assertEqual(autodirect.design(doc,plan,lambda:None,lambda n:None)['created'],4)
        for shot,scene in zip(plan,doc['scenes']):
            scene.update(shot)
            self.assertGreater(len(shot['parts']),20)
        self.assertNotEqual(plan[1]['parts'],plan[3]['parts'])
        with tempfile.TemporaryDirectory() as root:
            f=Path(root)/'x.rainy'
            f.write_text(json.dumps(normalize(doc)),'utf8')
            self.assertEqual(read_project(f)['scenes'][1]['camera'],plan[1]['camera'])

    def test_camera(self):
        for items in ([[1,0,0,90]],[[30,0,0,120]]*2,[[0,0,101,120]],[[0,0,0,float('nan')]],[[0,0,0,251]]):
            with self.assertRaises(ValueError):scene58.keys(items)
        self.assertEqual(scene58.keys([[0,0,0,100],[100,-20,0,180]])[-1][-1],180)

    def test_svg(self):
        layers=[dict(color=c,xy=[10,20,80,50,30,90]) for c in ['ink','leaf','sun']]
        with patch('local_runtime.installed_model',return_value=True),patch('local_runtime.infer',return_value=dict(layers=layers)):
            polys=scene58.vector_art('Зүүн тийш ниснэ',lambda:None)
        self.assertEqual(len(ElementTree.fromstring(scene58.svg(polys))),3)
        self.assertLess(polys[0]['dx'],0)
        polys[0]['color']='<script>'
        with self.assertRaises(ValueError):scene58.svg(polys)

    def test_speech(self):
        self.assertIn('гурван хэмжээст',narration.spoken('3D зураг'))
        self.assertEqual(len(narration.phrases_for('Өнөөдөр сайхан өдөр. Маргааш ямар байх бол?')),2)
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/'quiet.wav'
            with wave.open(str(p),'wb') as w:
                w.setparams((1,2,22050,0,'NONE',''))
                w.writeframes(bytes(4*44100))
            with self.assertRaises(ValueError):generation.verify_wav(p,True)

    def test_retry(self):
        lines=['Миний өгүүлбэр '+str(k) for k in range(6)]
        with patch('local_runtime.installed_model',return_value=True),patch('local_runtime.infer',side_effect=[{'lines':['Нэг ижил']*4},{'lines':lines[:4]},{'lines':lines[4:]}]):
            self.assertEqual(autodirect.narrate('Эрдэм',lambda:None),lines)
