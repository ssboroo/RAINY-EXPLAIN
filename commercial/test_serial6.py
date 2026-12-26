import tempfile,unittest,datetime as dt
from unittest.mock import patch
from pathlib import Path
from issuer6 import issue,unlock,deliver,connect
from serial6 import verify,machine_code,end_date

class Orders(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.key=unlock(self.root,'Rainy-TEST-only-123',True)
        self.pub=self.key.public_key().public_bytes_raw()
        self.pc=machine_code(b'device1')
        self.now=int(dt.datetime(2028,1,31,7,tzinfo=dt.timezone.utc).timestamp())
    def create(self,ref='ABC',months=1,paid=True):
        return issue(self.root,self.key,ref,'buyer@example.org',self.pc,months,paid,self.now)
    def test_term(self):
        o=self.create()
        self.assertEqual(o['expires']-self.now,30*86400)
        self.assertEqual(end_date(o['expires'],12)-o['expires'],365*86400)
        self.assertEqual(end_date(self.now,6)-self.now,180*86400)
        verify(o['serial'],self.pub,self.pc,o['expires']-1)
        with self.assertRaises(ValueError):verify(o['serial'],self.pub,self.pc,o['expires'])
    def test_replay(self):
        o=self.create()
        self.assertEqual(o,self.create())
        self.assertEqual(self.create('DEF',6)['expires'],end_date(o['expires'],6))
        with self.assertRaises(ValueError):self.create('ABC',12)
    def test_device(self):
        s=self.create()['serial']
        with self.assertRaises(ValueError):verify(s,self.pub,machine_code(b'device2'),self.now)
        with self.assertRaises(ValueError):verify(s[:20]+('a' if s[20]!='a' else 'b')+s[21:],self.pub,self.pc,self.now)
        with self.assertRaises(ValueError):verify(s,self.pub,self.pc,self.now-600)
    def test_unpaid(self):
        with self.assertRaises(ValueError):self.create(paid=False)
        with self.assertRaises(ValueError):self.create(months=2)
    def test_email(self):
        o=self.create()
        with patch('smtplib.SMTP_SSL') as server:
            client=server.return_value.__enter__.return_value
            client.send_message.return_value={}
            deliver(self.root,o,'smtp.example.org',465,'shop@example.org','placeholder')
            message=client.send_message.call_args.args[0]
            self.assertEqual(str(message['To']),o['email'])
            self.assertEqual(next(message.iter_attachments()).get_payload(decode=True).decode(),o['serial'])
            self.assertTrue(self.create()['sent'])
    def test_repeat(self):
        o=self.create()
        with patch('smtplib.SMTP',side_effect=OSError),self.assertRaises(OSError):
            deliver(self.root,o,'mail.example.org',587,'shop@example.org','test')
        self.assertEqual(self.create(),o)
