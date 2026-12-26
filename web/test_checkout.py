"""Website-only checks. No provider requests, message delivery or real keys."""
import os, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from web import checkout as c

class Website(unittest.TestCase):
    def setUp(self):
        temp=self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(c,'ROOT',Path(temp)))
        self.enterContext(patch.dict(os.environ,WEB_CHECKOUT_ENABLED='true',
            WEB_LICENSE_ORIGIN='https://example.org',WEB_SMTP_PASSWORD='local-test',
            WEB_SMTP_HOST='localhost',WEB_SMTP_PORT='465'))
        c.setup()
        self.client=TestClient(c.app)
        self.addCleanup(self.client.close)
        self.req=dict(email='hello@example.org',device='PC6-'+'A'*26+'-AAAAAA',
                      claim='a'*64,months=6,amount=195000)
        self.api=self.enterContext(patch.object(c,'upstream'))
        self.api.return_value={'url':'https://pay.wire.mn/c/example'}
    def order(self,**changes):
        return self.client.post('/api/checkout/start',json={**self.req,**changes})
    def status(self):
        return self.client.post('/api/checkout/status',json={'claim':self.req['claim']}).json()
    def test_unavailable(self):
        with patch.dict(os.environ,WEB_SMTP_PASSWORD=''):
            self.assertFalse(self.client.get('/api/checkout/plans').json()['available'])
            self.assertEqual(self.order().status_code,503)
        self.api.assert_not_called()
    def test_invalid(self):
        for args in ({'amount':39},{'device':'invalid'},{'email':'no'},{'email':'a@example.org\nBcc: b@example.org'}):
            self.assertIn(self.order(**args).status_code,[400,409,422])
        self.api.assert_not_called()
        self.api.return_value={'url':'https://pay.wire.mn.invalid/example'}
        self.assertEqual(self.order().status_code,502)
    def test_delivery(self):
        self.assertEqual(self.order().status_code,200)
        self.assertEqual(self.order().status_code,200)
        self.assertEqual(self.order(email='two@example.org').status_code,409)
        self.api.assert_called_once()
        self.assertNotIn('email',self.api.call_args.args[1])
        self.assertNotEqual(self.req['claim'],self.api.call_args.args[1]['claim'])
        token=c.digest(self.req['claim'])
        with patch.object(c.smtplib,'SMTP_SSL') as smtp:
            for state in ('pending','paid'):
                self.api.return_value={'state':state}
                c.process(c.fetch(token))
                self.assertEqual(self.status()['state'],state)
            smtp.assert_not_called()
            self.api.return_value={'state':'active','serial':'RE6-'+'x'*146}
            server=smtp.return_value.__enter__.return_value
            server.send_message.side_effect=[OSError('offline'),{}]
            with self.assertRaises(OSError):c.process(c.fetch(token))
            self.assertEqual(self.status()['state'],'sending')
            c.process(c.fetch(token))
            self.assertEqual(self.status()['state'],'sent')
            self.assertEqual(set(self.status()),{'reference','state'})
            self.assertIsNone(c.fetch(token)['buyer'])
            mail=server.send_message.call_args.args[0]
            self.assertEqual(mail['To'],self.req['email'])
            self.assertEqual(mail['From'],'business@rainy.studio')
            self.assertIn('@boroobro',mail.get_body().get_content())
            self.assertEqual(next(mail.iter_attachments()).get_filename(),'Rainy-Explain.rainylic')
    def test_same_prices_only(self):
        for amount,expected in [(351000,True),(269999,False)]:
            self.api.return_value={'prices':{'1':39000,'6':195000,'12':amount}}
            self.assertEqual(self.client.get('/api/checkout/plans').json()['available'],expected)

