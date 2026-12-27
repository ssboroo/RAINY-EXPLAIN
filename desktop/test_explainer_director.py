import unittest
from unittest.mock import patch
from pathlib import Path
import json
import explainer_video as ev
import explainer_director as d

@unittest.skipUnless(ev.ready(),"Pinned runtime is installed during Windows build")
class SkillDirector(unittest.TestCase):
    def test_full_skill_and_reference_stages(self):
        root,text,sections=d.skill_source()
        self.assertEqual(set(sections),set(range(1,6)))
        for stage in range(1,6):
            self.assertTrue(d.guidance(stage))
        self.assertIn("Mandatory Dual-Aspect Readcheck",text)
        self.assertEqual(len(d.fingerprint()),64)

    def test_skill_system_schema_and_cyrillic_romanized(self):
        def fake(stage,prompt,schema,check,**kw):
            props=schema["properties"]
            return {k:v["enum"][0] for k,v in props.items()}
        with patch.object(d,"require"),patch.object(d,"decide",side_effect=fake):
            for topic in ("Нарны аймаг","narny aimag 9:16"):
                doc=d.create_project(topic,"Дэлхий нарыг тойрон эргэдэг. Нар бол од.",lambda:None)
                self.assertEqual(ev.styles()[doc["template"]]["station"],"06-science-3d")
                self.assertEqual([s["subtitle"] for s in doc["scenes"]],["Дэлхий нарыг тойрон эргэдэг.","Нар бол од."])
                self.assertTrue(all(s["explainerShot"]["subject"]=="planet" for s in doc["scenes"]))
                if "9:16" in topic:self.assertEqual(doc["size"],[1080,1920])

    def test_known_prompt_only_grounded_and_invalid_shot_rejected(self):
        from explainer_lessons import fact_cards
        with patch.object(d,"decide",return_value={"hook":1}):
            script=d.narrate("Нарны аймаг","explainer:kurzgesagt-cosmos",lambda:None)
        self.assertEqual(set(script),set(fact_cards("Нарны аймаг")))
        with self.assertRaises(ValueError):d.validate_shot({"subject":"javascript:alert(1)"})

    def test_model_is_only_video_director(self):
        with patch.object(d,"require"),patch.object(d.rt,"infer",return_value={"style":"x"}) as infer:
            d.decide(1,"A topic",d.enum_schema("style",["x"]),lambda:None)
        self.assertIn("only the installed Explainer Video skill",infer.call_args.kwargs["system_prompt"])
        self.assertIn("SKILL STAGE 1",infer.call_args.args[0])

    def test_strict_runtime_rejects_general_chat(self):
        import local_runtime as rt
        with patch.object(rt,"STRICT_VIDEO",True):
            with self.assertRaisesRegex(ValueError,"Explainer Video"):
                rt.infer("A generic request",{},lambda:None)

if __name__=="__main__":unittest.main()
