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

    def test_adaptive_mux(self):
        from engine import encoder
        import subprocess
        import orchestration
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            doc=fresh('Тест',['Тэгшитгэл','Хямдрал 20%','График'])
            doc['size']=[320,180]
            for s in doc['scenes']:s['renderer']=orchestration.route(s)
            counts=[11,13,17]
            with wave.open(str(root/'dub.wav'),'wb') as w:
                w.setparams((1,2,48000,0,'NONE',''))
                w.writeframes(bytes(sum(counts)*3200))
            (root/'dub.srt').write_text('Test')
            def fixture(kind,path,doc,prepared,check,progress):
                subprocess.run([encoder(),'-v','error','-f','lavfi','-i','color=blue:s=320x180:r=30',
                                '-frames:v',str(sum(prepared[1])),'-c:v','libx264',str(path)],check=True)
            target=root/'out.mp4'
            with patch('orchestration.render_group',side_effect=fixture) as draw:
                orchestration.combine(target,doc,(root,counts),lambda:None,lambda x:None)
            self.assertEqual([c.args[0] for c in draw.call_args_list],['code2video','hyperframes','manim'])
            raw=subprocess.check_output([encoder(),'-v','error','-i',str(target),'-an','-f','rawvideo','-pix_fmt','rgb24','-'])
            self.assertEqual(len(raw),320*180*3*sum(counts))
            self.assertEqual(target.with_suffix('.wav').read_bytes(),(root/'dub.wav').read_bytes())

    def test_generated_profile(self):
        import objects3d
        outline=dict(height=1.5,color='blue',radii=[4,5,6,7,6,4,3,4])
        with patch('local_runtime.installed_model',return_value=True),patch('local_runtime.infer',return_value=outline):
            doc=fresh('Урлал',['Шаазан ваар'])
            shots=[{}]
            self.assertEqual(autodirect.design(doc,shots,lambda:None,lambda x:None)['created'],1)
            part=shots[0]['parts'][0]
            self.assertEqual(part[0],'profile')
            self.assertEqual(len(part),19)
            part[11]=-1
            with self.assertRaises(ValueError):objects3d.validate([part])

    def test_vehicle_and_repetition(self):
        import objects3d
        config=dict(paint='mint',length='long',axles='3',load='empty')
        with patch('local_runtime.installed_model',return_value=True),patch('local_runtime.infer',return_value=config):
            truck=objects3d.generate('A blue toy truck with box body and four black wheels',lambda:None)
            tires=[p for p in truck if p[:2]==['cylinder','navy']]
            self.assertEqual(len(tires),4)
            self.assertEqual(len({p[2] for p in tires}),2)
            self.assertTrue(any(p[1]=='blue' for p in truck))
            self.assertTrue(any(p[1]=='glass' for p in truck))
        repeat=[dict(shape='box',color='steel',x=i,y=0,z=0,w=4,h=2,d=3) for i in range(5)]
        with patch('local_runtime.installed_model',return_value=True),patch('local_runtime.infer',return_value={'parts':repeat}):
            with self.assertRaises(ValueError):objects3d.generate('Завь',lambda:None)
