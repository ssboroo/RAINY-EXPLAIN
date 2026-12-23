import json, tempfile,unittest
from unittest.mock import patch
from pathlib import Path
import objects3d
from workspace import fresh,normalize

class Parts(unittest.TestCase):
    def test_model(self):
        good=dict(shape='sphere',color='mint',x=0,y=0,z=0,w=2,h=2,d=2)
        with patch('local_runtime.infer',return_value={'parts':[good,dict(good,x=2,color='blue'),dict(good,x=-2,color='blue')]}),patch('local_runtime.installed_model',return_value=True):
            parts=objects3d.generate("Дугуй",lambda:None)
        d=fresh('Тест',['Санчир','Хот'])
        d['scenes'][0].update(model3d='custom',parts=parts)
        data=normalize(json.loads(json.dumps(d)))
        self.assertEqual(data['scenes'][0]['parts'],parts)
        self.assertEqual(data['scenes'][1]['model3d'],'auto')
        for bad in [[['box','mint',0,0,0,1,-1,1]],parts*80,[['invalid','mint',1,1,1,1,1,1]]]:
            with self.assertRaises(ValueError):objects3d.validate(bad)

    def test_glb(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.glb'
            objects3d.export_glb('custom',[['box','gold',0,0,0,2,1,1],['sphere','blue',0,1,0,1,1,1]],path)
            self.assertEqual(path.read_bytes()[:4],b'glTF')
