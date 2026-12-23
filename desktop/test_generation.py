import asyncio
import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import math, struct, wave, shutil
from PIL import Image
import generation
import objects3d
from workspace import Session, fresh, normalize, clip_key

class Generation(TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=root=Path(temp.name)
        self.s=Session(root)
        self.doc=normalize(fresh('Байгаль',['Хөх уулс.','Өглөөний нар мандаж байна.']))
        self.ref=root/'reference.wav'
        with wave.open(str(self.ref),'wb') as w:
            w.setparams((1,2,16000,0,'NONE',''))
            w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(i*.1))) for i in range(64000)))
        self.s.reference=str(self.ref)
        self.args=dict(pack='voice',doc=self.doc,reference=str(self.ref),transcript='Миний жишээ.',consent=True)
        for p in (patch('generation.ready',return_value=True),patch('pro.home',return_value=root)):
            p.start()
            self.addCleanup(p.stop)

    def test_requires_explicit_reference(self):
        for extra in [dict(consent=False),dict(reference='another.wav'),dict(transcript='')]:
            with self.assertRaises(ValueError):
                asyncio.run(self.s.handle('generateMedia',dict(self.args,**extra)))

    def test_voice_new_text_and_stale_clip(self):
        def worker(s,pack,work,job):
            self.assertEqual(job['transcript'],'Миний жишээ.')
            self.assertEqual(job['lines'],['Хөх уулс.','Өглөөний нар мандаж байна.'])
            for i in range(2):shutil.copyfile(work/'reference.wav',work/f'{i}.wav')
        with patch('generation.invoke',side_effect=worker):
            result=asyncio.run(self.s.handle('generateMedia',self.args))
        self.assertEqual(len(result),2)
        self.assertNotEqual(result[0][1],str(self.ref))
        shot=self.doc['scenes'][0]
        shot.update(speaker=3,record=result[0][1],aiReading=shot['subtitle'])
        doc=self.s.validate(self.doc)
        self.assertNotIn('Миний жишээ',json.dumps(doc,ensure_ascii=False))
        self.assertEqual(clip_key(doc,doc['scenes'][0])[0],3)
        shot['subtitle']='Шинэ текст.'
        with self.assertRaises(ValueError):clip_key(self.doc,shot)

    def test_artwork(self):
        self.doc['scenes'][0]['parts']=[['box','mint',0,0,0,1,1,1]]
        self.doc['scenes'][1]['visualPrompt']='Цаст уулын бэлд нар мандана.'
        def worker(s,pack,work,job):
            self.assertEqual(job['lines'],['Цаст уулын бэлд нар мандана.'])
            im=Image.new('RGB',(job['width'],job['height']),'white')
            im.paste('blue',(10,10,200,200))
            im.save(work/'0.png')
        with patch('generation.invoke',side_effect=worker):
            rows=asyncio.run(self.s.handle('generateMedia',dict(pack='art',doc=self.doc)))
        self.assertEqual([row[0] for row in rows],[1])
        self.assertTrue(self.s.visual(rows[0][1]).startswith('data:image/png'))
        self.doc['scenes'][1].update(picture=rows[0][1],aiArt=True)
        self.assertTrue(self.s.validate(self.doc)['scenes'][1]['aiArt'])

    def test_loft(self):
        data={'surfaces':[dict(color='mint',center=[0,0,0],size=[2,3,2],rotation=[0,0,10],
                         sections=[[50,50,30,40],[70,60,90,85],[50,50,70,75],[35,45,20,50],[45,40,35,30]])]}
        with patch('local_runtime.infer',return_value=data),patch('local_runtime.installed_model',return_value=True):
            parts=objects3d.sculpt('Муруй хэлбэртэй баримал',lambda:None)
        self.assertEqual(len(parts[0]),31)
        self.doc['scenes'][0].update(model3d='custom',parts=parts)
        self.assertEqual(normalize(self.doc)['scenes'][0]['parts'],parts)
        parts[0][-1]=2
        with self.assertRaises(ValueError):objects3d.validate(parts)
