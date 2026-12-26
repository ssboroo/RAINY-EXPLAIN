from pathlib import Path
from tempfile import TemporaryDirectory
import unittest, sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "desktop"))
from trial6 import TRIAL_SECONDS, ensure, read
from licensing6 import access
from serial6 import machine_code
from issuer6 import issue, Ed25519PrivateKey


class Trial(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.device = machine_code(b"trial-pc")
        self.public = b"\x11" * 32
        self.t = 1_800_000_000

    def test_first_launch_starts_one_day_trial(self):
        info = ensure(self.folder, self.device, self.public, self.t)
        self.assertTrue(info["active"])
        self.assertEqual(info["expires"], self.t + TRIAL_SECONDS)
        again = ensure(self.folder, self.device, self.public, self.t + 60)
        self.assertEqual(again["started"], self.t)
        self.assertTrue((self.folder / "trial.json").is_file())
        self.assertTrue((self.folder / "trial.lock").is_file())

    def test_trial_expires_after_one_day(self):
        ensure(self.folder, self.device, self.public, self.t)
        expired = ensure(self.folder, self.device, self.public, self.t + TRIAL_SECONDS)
        self.assertFalse(expired["active"])
        with self.assertRaises(ValueError):
            access(now=self.t + TRIAL_SECONDS, folder=self.folder, public=self.public, device=self.device)

    def test_tamper_and_clock_rollback_are_rejected(self):
        ensure(self.folder, self.device, self.public, self.t)
        path = self.folder / "trial.json"
        path.write_text('{"started":1,"expires":9999999999,"device":"x","seen":1,"mac":"00"}', encoding="utf8")
        (self.folder / "trial.lock").unlink()
        with self.assertRaises(ValueError):
            read(self.folder, self.device, self.public, self.t + 10)
        with self.assertRaises(ValueError):
            ensure(self.folder, self.device, self.public, self.t + 10)
        (self.folder / "trial.json").unlink(missing_ok=True)
        (self.folder / "trial.lock").unlink(missing_ok=True)
        ensure(self.folder, self.device, self.public, self.t)
        with self.assertRaises(ValueError):
            ensure(self.folder, self.device, self.public, self.t - 1000)

    def test_paid_license_outranks_trial(self):
        key = Ed25519PrivateKey.generate()
        seller = self.folder / "seller"
        seller.mkdir()
        order = issue(seller, key, "T-1", "buyer@example.com", self.device, 1, True, self.t)
        access(now=self.t, folder=self.folder, public=key.public_key().public_bytes_raw(), device=self.device)
        info = access(order["serial"], now=self.t, folder=self.folder,
                      public=key.public_key().public_bytes_raw(), device=self.device)
        self.assertEqual(info["kind"], "license")
        self.assertEqual(info["months"], 1)
