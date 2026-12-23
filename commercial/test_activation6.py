from pathlib import Path
from tempfile import TemporaryDirectory
import unittest,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'desktop'))
from licensing6 import check
from serial6 import machine_code
from issuer6 import issue,Ed25519PrivateKey

class Activation(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory();self.addCleanup(d.cleanup)
        root=Path(d.name)
        key=Ed25519PrivateKey.generate()
        self.device=machine_code(b'A')
        self.opts=dict(folder=root/'customer',public=key.public_key().public_bytes_raw(),device=self.device)
        self.t=1790000000
        self.orders=[issue(root,key,str(100+i),'buyer@example.com',self.device,m,True,self.t) for i,m in enumerate((1,6,12))]
    def test_activate(self):
        with self.assertRaises(ValueError):check(now=self.t,**self.opts)
        o=self.orders[0]
        check(o['serial'],now=self.t,**self.opts)
        self.assertEqual(check(now=self.t+900,**self.opts)['months'],1)
        with self.assertRaises(ValueError):check(now=self.t,**self.opts)
        with self.assertRaises(ValueError):check(now=o['expires'],**self.opts)
    def test_renew(self):
        for o in self.orders:check(o['serial'],now=self.t,**self.opts)
        with self.assertRaises(ValueError):check(self.orders[0]['serial'],now=self.t,**self.opts)
        self.assertEqual(check(now=self.t,**self.opts)['months'],12)
    def test_copy(self):
        check(self.orders[0]['serial'],now=self.t,**self.opts)
        self.opts['device']=machine_code(b'B')
        with self.assertRaises(ValueError):check(now=self.t,**self.opts)
