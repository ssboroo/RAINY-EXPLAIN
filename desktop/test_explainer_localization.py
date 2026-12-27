import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import template_mn
import explainer_localization as loc

class LocalizationTests(unittest.TestCase):
    def test_catalog_complete_and_cyrillic(self):
        self.assertEqual(len(template_mn.MONGOLIAN_TITLES),133)
        self.assertEqual(set(template_mn.MONGOLIAN_TAGLINES),set(template_mn.MONGOLIAN_TITLES))
        for name,demo in template_mn.MONGOLIAN_TITLES.values():
            self.assertRegex(name,r"[А-Яа-яӨөҮүЁё]")
            self.assertRegex(demo,r"[А-Яа-яӨөҮүЁё]")

    def test_safe_copy_preserves_source(self):
        item={"id":"kurzgesagt-cosmos","titleEn":"Flat Vector Science Cosmos",
              "demoTitleEn":"A Rainbow in a Crystal","duration":24}
        source='<html lang="en"><head><title>A Rainbow in a Crystal</title></head><script type="module">const text="Can a single crystal make a rainbow?"; const frames=120;</script></html>'
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/"styles"/item["id"]
            (folder/"demo").mkdir(parents=True)
            (folder/"style.json").write_text(json.dumps(item),"utf8")
            (folder/"demo"/"index.html").write_text(source,"utf8")
            path,report=loc.prepare_localized_demo(root,item["id"],root/"work")
            self.assertEqual((folder/"demo"/"index.html").read_text("utf8"),source)
            self.assertIn("const frames=120",path.read_text("utf8"))
            self.assertIn("Ганц талст солонго үүсгэж чадах уу?",path.read_text("utf8"))
            self.assertTrue(report["source_transcript_translated"])
            self.assertFalse(report["all_visible_labels_verified"])

    def test_summary_not_mislabeled_complete(self):
        cues,exact=loc.narration_cues({"id":"satire-punch-explainer","duration":24})
        self.assertFalse(exact)
        self.assertEqual(len(cues),1)
        self.assertRegex(cues[0]["text"],r"[А-Яа-яӨөҮүЁё]")

    def test_new_curated_batch_matches_source_and_has_ordered_timings(self):
        from explainer_video import styles,ROOT
        from template_mn_extra import PASS3_CAPTIONS, PASS4_CAPTIONS, PASS4_UNTIMED, PASS5_UNTIMED, PASS7_CAPTIONS, PASS8_CAPTIONS, PASS8_UNTIMED
        batch={**PASS3_CAPTIONS,**PASS4_CAPTIONS,**PASS4_UNTIMED,**PASS5_UNTIMED,**PASS7_CAPTIONS,**PASS8_CAPTIONS,**PASS8_UNTIMED}
        self.assertGreaterEqual(len(batch),32)
        for style_id,rows in batch.items():
            with self.subTest(style=style_id):
                item=styles()["explainer:"+style_id]
                original=(ROOT/"styles"/style_id/"demo/index.html").read_text("utf8")
                # Some source captions are arrays of separately drawn lines.
                import re
                joined=re.sub(r'["\']\s*,\s*["\']'," ",original)
                previous=0
                for start,end,en,mn in rows:
                    self.assertGreaterEqual(start,previous)
                    self.assertGreater(end,start)
                    self.assertLessEqual(end,float(item["duration"])+.001)
                    if style_id=="polity-year-morph":
                        year,phrase=en.split(" CE   ·   ")
                        self.assertIn(year,original)
                        self.assertIn(phrase,original)
                    elif style_id=="empire-rank-timeline":
                        name,span=en.split("   ")
                        self.assertIn(name,original)
                        self.assertIn(span,original)
                    else:
                        self.assertIn(en,joined)
                    self.assertRegex(mn,r"[А-Яа-яӨөҮүЁё]")
                    previous=end
                _,report=loc.localize_html(original,item)
                self.assertTrue(report["source_transcript_translated"])
                self.assertEqual(report["source_caption_timing_exact"],style_id not in PASS4_UNTIMED and style_id not in PASS5_UNTIMED and style_id not in PASS8_UNTIMED)
                self.assertEqual(len(report["narration"]),len(rows))
                self.assertGreater(report["literal_replacements"],0)
                self.assertFalse(report["all_visible_labels_verified"])

    def test_display_only_is_not_mislabeled_transcript(self):
        from template_mn_extra import DISPLAY_ONLY_CANDIDATES
        from explainer_video import styles,ROOT
        self.assertEqual(len(DISPLAY_ONLY_CANDIDATES),40)
        for style_id,labels in DISPLAY_ONLY_CANDIDATES.items():
            source=(ROOT/"styles"/style_id/"demo/index.html").read_text("utf8")
            item=styles()["explainer:"+style_id]
            localized,report=loc.localize_html(source,item)
            self.assertTrue(report["source_display_only_candidate"])
            self.assertFalse(report["source_transcript_translated"])
            self.assertGreater(len(labels),0)
            self.assertIn("RAINY_MN_DISPLAY",localized)

    def test_custom_vector_type_uses_cyrillic_glyph_fallback(self):
        from explainer_video import styles,ROOT
        for style_id, marker in (("sports-telestrator","const supported=[...text]"),
                                 ("wealth-compounding","if([...text].some(ch=>!glyphs[ch]))")):
            item=styles()["explainer:"+style_id]
            source=(ROOT/"styles"/style_id/"demo/index.html").read_text("utf8")
            localized,_=loc.localize_html(source,item)
            self.assertIn(marker,localized)
            self.assertIn("Arial Black, Arial, sans-serif",localized)
            self.assertNotIn(marker,source)

    def test_dub_uses_local_voice_and_exact_frame_duration(self):
        import wave
        from explainer_video import timed_mongolian_voice
        from engine import OFFLINE_VOICE
        def fake_audio(folder,i,line,voice,*args):
            self.assertEqual(voice,OFFLINE_VOICE)
            target=folder/f"line{i}.wav"
            with wave.open(str(target),"wb") as w:
                w.setparams((2,2,48000,0,"NONE",""))
                w.writeframes(b"\x10\x00\x10\x00"*48000)
            return target
        with tempfile.TemporaryDirectory() as tmp,patch("engine.audio",side_effect=fake_audio):
            root=Path(tmp)
            voice,sub=timed_mongolian_voice({"voice":0,"speed":100},[{"start":.1,"end":.6,"text":"Монгол тайлбар."}],1,root,lambda:None)
            with wave.open(str(voice),"rb") as w:
                self.assertEqual(w.getnframes(),48000)
                self.assertEqual(w.getframerate(),48000)
            self.assertIn("Монгол тайлбар.",sub.read_text("utf-8-sig"))

