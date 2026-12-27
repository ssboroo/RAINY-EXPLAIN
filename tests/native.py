from wait_ui import until
import os,json,sys,time,subprocess,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
dest=Path('Validation')
dest.mkdir(exist_ok=True)
urlfile=dest/'test-url'
urlfile.unlink(missing_ok=True)
exe=Path(sys.argv[1]).resolve()
proc=subprocess.Popen([str(exe),'--test'])
try:
    for _ in range(100):
        if urlfile.exists() and urlfile.stat().st_size>15:break
        if proc.poll() is not None:raise ValueError('start failed')
        time.sleep(.4)
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',args=['--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1366,'height':800})
        page.on('pageerror',lambda e:print('ERROR',str(e)[:320]))
        page.on('console',lambda m:print('ERROR',m.text[:180]) if m.type=='error' else None)
        page.goto(urlfile.read_text())
        page.locator('#export:enabled').wait_for(timeout=45000)
        assert page.locator('#voice').is_checked() and page.locator('#listen').is_visible() and page.locator('.card').count()==133
        page.screenshot(path='Validation/start.png')
        page.locator('#example').click()
        page.locator('#generate').click()
        until(page,'scenes.length===4 && !!asset')
        page.locator('#tall').click()
        page.locator('#size').select_option('720p')
        until(page,'screenCanvas.width===720 && !!asset')
        assert page.evaluate("scenes[0].kind==='stick' && scenes[2].id===54 && scenes[3].kind==='stick'")
        page.locator('#reel button').nth(2).click()
        until(page,'pos===2 && !!asset?.stage')
        page.screenshot(path='Validation/chapter.png')
        page.locator('#reel button').first.click()
        until(page,'pos===0 && !!asset')
        page.locator('#listen').click()
        until(page,'!!previewAudio && !busy',timeout=80000)
        page.wait_for_timeout(850)
        page.evaluate('stop()')
        page.screenshot(path='Validation/studio.png')
        page.locator('#export').click()
        until(page,'!busy',timeout=350000)
        print('Output status',page.locator('#note').inner_text())
        assert page.locator('#folder').is_visible()
        path=next((dest/'Videos').glob('*.mp4'))
        cmd=[str(exe.parent/'_internal'/'ffmpeg.exe'),'-v','error','-i',str(path),'-map','0:v','-map','0:a','-f','null','-']
        subprocess.check_call(cmd)
        page.reload()
        page.locator('#export:enabled').wait_for(timeout=40000)
        assert page.evaluate('scenes.length===4 && aspect==="9:16"')
        page.locator('#file').set_input_files({'name':'storyboard.yaml','mimeType':'text/plain','buffer':'scenes:\n  - id: demo\n    beats:\n      - say: "Гэрлийн хурд."'.encode()})
        until(page,"scenes.length===1 && scenes[0].text==='Гэрлийн хурд.'")
        browser.close()
        print('Packaged Windows UI, draft, YAML, speech preview and portrait MP4 OK')
finally:
    proc.terminate()
    log=dest/'studio.log'
    if log.exists():print(log.read_text(encoding='utf8')[-1800:])
