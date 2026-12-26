"""Media import, preview, narration and exact 30 fps layer boundaries."""
import io
import json
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from playwright.async_api import async_playwright, expect
from creative_engine import browser_path
from engine import encoder
from media_assets import LAYERS, layer_settings, still, composite
from narration import spoken
from workspace import AUDIO, Session, fresh, mount, normalize, read_project

SVG='<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><circle cx="20" cy="20" r="19" fill="red"/></svg>'


def ffmpeg(*args):
    return subprocess.check_output([encoder(),"-v","error","-nostdin",*map(str,args)])


class Media(unittest.TestCase):
    def test_settings_and_speech(self):
        doc=fresh("Кофе",["RAINY 20%."])
        doc.update(pitch=-2,pause=15,profile="warm")
        doc["scenes"][0].update(symbol="gift",anchor=5,scale=17,opacity=60,speaker=0,readAs="Рэйни хорин хувь.")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.rainy"
            path.write_text(json.dumps(doc),encoding="utf8")
            self.assertEqual(read_project(path),normalize(doc))
        with self.assertRaises(ValueError):
            layer_settings(dict(asset="remote.mp4",symbol="gift"))
        with self.assertRaises(ValueError):
            layer_settings(dict(scale=400))
        self.assertIn("арван хоёрдугаар сарын",spoken("2026-12-23"))
        self.assertIn("ес найм долоо зургаа",spoken("Утас 9876-5432"))
        self.assertEqual(spoken("PNG SVG MP4"),"пи эн жи эс ви жи эм пи дөрөв")

    def test_layers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            session=Session(root)
            logo=root/"logo.svg"
            logo.write_text(SVG,encoding="utf8")
            with self.assertRaises(ValueError):
                session.visual(str(logo))
            session.permit(logo,LAYERS)
            self.assertTrue(session.visual(str(logo)).startswith("data:image/png"))
            with Image.open(io.BytesIO(still(logo))) as mask:
                self.assertEqual(mask.getpixel((0,0))[-1],0)
                mask.save(root/"logo.png")
            with Image.open(io.BytesIO(still(root/"logo.png"))) as png:
                self.assertEqual(png.getpixel((0,0))[-1],0)
            bad=root/"unsafe.svg"
            bad.write_text(SVG.replace("<circle",'<image href="https://invalid.test/"/><circle'),encoding="utf8")
            with self.assertRaises(ValueError):
                still(bad)
            movie=root/"clip.mp4"
            ffmpeg("-f","lavfi","-i","color=blue:s=80x80:r=30:d=0.2",movie)
            session.permit(movie,LAYERS)
            self.assertTrue(session.visual(str(movie)).startswith("clips/"))
            base=root/"base.mp4"
            ffmpeg("-f","lavfi","-i","color=black:s=160x90:r=30:d=1","-f","lavfi","-i","sine=440:duration=1",base)
            base.with_suffix(".srt").write_bytes(b"subtitle")
            base.with_suffix(".wav").write_bytes(b"voice")
            out=root/"out.mp4"
            composite(base,out,[dict(asset=str(p),anchor=4,scale=50) for p in [logo,movie]]+[{}],
                      [10,10,10],(160,90),session.check)
            pixels=ffmpeg("-i",out,"-pix_fmt","rgb24","-f","rawvideo","-")
            frame_bytes=160*90*3
            self.assertEqual(len(pixels),30*frame_bytes)
            center=(45*160+80)*3
            samples=[tuple(pixels[p:p+3]) for p in range(center,len(pixels),frame_bytes)]
            for i,(r,g,b) in enumerate(samples):
                self.assertTrue((r>190 and b<40) if i<10 else (b>190 and r<40) if i<20 else max(r,g,b)<40,(i,samples))

    def test_cached_voice(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            rec=root/"tone.wav"
            ffmpeg("-f","lavfi","-i","sine=440:duration=0.5",rec)
            session=Session(root)
            session.permit(rec,AUDIO)
            doc=fresh("Яриа",["Тест 1."])
            doc.update(profile="clear",pitch=1,pause=15)
            from engine import RECORD_VOICE
            doc["scenes"][0].update(speaker=RECORD_VOICE,record=str(rec))
            doc=session.validate(doc)
            session.preview_voice(doc,0)
            with wave.open(str(session.sample)) as w:
                count=w.getnframes()
                content=w.readframes(count)
            with patch("workspace.audio",side_effect=AssertionError("resynthesized")):
                folder,lengths=session.prepare(doc,False)
            self.assertEqual(lengths,[(count+1599)//1600+15])
            with wave.open(str(folder/"dub.wav")) as w:
                self.assertEqual(w.readframes(count),content)


class Controls(unittest.IsolatedAsyncioTestCase):
    async def test_shortcuts_import_and_listen(self):
        with tempfile.TemporaryDirectory() as tmp, patch("creative_engine.engine_status",return_value={}):
            session=Session(tmp)
            movie=Path(tmp)/"Өглөө.mp4"
            ffmpeg("-f","lavfi","-i","color=blue:s=80x80:r=30:d=0.3",movie)
            rec=Path(tmp)/"sample.wav"
            ffmpeg("-f","lavfi","-i","sine=440:duration=1",rec)
            async with async_playwright() as pw:
                browser=await pw.chromium.launch(executable_path=browser_path(),args=["--disable-gpu"])
                ctx=await browser.new_context(viewport={"width":1366,"height":768})
                page=await ctx.new_page()
                errors=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                await mount(ctx,page,session)
                await page.click("#add")
                await page.wait_for_selector("#scenes .card")
                await page.click("#add")
                await page.click("#add")
                await expect(page.locator("#scenes .card")).to_have_count(3)
                await page.locator("#scenes .card").first.click()
                await expect(page.locator("#sceneTag")).to_have_text("Үзэгдэл 01")
                await page.keyboard.press("F1")
                await expect(page.locator("#bindings .row")).to_have_count(22)
                await page.keyboard.press("Escape")
                with patch.object(session,"dialog",side_effect=[str(movie),str(rec)]):
                    await page.keyboard.press("Control+i")
                    await expect(page.locator("#layerName")).to_have_text(movie.name,timeout=15000)
                    await page.click("#chooseSymbol")
                    await expect(page.locator("#symbols button")).to_have_count(25)
                    await page.click("#symbols button:first-child")
                    await page.click("#anchors button:nth-child(5)")
                    await page.click("#record")
                    await expect(page.locator("#files")).to_contain_text(rec.name)
                await page.keyboard.press("Control+Enter")
                await expect(page.locator("#sampleInfo")).to_be_visible(timeout=15000)
                await page.keyboard.press("Shift+ArrowRight")
                await expect(page.locator("#sceneTag")).to_have_text("Үзэгдэл 02")
                await page.locator("body").dispatch_event("keydown",{"code":"KeyD","key":"б","ctrlKey":True})
                await expect(page.locator("#sceneTag")).to_have_text("Үзэгдэл 03")
                await page.fill("#line","Шинэ")
                await page.keyboard.press("Space")
                await expect(page.locator("#line")).to_have_value("Шинэ ")
                self.assertEqual(errors,[])
                await browser.close()
