"""Use the actual Chromium editor and Python bridge, without opening file dialogs."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from playwright.async_api import async_playwright, expect
from creative_engine import browser_path
from verify_runtime import KINDS
from workspace import Session, mount


class Editor(unittest.IsolatedAsyncioTestCase):
    async def test_new_project_and_direct_exports(self):
        status={key:True for key in (*KINDS, "bundled_qwen", "local_qwen")}
        status["models"]={"models":[],"ready":True,"folder":"","api":{"base":"","model":"","key_set":False},"download":{"status":"idle"}}
        choice={"effect":"orbit", "accent":"#83baff"}
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(tmp)
            async with async_playwright() as pw:
                browser=await pw.chromium.launch(executable_path=browser_path(),args=["--disable-gpu"])
                context=await browser.new_context(viewport={"width":1440,"height":900})
                page=await context.new_page()
                page.on("dialog", lambda dialog: dialog.accept())
                with patch("creative_engine.engine_status",return_value=status), \
                     patch("creative_engine.runtime.installed_model",return_value=True), \
                     patch("creative_engine.runtime.infer",return_value={"scenes":[choice,choice]}) as infer, \
                     patch.object(session,"destination",return_value=Path(tmp)/"export.mp4") as destination, \
                     patch.object(session,"preview",return_value="clips/test.webm") as preview, \
                     patch.object(session,"export",return_value="export.mp4") as export:
                    await mount(context,page,session)
                    await page.wait_for_selector("#engines button",state="attached")
                    await expect(page.locator("#title")).to_have_value("Шинэ төсөл")
                    await expect(page.locator(".card")).to_have_count(0)
                    await expect(page.locator("#emptyStart")).to_be_visible()
                    self.assertEqual(await page.evaluate("doc.scenes.length"), 0)
                    self.assertNotEqual(await page.input_value("#title"), "Санчир гараг")
                    for enabled in (True,False):
                        await page.click("#new")
                        self.assertTrue(await page.is_checked("#autoPlan"))
                        await page.locator("#autoGeometry").uncheck()
                        await page.locator("#newArt").uncheck()
                        await page.locator("#autoFilm").uncheck()
                        await page.locator("#autoPlan").set_checked(enabled)
                        await page.fill("#idea","Кофе")
                        await page.fill("#scriptBody","Шинэхэн кофе. Үнэ 20% буурлаа.")
                        await page.click("#create")
                        expected="Qwen3 дүрслэл сонголоо." if enabled else "Шинэ төсөл үүсгэлээ."
                        await expect(page.locator("#status")).to_have_text(expected)
                        await expect(page.locator(".card")).to_have_count(2)
                        self.assertEqual(await page.input_value("#line"),"Шинэхэн кофе.")
                        self.assertEqual(await page.input_value("#effect"),"orbit" if enabled else "coffee")
                        self.assertEqual(infer.call_count,1)
                    await page.click("#new")
                    for key in ("autoPlan","autoGeometry","autoFilm"):
                        await page.locator("#"+key).check()
                    await page.fill("#idea","Кофе")
                    await page.fill("#scriptBody","Шинэхэн кофе. Үнэ 20% буурлаа.")
                    pieces=[["box","blue",i,0,0,1,1,1] for i in range(3)]
                    with patch("objects3d.generate",return_value=pieces):
                        await page.click("#create")
                        await page.wait_for_selector("#watchBox[open]",timeout=15000)
                    self.assertEqual(preview.call_args.args[1],"auto-film")
                    self.assertEqual(preview.call_args.args[0]["scenes"][0]["parts"],pieces)
                    self.assertEqual(await page.evaluate("doc.scenes[1].effect"),"chart")
                    await page.keyboard.press("Escape")
                    await page.wait_for_selector("#watchBox",state="hidden")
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
                    await page.wait_for_selector("#templateGrid .templateCard")
                    self.assertGreaterEqual(await page.locator("#templateGrid .templateCard").count(), 16)
                    await page.click('[data-template="history-timeline"]')
                    await expect(page.locator("#title")).to_have_value("Их Монгол Улсын эхэн үе")
                    self.assertEqual(await page.evaluate("doc.scenes[0].layout"), "timeline")
                    self.assertIn("1206", await page.evaluate("doc.scenes[0].subtitle"))
                    await page.click("#new")
                    await page.locator("#autoGeometry").uncheck()
                    await page.locator("#newArt").uncheck()
                    await page.locator("#autoFilm").uncheck()
                    await page.locator("#autoPlan").uncheck()
                    await page.fill("#idea","Кофе")
                    await page.fill("#scriptBody","Шинэхэн кофе. Үнэ 20% буурлаа.")
                    await page.click("#create")
                    await expect(page.locator(".card")).to_have_count(2)
                    await page.click('[data-tab="ai"]')
                    await page.click("#advancedEngines summary")
                    for kind in KINDS:
                        await page.click(f'[data-engine="{kind}"]')
                        await page.wait_for_selector("#watchBox[open]")
                        self.assertEqual(preview.call_args.args[1],kind)
                        await page.click("#saveFilm")
                        await page.wait_for_selector("#work",state="hidden")
                        self.assertEqual(destination.call_args.args[0],"mp4")
                        doc,path,renderer=export.call_args.args
                        self.assertEqual((renderer,path.suffix,doc["scenes"][1]["title"]),(kind,".mp4","20%"))
                    self.assertEqual(export.call_count,len(KINDS))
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
