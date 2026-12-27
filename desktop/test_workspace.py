import json
import subprocess
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path
from unittest.mock import patch

from creative_engine import (canvas_frames, local_plan, timeline, export_canvas_html,
                             pull_model, MODEL)
from engine import encoder
from workspace import Session, fresh, read_project
from interchange import projects

LINES = ["Шинэхэн кофе.", "Үнэ 20% буурлаа."]


class Planning(unittest.TestCase):
    def test_missing_installed_model_does_not_contact_ollama(self):
        with patch("creative_engine.runtime.FROZEN",True), \
             patch("creative_engine.runtime.installed_model",return_value=False), \
             patch("creative_engine.http.client.HTTPConnection") as connection:
            plan=local_plan("Кофе",LINES)
            self.assertEqual([s["subtitle"] for s in plan],LINES)
            connection.assert_not_called()

    def test_hide_captions_keeps_storyboard_and_titles(self):
        doc=fresh("Кофе",LINES)
        doc["captions"]=False
        source=projects(doc,[40,60])
        for name in ("HyperFrames/index.html","GiveMotion/index.html"):
            self.assertNotIn("<p>",source[name])
            self.assertIn("20%",source[name])
        self.assertIn(LINES[1],source["Code2Video/storyboard.json"])

    def test_loopback_only(self):
        for url in ["http://127.0.0.1:1@example.org/api/generate", "http://localhost:11434/other",
                    "http://192.168.0.2/api/generate"]:
            with self.assertRaises(ValueError):
                local_plan("Test",LINES,endpoint=url)

    @patch("creative_engine.runtime.installed_model",return_value=False)
    def test_qwen_is_visual_only(self,installed):
        lines=LINES*4
        def mock(path,payload,timeout,port):
            self.assertEqual(payload["model"],MODEL)
            n=payload["format"]["properties"]["scenes"]["maxItems"]
            scene=dict(title="Wrong",subtitle="9999",effect="waves",accent="#83baff")
            return {"response":json.dumps(dict(scenes=[scene]*n))}
        with patch("creative_engine.ollama",side_effect=mock) as client:
            plan=local_plan("Кофе",lines)
        self.assertEqual(client.call_count,2)
        self.assertEqual([s["subtitle"] for s in plan],lines)
        self.assertEqual((plan[0]["effect"],plan[1]["title"]),("waves","20%"))

    def test_pull_never_sends_a_script(self):
        progress=[]
        with patch("creative_engine.runtime.FROZEN",False), \
             patch("creative_engine.runtime.api_ready",return_value=False), \
             patch("creative_engine._ollama_up",return_value=True), \
             patch("creative_engine.http.client.HTTPConnection") as factory:
            conn=factory.return_value
            response=conn.getresponse.return_value
            response.status=200
            response.readline.side_effect=[b'{"completed":2000000,"total":4000000}',b'{"status":"success"}']
            self.assertTrue(pull_model(progress.append,lambda:None))
            self.assertEqual(json.loads(conn.request.call_args.args[2]),dict(model=MODEL,stream=True))
        self.assertEqual(progress,[50])

    def test_external_projects_escape_data(self):
        title='</script><script>alert(1)</script>'
        doc=fresh(title,LINES)
        source=projects(doc,[32,61])
        for name in ["HyperFrames/index.html","GiveMotion/index.html"]:
            self.assertNotIn(title,source[name])
            self.assertIn('&lt;/script&gt;',source[name])
        compile(source["Manim/rainy.py"],"rainy.py","exec")
        self.assertIn("@motion-canvas/ui",source["MotionCanvas/package.json"])
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"storyboard.json"
            path.write_text(source["Code2Video/storyboard.json"],encoding="utf8")
            self.assertEqual([s["subtitle"] for s in read_project(path)["scenes"]],LINES)
            html=export_canvas_html(Path(root)/"story.html",title,LINES)
            self.assertNotIn(title,html.read_text(encoding="utf8"))

    def test_seek_deterministic(self):
        m=timeline("Кофе",LINES,lengths=[12,23],size=(360,640))
        with canvas_frames(m) as frame:
            a=frame(14)
            self.assertNotEqual(a,frame(3))
            self.assertEqual(a,frame(14))

    def test_recordings_and_cached_export(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            doc=fresh("Кофе",LINES)
            from engine import RECORD_VOICE
            doc["voice"]=RECORD_VOICE
            for i,s in enumerate(doc["scenes"]):
                s["record"]=str(root/f"in{i}.wav")
                subprocess.run([encoder(),"-v","error","-f","lavfi","-i",
                                f"sine=440:duration={0.45+i*.51}",s["record"]],check=True)
            session=Session(root)
            with self.assertRaises(ValueError):
                session.validate(doc)
            for s in doc["scenes"]:
                session.permit(s["record"],(".wav",))
            doc=session.validate(doc)
            doc["size"]=[320,320]
            result=session.prepare(doc,True)
            self.assertLess(*result["lengths"])
            with patch("workspace.assemble",side_effect=AssertionError("unexpected second synthesis")):
                session.export(doc,root/"test.zip","zip")
                session.export(doc,root/"test.mp4","mp4")
            with zipfile.ZipFile(root/"test.zip") as archive:
                self.assertEqual(archive.read("dub.wav"),(root/"test.wav").read_bytes())
            with wave.open(str(root/"test.wav")) as audio:
                self.assertEqual(audio.getnframes(),1600*sum(result["lengths"]))
            subprocess.run([encoder(),"-v","error","-i",str(root/"test.mp4"),"-map","0:a",
                            "-map","0:v","-f","null","-"],check=True)
            session.stop.set()
            with self.assertRaises(InterruptedError):
                session.export(doc,root/"stop.mp4","mp4")
            self.assertFalse((root/"stop.mp4").exists())


if __name__=="__main__":
    unittest.main()
