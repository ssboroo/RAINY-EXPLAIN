"""Run on an isolated test instance only. Creates and removes a throwaway lesson."""
import os, secrets
from playwright.sync_api import sync_playwright

def check():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
        errors=[]
        def login(key,width):
            page=browser.new_page(viewport={'width':width,'height':850})
            page.on('pageerror',lambda exc: errors.append(str(exc)))
            page.goto(os.getenv('BASE_URL','http://127.0.0.1:8000'))
            page.fill('[type=password]',key)
            page.click('form button')
            return page
        teacher=login(os.environ['TEACHER_KEY'],1280)
        teacher.fill('#title','Математик '+secrets.token_hex(4))
        if teacher.locator('#speechStyle').count():
            teacher.click('details.voices summary')
            teacher.select_option('#speechStyle','slow')
            teacher.click('#sample')
            teacher.wait_for_selector('audio[src]',timeout=90000)
            teacher.wait_for_function("document.querySelector('audio').duration>0")
            teacher.evaluate("document.querySelector('audio').pause()")
        teacher.fill('textarea','4+5, 7×3, 9−2')
        teacher.click('form button:not([type=button])')
        teacher.fill('form input[placeholder="Сурагчийн хоч"]','Нар')
        teacher.click('form button:not([type=button])')
        teacher.wait_for_selector('code',state='attached')
        pupil,parent=teacher.locator('code').all_text_contents()
        learner=login(pupil,380)
        learner.wait_for_selector('#play')
        assert learner.evaluate('document.documentElement.scrollWidth <= innerWidth')
        learner.click('#play')
        for ans in ['9','21','7']:
            learner.get_by_role('button',name=ans,exact=True).click()
        learner.click('#submit')
        learner.click('#test')
        for i in range(3):
            learner.locator(f'input[name=q{i}]').first.check()
        learner.click('form button')
        learner.wait_for_selector('#handin')
        for field in learner.locator('textarea').all():field.fill('Хариултаа шалгав.')
        learner.click('#handin')
        learner.wait_for_selector('textarea[readonly]')
        teacher.click('#refresh')
        teacher.wait_for_selector('#review0',state='attached')
        teacher.locator('summary').last.click()
        teacher.fill('textarea','Маш сайн')
        teacher.click('#review0')
        teacher.wait_for_selector('#review0',state='hidden')
        report=login(parent,390)
        report.get_by_text('Маш сайн',exact=False).first.wait_for()
        assert report.locator('#play, #test, code').count()==0
        teacher.wait_for_selector('#watch',timeout=150000)
        if teacher.locator('#downloadAudio').count():
            with teacher.expect_download() as audio_file:teacher.click('#downloadAudio')
            assert audio_file.value.path().stat().st_size>1024
        with teacher.expect_response('**/movie') as response:teacher.click('#watch')
        assert response.value.status==200
        teacher.wait_for_selector('a[download]')
        header=teacher.evaluate("""async () => {
            const response = await fetch(document.querySelector('a[download]').href)
            const bytes = new Uint8Array(await response.arrayBuffer())
            return [bytes.length, String.fromCharCode(...bytes.slice(4,8))]
        }""")
        assert header[0]>10000 and header[1]=='ftyp',header
        teacher.on('dialog',lambda dialog:dialog.accept())
        teacher.click('#delete')
        teacher.wait_for_selector('#title')
        assert not errors,errors
        browser.close()
        print('Classroom browser flow passed')

if __name__=='__main__':check()