if __name__=="__main__":unittest.main()

class AuditRegressionTests(unittest.TestCase):
    def test_vector_font_fallbacks_for_cyrillic(self):
        from explainer_video import styles, ROOT
        for style_id in ("macro-cycle-clock","mindset-minimal-ink","rich-vs-broke-cashflow"):
            with self.subTest(style=style_id):
                source=(ROOT/"styles"/style_id/"demo/index.html").read_text("utf8")
                transformed,_=loc.localize_html(source,styles()["explainer:"+style_id])
                self.assertIn('text=window.RAINY_MN_DISPLAY(text);',transformed)
                self.assertIn('Math.max(1,m.actualBoundingBoxAscent||80)',transformed)

    def test_chapter_times_are_source_times(self):
        from explainer_video import ROOT
        original=(ROOT/"styles/clean-vector-explainer/demo/index.html").read_text("utf8")
        self.assertIn("chapters: scenes",original)
        for start,end,en,_ in loc.EXACT_CAPTIONS["clean-vector-explainer"]:
            self.assertRegex(original,r"\["+str(start)+r",\s*"+str(end)+r",")
            self.assertIn(en,original)

    def test_sampled_display_queues(self):
        for style,label in (("api-cost-showdown","Token rates"),("magnates-corkboard","PAYMENT LOG"),("iphone-spatial-reel","PRODUCTION COST"),("clinical-procedure-3d","CESAREAN BIRTH    /    01")):
            self.assertRegex(loc.AUDITED_DISPLAY[style][label],r"[А-Яа-яӨөҮүЁё]")

    def test_display_chapter_lines_are_not_claimed_as_spoken_narration(self):
        from explainer_video import ROOT, styles
        from template_mn_extra import CHAPTER_DISPLAY_CUES
        item=styles()["explainer:billion-dark-cinema"]
        original=(ROOT/"styles/billion-dark-cinema/demo/index.html").read_text("utf8")
        cues,exact=loc.narration_cues(item)
        self.assertFalse(exact)
        self.assertEqual(len(cues),5)
        self.assertEqual(cues[-1]["end"],24)
        self.assertTrue(all(en in original for _,_,en,_ in CHAPTER_DISPLAY_CUES[item["id"]]))
        _,report=loc.localize_html(original,item)
        self.assertTrue(report["source_chapter_display_timing_exact"])
        self.assertFalse(report["source_transcript_translated"])
