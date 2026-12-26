import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import explainer_video as ev
import local_runtime as rt

class ExplainerVideo(unittest.TestCase):
    def test_builtin_model_only(self):
        self.assertEqual(rt.MODEL_BYTES,522_640_096)
        with patch.dict("os.environ",{"RAINY_QWEN_GGUF":"C:/other.gguf"}):
            self.assertEqual(rt.selected_model(),rt.GGUF)

    def test_catalog_and_exact_demo_routes(self):
        if not ev.ready():
            self.skipTest("Pinned upstream runtime not yet installed")
        items=ev.styles()
        self.assertEqual(len(items),133)
        self.assertEqual(len({x["station"] for x in items.values()}),8)
        self.assertTrue(all((ev.ROOT/"styles"/x["id"]/"STYLE.md").is_file() for x in items.values()))
        for key,item in items.items():
            with patch.object(rt,"execute") as run:
                ev.run_render(key.removeprefix(ev.PREFIX),Path("out.mp4"),[1080,1920],Path("."),lambda:None)
                args=run.call_args.args[0]
                self.assertIn(item["id"],args)
                self.assertIn("9:16",args)
                self.assertNotIn("--audio",args)

    def test_user_narration_unchanged_and_model_cannot_execute_code(self):
        if not ev.ready():
            self.skipTest("Pinned upstream runtime not yet installed")
        doc=dict(title="Сансар",captions=True,scenes=[dict(title="Нар",subtitle="Нарны гэрэл.",effect="orbit")])
        key="explainer:kurzgesagt-cosmos"
        with patch.object(rt,"installed_model",return_value=True),patch.object(rt,"infer",return_value={"effects":["javascript:bad"]}):
            self.assertEqual(ev.direct(doc,key,lambda:None),["orbit"])
        data=ev.payload(doc,[90],key)
        self.assertEqual(data["scenes"][0]["text"],"Нарны гэрэл.")
        self.assertEqual(data["scenes"][0]["frames"],90)

if __name__=="__main__":
    unittest.main()
