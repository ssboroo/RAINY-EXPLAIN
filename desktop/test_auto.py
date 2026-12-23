import asyncio, json, tempfile, unittest, wave
from pathlib import Path
from unittest.mock import patch
import autodirect, chimege
from workspace import Session,fresh,normalize,read_project,clip_key

PARTS=[['box','blue',x,0,0,1,1,1] for x in [-1,0,1]]

class Auto(unittest.TestCase):
    def test_plan(self):
        with tempfile.TemporaryDirectory() as tmp, patch('creative_engine.local_plan',side_effect=ValueError), patch('objects3d.generate',return_value=PARTS) as make:
            session=Session(tmp)
            doc=fresh('Аялал',['Галт тэрэг','Галт тэрэг','Миний зураг','Үнэ 20%','Ус'])
            doc['scenes'][2]['model3d']='forest'
            data=asyncio.run(session.handle('plan',dict(doc=doc,geometry=True)))
            self.assertEqual(data['created'],3)
            self.assertEqual(make.call_count,2)
            self.assertNotIn('parts',data['scenes'][2])
            self.assertEqual(data['scenes'][3]['effect'],'chart')
            doc['scenes'][0].update(data['scenes'][0])
            self.assertEqual(normalize(doc)['scenes'][0]['parts'],PARTS)

    def test_cancel(self):
        with patch('objects3d.generate',side_effect=InterruptedError),self.assertRaises(InterruptedError):
            autodirect.design(fresh('Ус',['Нар']),[{}],lambda:None,lambda x:None)

    def test_bad_geometry(self):
        with patch('objects3d.generate',return_value=[PARTS[0]]*3):
            plan=[{}]
            result=autodirect.design(fresh('Ус',['Ой мод']),plan,lambda:None,lambda x:None)
            self.assertEqual(result['failed'],1)
            self.assertEqual(plan[0]['model3d'],'forest')

    def test_script(self):
        lines=['Өгүүлбэр '+str(i) for i in range(6)]
        with patch('local_runtime.installed_model',return_value=True),patch('local_runtime.infer',side_effect=[{'lines':lines[:4]},{'lines':lines[4:]}]):
            self.assertEqual(autodirect.narrate('Хавар',lambda:None),lines)

    def test_import(self):
        import math,struct
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/'дуу.wav'
            with wave.open(str(path),'wb') as w:
                w.setparams((1,2,16000,0,'NONE',''))
                w.writeframes(b''.join(struct.pack('<h',int(9000*math.sin(i*.12))) for i in range(16000)))
            doc=fresh('Бичлэг',['Миний хоолой'])
            doc['scenes'][0].update(speaker=3,record=str(path))
            project=root/'voice.rainy'
            project.write_text(json.dumps(doc),encoding='utf8')
            session=Session(tmp)
            doc=read_project(project)
            session.allow_project(doc)
            self.assertGreater(session.preview_voice(session.validate(doc),0)['seconds'],.7)
            self.assertTrue(session.prepare(doc,True)['lengths'][0]>20)

    def test_online(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',CHIMEGE_TOKEN='fixture'),patch('http.client.HTTPSConnection') as connect:
            response=connect.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=b'RIFF0000WAVE'
            dest=Path(tmp)/'v.wav'
            chimege.speak('Мэнд','FEMALE3v2',dest)
            self.assertEqual(connect.return_value.request.call_args.args[2],'Мэнд'.encode())
            response.status=403
            with self.assertRaises(RuntimeError):chimege.speak('Тест','MALE4v2',dest)
