import os, tempfile, secrets, io, unittest, subprocess
from unittest.mock import patch
from fastapi.testclient import TestClient
from reportlab.pdfgen.canvas import Canvas

temp=tempfile.TemporaryDirectory()
os.environ.update(DATA_DIR=temp.name, TEACHER_KEY=secrets.token_hex(24))
for var in ['OLLAMA_MODEL','BORODUB_WORKER']: os.environ.pop(var,None)
import server
client=TestClient(server.app)
def auth(token): return {'X-Key':token}
admin=auth(server.KEY)

class Flow(unittest.TestCase):
    def test_pdf(self):
        b=io.BytesIO()
        pdf=Canvas(b)
        for i,s in enumerate(['Water freezes at zero degrees.','Ice floats on water.','Heat can melt ice.']):
            pdf.drawString(20,600-20*i,s)
        pdf.save()
        with patch.object(server.worker,'submit'):
            r=client.post('/api?title=Water&mode=3',content=b.getvalue(),headers={**admin,'Content-Type':'application/pdf'})
        self.assertEqual(r.status_code,200,r.text)
        path='/api/'+r.json()
        for alias in ['A','B']:
            self.assertEqual(client.post(path+'/invite',headers=admin,json=dict(alias=alias)).status_code,200)
        data=client.get(path,headers=admin).json()
        self.assertEqual(len(data['cards']),3)
        a,b=data['people']
        student,parent=auth(a['token']),auth(a['parent'])
        self.assertEqual(client.get(path,headers=auth('unknown')).status_code,404)
        self.assertEqual(client.post(path+'/invite',headers=student,json=dict(alias='X')).status_code,403)
        for k in ('game','test'):
            url=path+'/submit/'+k
            body=dict(answers=[v[k][1] for v in data['cards']])
            self.assertEqual(client.post(url,headers=parent,json=body).status_code,403)
            self.assertEqual(client.post(url,headers=student,json=dict(answers=['fake']*3)).status_code,422)
            self.assertEqual(client.post(url,headers=student,json=body).status_code,200)
            self.assertEqual(client.post(url,headers=student,json=body).status_code,409)
        report=client.get(path,headers=parent)
        self.assertNotIn(b['token'],report.text)
        self.assertEqual(len(report.json()['people']),1)
        self.assertEqual(report.json()['marks'],dict(game=3,test=3))
        self.assertNotIn('test',client.get(path,headers=auth(b['token'])).json()['people'][0]['marks'])
        server.film(data['id'],'Усны төлөв',data['cards'])
        self.assertEqual(client.get(path+'/movie',headers=parent).status_code,403)
        video=client.get(path+'/movie',headers=student)
        self.assertEqual(video.status_code,200)
        print(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,duration',server.ROOT/data['id']/'lesson.mp4']).decode())
