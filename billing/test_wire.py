from unittest.mock import patch
import tempfile,unittest,time,secrets,hmac,json
from pathlib import Path
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from billing import server as s
from serial6 import verify,machine_code,end_date

class Fake:
    def __init__(self):
        self.messages=[];self.orders={}
    def wire(self,path,body=None,idem=None):
        if path=='payment_intents':
            pi='pi_'+idem[:-3]
            self.orders[pi]=dict(**body,id=pi,object='payment_intent',status='requires_payment_method',livemode=True)
            return self.orders[pi]
        if path=='checkout/sessions':
            return dict(payment_intent=body['payment_intent'],url='https://pay.wire.mn/c/cs_test')
        return self.orders[path.split('/')[-1]]
    def telegram(self,method,**body):
        self.messages.append((method,body))
        return True
class Flow(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(s.os.environ,WIRE_SALES_ENABLED="true"))
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.key=Ed25519PrivateKey.generate()
        self.api=Fake()
        self.device=machine_code(b'laptop')
        self.desk=s.store=s.Store(Path(temp.name),self.key,self.api,123,{1:100,6:600,12:1200},'https://example.org','only-test')
        self.client=TestClient(s.app)
        self.addCleanup(self.client.close)
    def test_sales_closed(self):
        s.os.environ.pop("WIRE_SALES_ENABLED")
        req=dict(device=self.device,claim=secrets.token_hex(32),months=1,amount=100)
        self.assertEqual(self.client.post("/v6/start",json=req).status_code,503)
        self.assertFalse(self.api.orders)
        self.assertTrue(self.client.get("/health").json()["ready"])
    def begin(self,m=6):
        self.claim=secrets.token_hex(32)
        req=dict(device=self.device,claim=self.claim,months=m,amount=m*100)
        for i in range(2):
            self.assertEqual(self.client.post('/v6/start',json=req).json()['url'],'https://pay.wire.mn/c/cs_test')
        o=self.desk.find('claim',s.digest(self.claim))
        self.ref=o['id']
        self.pi=self.api.orders[o['intent']]
    def state(self):
        return self.client.post('/v6/status',json={'claim':self.claim}).json()
    def give(self,uid=123):
        self.desk.callback({'from':{'id':uid},'message':{'message_id':7,'chat':{'type':'private','id':123}},'id':'q','data':'grant:'+self.ref})
    def test_paid_admin(self):
        self.begin()
        self.assertEqual(len(self.api.orders),1)
        self.desk.refresh(self.ref)
        self.assertFalse(self.api.messages)
        self.assertIsNone(self.state()['serial'])
        self.pi['status']='succeeded'
        self.desk.refresh(self.ref);self.desk.refresh(self.ref)
        self.assertEqual(len(self.api.messages),1)
        self.assertEqual(self.api.messages[0][1]['chat_id'],123)
        self.give(999)
        self.assertEqual(self.state()['state'],'paid')
        self.give()
        serial=self.state()['serial']
        self.give()
        self.assertEqual(self.state()['serial'],serial)
        pub=self.key.public_key().public_bytes_raw()
        info=verify(serial,pub,self.device)
        self.assertEqual(info['months'],6)
        with self.assertRaises(ValueError):verify(serial,pub,machine_code(b'other'))
        self.begin(12)
        self.pi['status']='succeeded';self.desk.refresh(self.ref);self.give()
        self.assertEqual(verify(self.state()['serial'],pub,self.device)['expires'],end_date(info['expires'],12))
    def test_recheck(self):
        self.begin();self.pi['status']='succeeded'
        self.desk.refresh(self.ref)
        self.pi['status']='processing'
        self.give()
        self.assertIsNone(self.state()['serial'])
    def test_fail_closed(self):
        self.begin()
        self.pi['status']='succeeded'
        for key,value in [('amount',1),('livemode',False),('id','pi_bad'),('currency','EUR'),('metadata',{}),('status','processing')]:
            prev=self.pi[key];self.pi[key]=value;self.desk.refresh(self.ref)
            self.assertEqual(self.state()['state'],'pending')
            self.pi[key]=prev
        self.assertEqual(self.api.messages,[])
    def test_hook(self):
        self.begin()
        body=json.dumps(dict(type='payment_intent.succeeded',data=dict(id=self.pi['id']))).encode()
        for drift,valid,expected in ((0,True,200),(0,False,401),(-600,True,401)):
            stamp=str(int(time.time())+drift)
            sig=hmac.digest(b'only-test',stamp.encode()+b'.'+body,'sha256').hex() if valid else 'bad'
            r=self.client.post('/v6/wire',content=body,headers={'WirePayment-Signature':f't={stamp},v1={sig}'})
            self.assertEqual(r.status_code,expected)
        self.assertEqual(self.state()['state'],'pending')
    def test_quote(self):
        req=dict(device=self.device,claim='0'*64,months=1,amount=1)
        self.assertEqual(self.client.post('/v6/start',json=req).status_code,409)
        self.assertEqual(self.client.post('/v6/status',json=dict(claim='2'*64)).status_code,404)
        self.assertFalse(self.api.orders)
