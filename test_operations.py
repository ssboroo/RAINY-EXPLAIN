import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from test_flow import client, admin, auth, server
import maintenance

class Operations(unittest.TestCase):
    def test_experiment(self):
        from demo import SEEDS
        data=client.post("/api/draft",headers=admin,params=dict(title="Үрийн соёололт",mode=5)).json()
        self.assertEqual(server.generate("\n".join(data["lines"]),5),SEEDS)
        from scenes import main_scene
        frame=main_scene("Үрийн соёололт",SEEDS[2]["line"],2,5)(.8,1)
        bare=sum(frame.getpixel((1120+140*(n%5),326+145*(n//5)))==(255,207,117) for n in range(20))
        self.assertEqual(bare,5)
        self.assertTrue(all(len(set(c[k][1:]))==3 for c in SEEDS for k in ("game","test")))

    def test_application_denial(self):
        item=client.post('/api/register',json={'alias':'Болор'}).json()
        row=next(s for s in client.get('/api',headers=admin).json()['staff'] if s['id'].startswith(item['code']))
        self.assertEqual(client.post('/api/admin/reject/'+row['id'],headers=admin).status_code,200)
        self.assertEqual(client.get('/api',headers=auth(item['key'])).status_code,404)

    def test_pdf_review(self):
        import io
        from reportlab.pdfgen.canvas import Canvas
        out=io.BytesIO()
        page=Canvas(out)
        page.drawString(20,600,'Energy from sunlight helps plants grow and develop new leaves.')
        page.save()
        response=client.post('/api/extract',headers={**admin,'Content-Type':'application/pdf'},content=out.getvalue())
        self.assertIn('sunlight',response.json()['text'])
        self.assertEqual(client.post('/api/extract',headers=admin,content='txt').status_code,415)

    def test_new_scenes(self):
        from scenes import main_scene
        from narration import spoken
        for text in ('Ургамлын үндэс', 'Ахиц 60%', 'Хөгжмийн аялгуу', '5 − 3 = 2','4 × 5 = 20'):
            frame=main_scene('Жишээ',text,0,1)
            self.assertNotEqual(frame(0,1).crop((100,230,1820,850)).tobytes(),frame(.8,1).crop((100,230,1820,850)).tobytes())
        self.assertEqual(spoken('07:35'),'долоон цаг гучин таван минут')
        self.assertEqual(spoken('7км²'),'долоон квадрат километр')

    def test_registration(self):
        item=client.post('/api/register',json={'alias':'Саруул'}).json()
        staff=auth(item['key'])
        self.assertEqual(client.get('/api',headers=staff).status_code,403)
        row=next(s for s in client.get('/api',headers=admin).json()['staff'] if s['id'].startswith(item['code']))
        self.assertTrue(row['pending'])
        path='/api/staff/'+row['id']
        self.assertEqual(client.post(path,headers=staff).status_code,403)
        self.assertEqual(client.post(path,headers=admin).status_code,200)
        self.assertFalse(client.get('/api',headers=staff).json()['admin'])
        self.assertEqual(client.get('/api/admin/status',headers=staff).status_code,403)
        self.assertEqual(client.post('/api/admin/backup',headers=staff).status_code,403)
        self.assertEqual(client.post('/api/admin/reject/'+row['id'],headers=admin).status_code,409)
        client.post(path,headers=admin)
        self.assertEqual(client.get('/api',headers=staff).status_code,404)

    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            lid='a'*20
            with closing(sqlite3.connect(root/'lessons.db')) as db:
                db.execute('CREATE TABLE lesson(id,media,state)')
                db.execute("INSERT INTO lesson VALUES(?,'voice-a','ready')",(lid,))
                db.commit()
            stage=root/lid/'voice-a'
            stage.mkdir(parents=True)
            for item in maintenance.media:(stage/item).write_bytes(b'previous')
            for i in range(8):maintenance.snapshot(root)
            archives=maintenance.archives(root)
            self.assertEqual(len(archives),7)
            (stage/'lesson.mp4').write_bytes(b'new')
            dest=root/'restored'
            maintenance.restore(archives[0],dest)
            self.assertEqual((dest/lid/'voice-a/lesson.mp4').read_bytes(),b'previous')
            with self.assertRaises(FileExistsError):maintenance.restore(archives[0],dest)

    def test_concurrent_dashboard(self):
        def get(i):
            response=client.get('/api',headers=admin)
            return response.status_code,response.json().get('role')
        with ThreadPoolExecutor(max_workers=12) as pool:
            self.assertEqual(list(pool.map(get,range(60))),[(200,'teacher')]*60)
