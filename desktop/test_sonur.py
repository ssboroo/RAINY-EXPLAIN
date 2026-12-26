import tempfile
import unittest
import wave
from pathlib import Path

from engine import VOICES, DEFAULT_VOICE, RECORD_VOICE
from sonur import LABELS, pack_dir, ready, text_to_sequence, synthesize


class RainyVoices(unittest.TestCase):
    def test_only_rainy_mongolian_voices_remain(self):
        self.assertEqual(VOICES[0], "Rainy · Байгалийн Эмэгтэй (Neural)")
        self.assertEqual(VOICES[1], "Rainy · Байгалийн Эрэгтэй (Neural)")
        self.assertEqual(VOICES[2:8], list(LABELS))
        self.assertEqual(VOICES[RECORD_VOICE], "Өөрийн бичлэг")
        self.assertEqual(DEFAULT_VOICE, 0)
        self.assertEqual(RECORD_VOICE, 8)
        joined = " ".join(VOICES)
        for banned in ("Есүй", "Бат", "VITS", "Чимэгэ", "MMS", "Edge", "Дотоод"):
            self.assertNotIn(banned, joined)

    def test_mongolian_tokens(self):
        sequence = text_to_sequence("Сайн байна уу")
        self.assertGreater(len(sequence), 4)
        self.assertEqual(sequence[-1], text_to_sequence("уу.")[-1])

    def test_fetch_keeps_notice_when_dest_is_voice_dir(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from tools.fetch_sonur import copy_notice
        dest = Path(__file__).resolve().parent / "voice"
        notice = dest / "NOTICE.txt"
        self.assertTrue(notice.is_file())
        self.assertEqual(copy_notice(dest), notice)
        with tempfile.TemporaryDirectory() as tmp:
            copied = copy_notice(tmp)
            self.assertTrue(copied.is_file())
            self.assertEqual(copied.read_text(encoding="utf8"), notice.read_text(encoding="utf8"))

    def test_pack_dir_finds_staged_models(self):
        if not ready(0):
            self.skipTest("Rainy voice pack is not staged")
        folder = pack_dir()
        self.assertTrue((folder / "female1.onnx").is_file())
        self.assertTrue((folder / "female1_vocoderv3.onnx").is_file() or (folder / "female1_vocoder.onnx").is_file())

    def test_offline_synthesis(self):
        if not ready(0):
            self.skipTest("Rainy voice pack is not staged")
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "rainy.wav"
            synthesize("Өнөөдөр сайхан өдөр байна.", 0, dest)
            with wave.open(str(dest)) as wav:
                self.assertEqual(wav.getframerate(), 22050)
                self.assertGreater(wav.getnframes(), 2000)
