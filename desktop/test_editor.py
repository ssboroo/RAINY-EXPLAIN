"""Use the actual Chromium editor and Python bridge without opening file dialogs."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from playwright.async_api import async_playwright, expect
from creative_engine import browser_path
from workspace import Session, mount
from director import MODES
from explainer_video import styles
from template_mn import localized_demo_title

# Legacy renderers remain available for existing editable projects; the new
# automatic workflow and default export must use the single Explainer director.
KINDS=("explainer-video","explainer-demo",*MODES,"motion-canvas","manim","code2video","hyperframes","givemotion")

def skill_decision(stage,prompt,schema,check,**kwargs):
    check()
    fields=schema["properties"]
    result={key:value["enum"][0] for key,value in fields.items()}
    if "subject" in fields:
        result["effect"]="orbit"
        result["camera"]="orbit"
        result["world"]="dark"
        result["foley"]="none"
    return result


class Editor(unittest.IsolatedAsyncioTestCase):
    async def test_new_project_and_direct_exports(self):
        status={key:True for key in (*KINDS,"bundled_qwen","local_qwen")}
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(tmp)
            async with async_playwright() as pw:
                browser=await pw.chromium.launch(executable_path=browser_path(),args=["--disable-gpu"])
                context=await browser.new_context(viewport={"width":1440,"height":900})
                page=await context.new_page()
                page.on("dialog",lambda dialog:dialog.accept())
                with patch("creative_engine.engine_status",return_value=status), \
                     patch("explainer_director.require"), \
                     patch("explainer_director.decide",side_effect=skill_decision) as decide, \
                     patch.object(session,"destination",return_value=Path(tmp)/"export.mp4") as destination, \
                     patch.object(session,"preview",return_value="clips/test.webm") as preview, \
                     patch.object(session,"export",return_value="export.mp4") as export:
                    await mount(context,page,session)
                    await page.wait_for_selector("#engines button",state="attached")
                    await expect(page.locator("#title")).to_have_value("Шинэ төсөл")
                    await expect(page.locator("#emptyStart")).to_be_visible()
                    await expect(page.locator(".logo img")).to_have_attribute("src","logo.svg")
                    self.assertEqual(await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--mint').trim()"),"#D5F542")
                    self.assertGreater(await page.locator("#monitor").evaluate("e=>e.clientWidth"),await page.locator("#source").evaluate("e=>e.clientWidth"))
                    self.assertGreater(await page.locator("#timeline").evaluate("e=>e.getBoundingClientRect().top"),await page.locator("#monitor").evaluate("e=>e.getBoundingClientRect().top"))
                    self.assertEqual(await page.evaluate("doc.scenes.length"),0)
                    await page.click('[data-tab="templates"]')
                    await expect(page.locator("#templateGrid .templateCard")).to_have_count(133)
                    await expect(page.locator("#templateGrid .templatePreview img")).to_have_count(133)
                    template="explainer:kurzgesagt-cosmos"
                    await page.click(f'[data-template="{template}"]')
                    self.assertEqual(await page.evaluate("doc.template"),template)
                    self.assertEqual(await page.input_value("#title"),localized_demo_title(styles()[template])[:80])
                    await page.click("#export")
                    await expect(page.locator("#type")).to_have_value("explainer-demo")
                    await page.keyboard.press("Escape")
                    await page.click("#new")
                    await page.locator("#autoPlan").check()
                    await page.locator("#autoFilm").uncheck()
                    await page.fill("#idea","narny aimag 9:16")
                    await page.select_option("#templateChoice",template)
                    await page.fill("#scriptBody","Дэлхий нарыг тойрон эргэдэг. Нар бол од.")
                    await page.click("#create")
                    await expect(page.locator("#importBox")).to_be_hidden()
                    await expect(page.locator("#status")).to_have_text("Шинэ төсөл үүсгэлээ.")
                    await expect(page.locator(".card")).to_have_count(2)
                    self.assertEqual(await page.input_value("#line"),"Дэлхий нарыг тойрон эргэдэг.")
                    self.assertEqual(await page.evaluate("doc.size"),[1080,1920])
                    self.assertTrue(await page.evaluate("doc.scenes.every(s=>s.explainerShot.subject==='planet' && s.explainerShot.source===s.subtitle)"))
                    self.assertEqual(await page.evaluate("doc.template"),template)
                    self.assertGreaterEqual(decide.call_count,2)
                    await page.click("#export")
                    await expect(page.locator("#type")).to_have_value("explainer-video")
                    await page.keyboard.press("Escape")
                    await page.click("#oneWatch")
                    await page.wait_for_selector("#watchBox[open]")
                    self.assertEqual(preview.call_args.args[1],"explainer-video")
                    await page.click("#saveFilm")
                    await page.wait_for_selector("#work",state="hidden")
                    self.assertEqual(destination.call_args.args[0],"mp4")
                    saved,path,renderer=export.call_args.args
                    self.assertEqual((renderer,path.suffix),("explainer-video",".mp4"))
                    self.assertEqual([s["subtitle"] for s in saved["scenes"]],["Дэлхий нарыг тойрон эргэдэг.","Нар бол од."])
                    # Manually entering a script with AI off still preserves narration.
                    await page.click("#new")
                    await page.locator("#autoPlan").uncheck()
                    await page.locator("#autoFilm").uncheck()
                    await page.fill("#idea","Кофе")
                    await page.fill("#scriptBody","Шинэхэн кофе. Үнэ 20% буурлаа.")
                    await page.click("#create")
                    await expect(page.locator("#importBox")).to_be_hidden()
                    await expect(page.locator(".card")).to_have_count(2)
                    self.assertEqual(await page.input_value("#line"),"Шинэхэн кофе.")
                    self.assertEqual(await page.evaluate("doc.scenes[1].title"),"20%")
                    # Keep existing manual editing and direct engine dispatch covered.
                    await page.click('#motion58 summary')
                    await page.fill('#at58','50')
                    await page.fill('#zoom58','145')
                    await page.click('#key58')
                    self.assertTrue(await page.evaluate("doc.scenes[0].camera.some(k=>k[0]===50&&k[3]===145)"))
                    await page.click('#erase58')
                    self.assertFalse(await page.evaluate("doc.scenes[0].camera.some(k=>k[0]===50)"))
                    await page.click('#motion58 summary')
                    await page.click('#vectorPanel summary')
                    await page.click('#editVector58')
                    await page.click('#addV58')
                    await page.fill('#dx58','160')
                    await page.click('#downV58')
                    self.assertEqual(await page.input_value('#dx58'),'160')
                    await page.click('#cancelV58')
                    self.assertFalse(await page.evaluate("!!doc.scenes[0].vectors"))
                    await page.click('[data-tab="templates"]')
                    await expect(page.locator("#templateGrid .templateCard")).to_have_count(133)
                    await page.click('[data-template="explainer:kurzgesagt-cosmos"]')
                    # Selecting a look over a user's script must not replace their words.
                    self.assertEqual(await page.evaluate("doc.scenes[0].subtitle"),"Шинэхэн кофе.")
                    self.assertEqual(await page.evaluate("doc.template"),template)
                await browser.close()

    async def test_canvas_storyboard_when_webgl_is_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            async with async_playwright() as pw:
                browser=await pw.chromium.launch(executable_path=browser_path(),args=["--disable-gpu"])
                page=await browser.new_page()
                await mount(page.context,page,Session(tmp))
                await page.wait_for_selector("#engines button",state="attached")
                result=await page.evaluate("""() => {
                    let attempts=0;
                    THREE.WebGLRenderer=class { constructor(){attempts++;throw Error('No WebGL');} };
                    const c=document.createElement('canvas');c.width=640;c.height=360;
                    const m={size:[640,360],icons:{},fade:0,captions:true,scenes:[{
                        title:'Нар',subtitle:'Нар бол од.',accent:'#71e5d1',
                        recipe:'3d-science',effect:'particles',icon:'bulb',frames:60
                    }]};
                    Rainy.measure(m);
                    const first=Rainy.paint(c,m,0),image=c.toDataURL();
                    const second=Rainy.paint(c,m,30);
                    const pixels=c.getContext('2d').getImageData(0,0,640,360).data;
                    return {first,second,attempts,moving:image!==c.toDataURL(),
                            colored:pixels.some((v,i)=>i%4!==3&&v>100)};
                }""")
                self.assertEqual((result["first"],result["second"],result["attempts"]),(0,0,1))
                self.assertTrue(result["moving"] and result["colored"])
                await browser.close()

    async def test_header_license_and_sign_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(tmp)
            async with async_playwright() as pw:
                browser=await pw.chromium.launch(executable_path=browser_path(),args=["--disable-gpu"])
                context=await browser.new_context(viewport={"width":1440,"height":900})
                page=await context.new_page()
                await mount(context,page,session)
                await expect(page.locator("#export")).to_be_visible()
                await expect(page.locator("#licenseBuy")).to_be_visible()
                await expect(page.locator("#licenseBuy")).to_have_attribute("aria-label","Лиценз авах")
                self.assertIn("Лиценз авах", await page.locator("#licenseBuy").get_attribute("title"))
                key_box=await page.locator("#licenseBuy svg").bounding_box()
                self.assertGreaterEqual(key_box["width"],16)
                self.assertLessEqual(key_box["width"],18.5)
                self.assertIn("M11.1 12", await page.locator("#licenseBuy svg path").get_attribute("d"))
                await expect(page.locator("#accountBtn")).to_have_text("Нэвтрэх")
                header=await page.locator("header").bounding_box()
                export=await page.locator("#export").bounding_box()
                license_btn=await page.locator("#licenseBuy").bounding_box()
                account=await page.locator("#accountBtn").bounding_box()
                self.assertLess(export["x"]+export["width"], license_btn["x"]+1)
                self.assertLess(license_btn["x"]+license_btn["width"], account["x"]+1)
                self.assertLessEqual(account["x"]+account["width"], header["x"]+header["width"]+1)
                self.assertLessEqual(header["y"]+header["height"], 72)
                await page.click("#licenseBuy")
                await expect(page.locator("#licenseBox")).to_be_visible()
                text=await page.locator("#licenseBox").inner_text()
                self.assertIn("1 сар", text)
                self.assertIn("39,000", text)
                self.assertIn("6 сар", text)
                self.assertIn("199,000", text)
                self.assertIn("1 жил", text)
                self.assertIn("349,000", text)
                self.assertIn("QPay", text)
                self.assertNotIn("wire.mn", text.lower())
                await page.keyboard.press("Escape")
                await page.click("#accountBtn")
                await expect(page.locator("#accountPop")).to_be_visible()
                await expect(page.locator("#accountGoogle")).to_have_text("Google-ээр нэвтрэх")
                await browser.close()
