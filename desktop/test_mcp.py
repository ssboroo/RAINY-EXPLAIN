import unittest,sys,tempfile,subprocess,json
from pathlib import Path
from unittest.mock import patch
import rainy_mcp as m
class Local(unittest.TestCase):
    def test_protocol(self):
        req=[dict(jsonrpc='2.0',method=name,id=i,params={}) for i,name in enumerate(('initialize','tools/list','ping'))]
        req.insert(1,dict(jsonrpc='2.0',method='notifications/initialized'))
        res=subprocess.check_output([sys.executable,'-I','-X','utf8',m.__file__],input=''.join(json.dumps(x)+'\n' for x in req).encode())
        rows=list(map(json.loads,res.splitlines()))
        self.assertEqual(len(rows),3)
        self.assertEqual(len(rows[1]['result']['tools']),3)
    def test_job(self):
        import workspace
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'ROOT',Path(tmp)),patch('pro.home',return_value=Path(tmp)):
            self.assertTrue((m.configure()/'ChatGPT/mcp.json').exists())
            with patch.object(m.subprocess,'Popen'):
                job=m.call('rainy_project',dict(title='Улирал',scenes=[dict(text='Өвөл цас орно.',vectors=[dict(points=[[50,45],[50,90],[100,80]],dx=240,dy=30,color='#ffcccc')]),dict(text='Бөмбөг.',parts=[['sphere','gold',0,0,0,1,1,1]])]))['job']
            m.render_job(job)
            status=m.call('rainy_status',dict(job=job))
            self.assertEqual(status['state'],'done',status)
            doc=workspace.read_project(Path(status['project']))
            self.assertEqual(doc['scenes'][0]['vectors'][0]['dx'],240)
            self.assertTrue(doc['scenes'][0]['aiArt'])
            self.assertEqual(doc['scenes'][1]['model3d'],'custom')
    def test_reject_paths(self):
        with self.assertRaises(ValueError):m.vectors([dict(points=[[0,0]]*3,color='#ffffff',dx=float('nan'),dy=0)])
        with self.assertRaises(ValueError):m.folder('../secret')
        with self.assertRaises(ValueError):m.validate(dict(title='title',scenes=[dict(text='hey',picture='secret')]))
