import unittest
from unittest.mock import patch
from test_flow import admin, auth, client, server

class ClassroomGames(unittest.TestCase):
    def setUp(self):
        with patch.object(server.worker,'submit'):
            self.lid=client.post('/api?title=Games&mode=0',headers=admin,content='3+5, 7×2, 5−1').json()
        with server.closing(server.db()) as c:
            c.execute("UPDATE lesson SET state='failed' WHERE id=?",(self.lid,))
        self.path='/api/'+self.lid
        for name in ('Нар','Сар'):
            client.post(self.path+'/invite',headers=admin,json={'alias':name}).raise_for_status()
        self.cards,self.people=map(self.lesson(admin).get,('cards','people'))
        self.a,self.b=[auth(p['token']) for p in self.people]
        self.parent=auth(self.people[0]['parent'])

    def lesson(self,key):
        return client.get(self.path,headers=key).json()

    def move(self,key,rid,i,option=1):
        return client.post(self.path+'/move',headers=key,json=dict(round_id=rid,idx=i,answer=self.cards[i]['game'][option]))

    def test_resume_and_grade(self):
        self.assertEqual(client.get(self.path+'/puzzle/0',headers=self.a).status_code,403)
        for who in [admin,self.parent]:
            self.assertEqual(self.move(who,'solo',0).status_code,403)
        self.assertTrue(self.move(self.a,'solo',0).json())
        self.assertEqual(self.move(self.a,'solo',0).status_code,200)
        self.assertEqual(self.move(self.a,'solo',0,2).status_code,409)
        self.assertEqual(self.lesson(self.a)['checkpoint'],[dict(idx=0,answer='8')])
        self.assertEqual(self.lesson(self.b)['checkpoint'],[])
        self.assertNotIn('checkpoint',self.lesson(self.parent))
        answers=[c['game'][1] for c in self.cards]
        url=self.path+'/submit/game'
        self.assertEqual(client.post(url,headers=self.a,json={'answers':['9',*answers[1:]]}).status_code,409)
        self.assertEqual(client.post(url,headers=self.a,json={'answers':answers}).status_code,200)
        self.assertEqual(client.post(url,headers=self.a,json={'answers':answers}).status_code,409)
        self.assertEqual(self.move(self.a,'solo',1).status_code,409)
        self.assertEqual(self.lesson(self.a)['marks'],dict(game=3))
        self.assertEqual(client.get(self.path+'/puzzle/1',headers=self.a).content[:2],b'\xff\xd8')
        self.assertNotIn('practice',self.lesson(self.parent)['cards'][0])
        self.assertNotIn('practice',self.lesson(self.b)['cards'][0])

    def test_live_race(self):
        path=self.path+'/race'
        start=lambda h:client.post(path,headers=h,json={'seconds':60})
        outsider=auth(client.post('/api/staff',headers=admin,json=dict(alias='Бусад')).json())
        for h in (self.a,self.parent,outsider):
            self.assertEqual(start(h).status_code,403)
        for h in (self.parent,outsider):
            self.assertEqual(client.get(path,headers=h).status_code,403)
        rid=start(admin).json()
        self.assertEqual(start(admin).status_code,409)
        self.assertEqual(self.move(self.a,rid,2,2).status_code,200)
        self.assertEqual(self.move(self.a,rid,2,1).status_code,409)
        self.assertEqual(self.move(self.b,rid,1,1).status_code,200)
        stats=client.get(path,headers=self.a).json()
        self.assertEqual([p['points'] for p in stats['ranking']],[1,0])
        self.assertEqual(len(stats['moves']),1)
        for p in stats['ranking']:self.assertEqual(set(p),{'alias','points','count'})
        self.assertEqual(self.lesson(self.a)['marks'],{})
        self.assertEqual(self.lesson(self.a)['checkpoint'],[])
        close=path+'/'+rid+'/close'
        self.assertEqual(client.post(close,headers=self.b).status_code,403)
        self.assertEqual(client.post(close,headers=admin).status_code,200)
        self.assertEqual(self.move(self.a,rid,0).status_code,409)
        new=start(admin).json()
        self.assertNotEqual(rid,new)
        self.assertEqual(client.get(path,headers=self.b).json()['ranking'],[])
        self.assertEqual(self.move(self.a,rid,0).status_code,409)
        with patch('server.time.time',return_value=9999999999):
            self.assertEqual(self.move(self.a,new,0).status_code,409)
        client.post(self.path+'/remove',headers=admin).raise_for_status()
        with server.closing(server.db()) as c:
            for table in ('races','moves'):
                self.assertIsNone(c.execute('SELECT 1 FROM '+table+' WHERE lid=?',(self.lid,)).fetchone())

    def test_auto_selection(self):
        from subjects import detect_mode
        cases=[('Бодлого','1+2, 4×4, 6−2'),('Монгол хэл',''),('Түүх',''),
               ('Хичээл','book — ном\nwater — ус\ntree — мод'),('ЭЕШ',''),('Усны эргэлт','')]
        self.assertEqual([detect_mode(*pair) for pair in cases],list(range(6)))
        with patch.object(server.worker,'submit'):
            lid=client.post('/api?title=Words&mode=-1',headers=admin,content=cases[3][1].encode()).json()
        self.assertEqual(client.get('/api/'+lid,headers=admin).json()['mode'],3)
