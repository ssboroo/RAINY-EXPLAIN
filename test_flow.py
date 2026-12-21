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
    def test_native_publication(self):
        from check_ga import sample
        import foundry
        with patch.object(server.worker,'submit'):
            path='/api/'+client.post('/api?title=Lesson&mode=0',content='1+1, 2+2, 3+3',headers=admin).json()
        client.post(path+'/invite',headers=admin,json=dict(alias='Native'))
        member=client.get(path,headers=admin).json()['people'][0]
        student=auth(member['token'])
        url=path+'/creative'
        def read(headers):
            return client.get(url,headers=headers).json()
        def share(revision,visible):
            return client.post(url+'/publish',headers=admin,json=dict(revision=revision,visible=visible))
        self.assertEqual(client.post(url,json={},headers=student).status_code,403)
        self.assertEqual(client.get(url,headers=auth(member['parent'])).status_code,403)
        with patch.object(server,'configured',return_value=True),patch.object(server.creator,'submit') as submit:
            job=client.post(url,json={},headers=admin).json()
            self.assertEqual(client.post(url,json={},headers=admin).status_code,409)
            fn,*args=submit.call_args.args
            with patch.object(foundry,'generate',return_value=dict(**sample.model_dump(),limit=11)):
                fn(*args)
            self.assertEqual(read(student),{'game':None})
            self.assertEqual(share('stale',True).status_code,409)
            self.assertEqual(share(job,True).status_code,200)
            self.assertEqual(read(student)['game']['title'],sample.title)
            self.assertEqual(client.get(url+'/html?revision='+job,headers=student).status_code,403)
            self.assertIn('function play',client.get(url+'/html?revision='+job,headers=admin).json())
            client.post(url,json={},headers=admin)
            fn,*args=submit.call_args.args
            with patch.object(foundry,'generate',side_effect=ValueError):
                fn(*args)
            self.assertEqual(read(admin)['status'],'model_error')
            self.assertEqual(read(student)['game']['title'],sample.title)
            self.assertEqual(share(job,False).status_code,200)
            self.assertEqual(read(student),{'game':None})

    def test_native_solver(self):
        from check_ga import sample
        from foundry import solve,standalone
        self.assertEqual(len(solve(sample)),8)
        with self.assertRaises(ValueError):
            solve(sample.model_copy(update={'actions':sample.actions[:2]}))
        attack='</script><script>alert(1)'
        self.assertNotIn(attack,standalone(dict(**sample.model_dump(),limit=11,extra=attack)))

    def test_studio(self):
        with patch.object(server.worker,'submit') as submit, patch.dict(os.environ,ESPEAK_BIN='test'):
            path='/api/'+client.post('/api?title=Lesson&mode=0',content='1+1, 2+2, 3+3',headers=admin).json()
            lid=path.split('/')[-1]
            with server.closing(server.db()) as c:
                c.execute("UPDATE lesson SET state='ready' WHERE id=?",(lid,))
            client.post(path+'/invite',headers=admin,json=dict(alias='Test'))
            student=auth(client.get(path,headers=admin).json()['people'][0]['token'])
            self.assertEqual(client.get(path+'/frame/0',headers=student).status_code,403)
            self.assertEqual(client.get(path+'/frame/7',headers=admin).status_code,404)
            for style in ['focus','solar','auto','cube']:
                frame=client.get(path+'/frame/1?style='+style,headers=admin)
                self.assertEqual(frame.content[:2],b'\xff\xd8')
            config=[dict(style='solar',speech='Нарны аймаг.'),{},{}]
            for items in [config[:2],[dict(style='unknown'),{},{}]]:
                self.assertEqual(client.post(path+'/voice',headers=admin,json=dict(scenes=items)).status_code,422)
            self.assertEqual(client.post(path+'/voice',headers=admin,json=dict(scenes=config)).status_code,200)
            fn,*args=submit.call_args.args
            def sample(folder,*params):
                folder.mkdir(parents=True)
                self.assertEqual(params[-1][0],config[0])
                for name in ('lesson.srt','lesson.mp4','cues.json'):
                    (folder/name).write_bytes(b'[1,2,3]')
            with patch.object(server,'render',sample):fn(*args)
            self.assertEqual(client.get(path,headers=admin).json()['studio'][0],config[0])
            self.assertNotIn('studio',client.get(path,headers=student).json())

    def test_topic_retries_multiple_sentences(self):
        import json
        from demo import WATER
        from lessons import topic_cards
        fields=['Ууршилт','Үүл үүсэх','Хур тунадас','Урсац']
        def result(lines):
            return {'response':json.dumps(dict(zip(fields,lines)))}
        with patch.dict(os.environ,OLLAMA_MODEL='test'),patch('lessons.httpx.post') as post:
            post.return_value.raise_for_status.return_value.json.side_effect=[
                result([line+' Дахин тайлбарлаж байна.' for line in WATER]),result(WATER)]
            self.assertEqual([c['line'] for c in topic_cards('Усны эргэлт',4)],WATER)
            self.assertEqual(post.call_count,2)

    def test_voice_settings(self):
        with patch.object(server,'voices',return_value=('mn1','mn2')),patch.object(server.worker,'submit'):
            self.assertEqual(client.get('/api/voices',headers=admin).json()['names'],['mn1','mn2'])
            for query in ['speaker=bad','speed=0']:
                self.assertEqual(client.post('/api/preview?'+query,headers=admin).status_code,422)
            path='/api/'+client.post('/api?title=Voice&mode=0&speaker=mn2&speed=95',content='4+5, 7×3, 9−2',headers=admin).json()
            lesson=client.get(path,headers=admin).json()
            with patch.object(server,'render') as render:
                server.film(lesson['id'],'Voice',lesson['cards'])
                self.assertEqual(render.call_args.kwargs,dict(speaker='mn2',speed=95))
            client.post(path+'/invite',headers=admin,json=dict(alias='Student'))
            student=auth(client.get(path,headers=admin).json()['people'][0]['token'])
            self.assertEqual(client.post('/api/preview',headers=student).status_code,403)
            self.assertEqual(client.get('/api/voices',headers=student).status_code,403)
            with patch.dict(os.environ,ESPEAK_BIN='test'):
                self.assertEqual(client.post(path+'/voice',headers=student).status_code,403)
                self.assertEqual(client.post(path+'/voice?speed=90',headers=admin).status_code,200)
                self.assertEqual(client.post(path+'/voice',headers=admin).status_code,409)
                def sample(folder,*args):
                    folder.mkdir(parents=True)
                    (folder/'lesson.mp4').write_bytes(b'video')
                    (folder/'lesson.srt').write_bytes(b'captions')
                    (folder/'cues.json').write_text('[1,2,3]')
                with patch.object(server,'render',sample):
                    server.replace_voice(lesson['id'],'Voice',[],None,90)
                self.assertEqual(client.get(path+'/movie',headers=student).content,b'video')
                self.assertEqual(client.get(path+'/subtitles',headers=student).content,b'captions')
                self.assertEqual(client.post(path+'/voice',headers=admin).status_code,200)
                with patch.object(server,'render',side_effect=ValueError),self.assertLogs(level='ERROR'):
                    server.replace_voice(lesson['id'],'Voice',[],None,100)
                saved=client.get(path,headers=admin).json()
                self.assertEqual((saved['voice_failed'],saved['speed']),(1,90))
                self.assertEqual(client.get(path+'/movie',headers=student).content,b'video')
        if os.getenv('ESPEAK_BIN'):
            sample=client.post('/api/preview?speed=95',headers=admin)
            self.assertEqual(sample.content[:4],b'RIFF')

    def test_assessment(self):
        with patch.object(server.worker,'submit'):
            path='/api/'+client.post('/api?title=Math&mode=0',content='4+5, 7×3, 9−2',headers=admin).json()
        lesson=client.get(path,headers=admin).json()
        body=dict(cards=lesson['cards'],revision=lesson['revision'])
        card=body['cards'][0]
        original=card['line']
        card['line']='ignored'
        card['task']='Тооцоогоо тайлбарла.'
        card['game']=['5 + 6 = ?', '11','10','10']
        def save(headers=admin):
            return client.post(path+'/assessment',json=body,headers=headers).status_code
        self.assertEqual(save(),422)
        card['game'][-1]='12'
        self.assertEqual(save(),200)
        self.assertEqual(save(),409)
        saved=client.get(path,headers=admin).json()
        self.assertEqual(saved['cards'][0]['line'],original)
        body['revision']=saved['revision']
        client.post(path+'/invite',headers=admin,json=dict(alias='A'))
        self.assertEqual(save(),409)
        student=auth(client.get(path,headers=admin).json()['people'][0]['token'])
        self.assertEqual(save(student),403)
        data=client.get(path,headers=student).json()
        self.assertNotIn('revision',data)
        self.assertEqual(data['cards'][0]['task'],card['task'])
        answers=[c['game'][1] for c in saved['cards']]
        self.assertEqual(answers[0],'11')
        self.assertEqual(client.post(path+'/submit/game',headers=student,json=dict(answers=answers)).status_code,200)
        self.assertEqual(client.get(path,headers=student).json()['marks']['game'],3)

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
        self.assertIn('-->',client.get(path+'/subtitles',headers=student).text)
        self.assertEqual(client.get(path+'/subtitles',headers=parent).status_code,403)
        print(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,duration',server.ROOT/data['id']/'lesson.mp4']).decode())

    def test_teachers(self):
        key=client.post('/api/staff',headers=admin,json={'alias':'8Б'}).json()
        staff=auth(key)
        with patch.object(server.worker,'submit'):
            lid=client.post('/api?mode=0&title=Math',headers=staff,content='4+5, 7×3, 9−2'.encode()).json()
        path='/api/'+lid
        self.assertEqual(client.get(path,headers=admin).status_code,403)
        self.assertEqual(client.get(path+'/movie',headers=admin).status_code,403)
        self.assertEqual(client.post(path+'/invite',headers=admin,json={'alias':'A'}).status_code,403)
        client.post(path+'/invite',headers=staff,json={'alias':'A'})
        lesson=client.get(path,headers=staff).json()
        self.assertEqual([a['game'][1] for a in lesson['cards']],['9','21','7'])
        p=lesson['people'][0]
        student=auth(p['token'])
        self.assertEqual(client.post(path+'/work',headers=student,json={'answers':['a','b','c']}).status_code,200)
        self.assertEqual(client.post(path+'/work',headers=student,json={'answers':['a','b','c']}).status_code,409)
        self.assertEqual(client.post(path+'/review',headers=staff,json={'alias':'A','feedback':'Сайн'}).status_code,200)
        self.assertEqual(client.get(path,headers=auth(p['parent'])).json()['work']['feedback'],'Сайн')
        client.post(path+'/rotate',headers=staff,json={'alias':'A'})
        self.assertEqual(client.get(path,headers=student).status_code,404)
        self.assertEqual(client.get(path,headers=staff).json()['people'][0]['work']['feedback'],'Сайн')
        with server.db() as c:c.execute("UPDATE lesson SET state='failed' WHERE id=?",(lid,))
        self.assertEqual(client.post(path+'/remove',headers=staff).status_code,200)
        self.assertEqual(client.get(path,headers=staff).status_code,404)
        tid=client.get('/api',headers=admin).json()['staff'][-1]['id']
        client.post('/api/staff/'+tid,headers=admin)
        self.assertEqual(client.get('/api',headers=staff).status_code,404)

    def test_billing(self):
        key=client.post('/api/staff',headers=admin,json={'alias':'Багш'}).json()
        staff=auth(key)
        with patch.dict(os.environ,QPAY_ENABLED='1',QPAY_CODE='demo',PUBLIC_URL='https://example.org'),patch('billing.request') as gateway:
            self.assertEqual(client.post('/api?title=A&mode=2',headers=staff,content=b'abc').status_code,402)
            gateway.return_value={'invoice_id':'test','qr_image':'mock'}
            self.assertEqual(client.post('/api/billing/start',headers=staff).json(),'mock')
            ref=gateway.call_args.args[1]['sender_invoice_no']
            for amount,expected in [(1,False),(29900,True)]:
                gateway.return_value={'rows':[dict(payment_status='PAID',payment_currency='MNT',payment_amount=amount)]}
                self.assertIs(client.post('/api/billing/check',headers=staff).json(),expected)
            expires=client.get('/api',headers=staff).json()['expires']
            self.assertGreater(expires,0)
            self.assertTrue(client.post('/payment/'+ref).json())
            self.assertEqual(client.get('/api',headers=staff).json()['expires'],expires)

    def test_vocabulary(self):
        cards=server.generate('apple — алим\nwater — ус\ntree — мод',3)
        self.assertEqual(cards[1]['game'][1],'water')
        self.assertEqual(cards[1]['test'][1],'ус')

    def test_unified_class(self):
        with patch.object(server.worker,'submit'):
            paths=['/api/'+client.post('/api?mode=0&title='+title,headers=admin,content=b'4+5, 7+3, 9-2').json()
                   for title in ('One','Two','Three')]
        a,b,c=paths
        for path in [a,c]:
            client.post(path+'/invite',headers=admin,json={'alias':'A'})
        first=client.get(a,headers=admin).json()['people'][0]
        stud,parent=auth(first['token']),auth(first['parent'])
        self.assertEqual(client.get(c,headers=stud).status_code,404)
        src={'source':a.split('/')[-1]}
        self.assertEqual(client.post(c+'/enroll',headers=admin,json=src).status_code,409)
        self.assertEqual(client.post(b+'/enroll',headers=admin,json=src).json(),1)
        self.assertEqual(client.post(b+'/enroll',headers=admin,json=src).json(),0)
        for h in [stud,parent]:
            self.assertEqual(len(client.get('/api',headers=h).json()['lessons']),2)
        self.assertEqual(client.post(b+'/submit/test',headers=stud,json={'answers':['5','3','2']}).status_code,200)
        self.assertEqual(client.get(a,headers=parent).json()['marks'],{})
        self.assertEqual(client.get(b,headers=parent).json()['marks']['test'],3)
        self.assertEqual(client.post(a+'/rotate',headers=admin,json={'alias':'A'}).status_code,200)
        self.assertEqual(client.get(b,headers=parent).status_code,404)
        new=client.get(a,headers=admin).json()['people'][0]
        self.assertEqual(client.get(b,headers=auth(new['parent'])).json()['marks']['test'],3)

    def test_draft_review(self):
        response=client.post('/api/draft',params={'title':'Усны эргэлт','mode':4},headers=admin)
        self.assertEqual(len(response.json()['lines']),4)
        self.assertEqual(response.json()['source'],'library')
        with patch('server.generate',return_value=[{'line':'Нэг санаа дахин давтагдаж байна.'}]*3):
            self.assertTrue(client.post('/api/draft?mode=1&title=Other',headers=admin).json()['warning'])
        self.assertEqual(client.post('/api?mode=1&title=Test&topic=true',headers=admin).status_code,422)
