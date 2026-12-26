import tempfile,unittest,wave
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from playwright.async_api import async_playwright,expect
import objects3d,pro
from workspace import fresh,normalize,read_project,Session,mount
from creative_engine import browser_path
from media_assets import composite
from test_media import ffmpeg


class StudioPro(unittest.TestCase):
    def test_geometry(self):
        for kind in 'vase urn tower lamp tree rocket wheel column block stairs'.split():
            variants={repr(objects3d.validate(pro.build(kind,n))) for n in range(1,101)}
            self.assertEqual(len(variants),100,kind)

    def test_recovery(self):
        with tempfile.TemporaryDirectory() as d,patch('pro.home',return_value=Path(d)):
            doc=normalize(fresh('Тест',['Бичлэг.']))
            doc['scenes'][0].update(gain=71,cue=370,endAnchor=8)
            for i in range(12):pro.backup(doc)
            self.assertEqual(len(pro.drafts()),10)
            self.assertEqual(read_project(pro.drafts()[0]),doc)
            with self.assertRaises(ValueError):pro.settings(dict(endAnchor=15))

    def test_sound(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.wav'
            for cue in range(1,501,49):
                with wave.open(str(p),'wb') as w:
                    w.setparams((1,2,48000,0,'NONE',''))
                    w.writeframes(bytes(9600))
                pro.mix(p,110,cue)
                with wave.open(str(p),'rb') as w:
                    self.assertEqual(w.getnframes(),4800)
                    self.assertTrue(any(w.readframes(4800)))

    def test_motion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            logo=root/'logo.png'
            Image.new('RGB',(40,40),'red').save(logo)
            base=root/'base.mp4'
            ffmpeg('-f','lavfi','-i','color=black:s=160x90:r=30:d=1','-f','lavfi','-i','sine=440:duration=1',base)
            for ext in ('.wav','.srt'):base.with_suffix(ext).write_bytes(b'file')
            out=root/'out.mp4'
            s=dict(asset=str(logo),scale=30,anchor=3,endAnchor=5,ease=4,underlays=[dict(symbol='gift',anchor=1)],accent='#00ff00')
            composite(base,out,[s],[30],(160,90),lambda:None)
            pixels=ffmpeg('-i',out,'-pix_fmt','rgb24','-f','rawvideo','-')
            self.assertEqual(len(pixels),160*90*30*3)
            for frame,x in [(0,15),(15,80),(29,144)]:
                self.assertGreater(pixels[((frame*90+45)*160+x)*3],180)


class StudioUI(unittest.IsolatedAsyncioTestCase):
    async def test_tools(self):
        with tempfile.TemporaryDirectory() as tmp,patch('pro.home',return_value=Path(tmp)),patch('creative_engine.engine_status',return_value={}):
            async with async_playwright() as pw:
                browser=await pw.chromium.launch(executable_path=browser_path(),args=['--disable-gpu'])
                ctx=await browser.new_context(viewport={'width':1366,'height':768})
                page=await ctx.new_page()
                page.set_default_timeout(12000)
                await mount(ctx,page,Session(tmp))
                await page.click('#add')
                await page.wait_for_selector('#scenes .card')
                await page.click('#pro')
                await page.click('#proBox nav button:text-is("3D")')
                await page.click('#proBox article button')
                await expect(page.locator('#proBox')).not_to_be_visible()
                self.assertEqual(await page.evaluate('selected().model3d'),'custom')
                await page.click('#pro')
                await page.click('#proBox nav button:text-is("SVG сан")')
                await page.fill('#proBox input[type=search]','mdi/car')
                await page.click('#proBox button[title="mdi/car"]')
                await expect(page.locator("#layerName")).to_contain_text("mdi-car-",timeout=30000)
                await page.evaluate("api('backup',doc)")
                self.assertEqual(len(pro.drafts()),1)
                await browser.close()
