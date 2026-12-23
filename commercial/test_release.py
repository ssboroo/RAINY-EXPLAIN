import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import build as b

class Release(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=r=Path(d.name)
        for name in [b.EXE,*b.NOTICES]:
            p=r/'dist'/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(b'fixture')
        for name in ['commercial/EULA.mn.txt','desktop/installer.iss']:
            p=r/name
            p.parent.mkdir(exist_ok=True)
            p.write_bytes((b.ROOT/name).read_bytes())
        (r/'studio.ico').touch()
        (r/'notes').write_text('Source details')
        self.args=[r,'Boroo Boldkhuu','apple.ssboroo@gmail.com','A'*40,r/'notes',True]

    def test_review(self):
        with self.assertRaises(ValueError):
            b.build(*self.args[:-1],False)

    def test_missing_license(self):
        (self.root/'dist/GPL-3.txt').unlink()
        with self.assertRaises(ValueError):
            b.build(*self.args)

    def test_bad_thumbprint(self):
        self.args[3]='bad'
        with self.assertRaises(ValueError):
            b.build(*self.args)

    def simulate(self,*args):
        if args[0]=='ISCC.exe':
            script=args[1]
            self.assertIn('LicenseFile=',script.read_text(encoding='utf-8-sig'))
            d=script.parents[1]/'release'
            d.mkdir()
            (d/b.SETUP).write_bytes(b'installer')

    def test_verify_failure(self):
        def fail(*args):
            self.simulate(*args)
            if args[1]=='verify' and args[-1].name==b.SETUP:
                raise RuntimeError()
        with patch.object(b,'run',side_effect=fail),self.assertRaises(RuntimeError):
            b.build(*self.args)
        self.assertFalse((self.root/'commercial-output').exists())

    def test_package(self):
        with patch.object(b,'run',side_effect=self.simulate) as cmd:
            b.build(*self.args)
        self.assertEqual(cmd.call_count,7)
        out=self.root/'commercial-output'
        self.assertIn('Boroo Boldkhuu',(out/'EULA.txt').read_text(encoding='utf-8-sig'))
        self.assertIn(b.SETUP,(out/'SHA256.txt').read_text())
        self.assertFalse((self.root/'dist/EULA.txt').exists())
