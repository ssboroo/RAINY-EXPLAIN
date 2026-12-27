import sys,shutil,os,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path('out/Rainy-Explain-MN.html').resolve()
Path('checks').mkdir(exist_ok=True)
with sync_playwright() as p:
    chrome=os.environ.get('CHROME_PATH') or shutil.which('google-chrome') or shutil.which('chromium')
    b=p.chromium.launch(executable_path=chrome,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
    page=b.new_page(viewport={'width':1440,'height':880})
    page.on('pageerror',lambda e:print('PAGE ERROR',str(e)[:450]))
    page.on('console',lambda m: print(m.type,m.text[:180]) if m.type=='error' else None)
    page.goto(path.as_uri())
    page.locator('#export:enabled').wait_for(timeout=45000)
    assert page.locator('.card').count()==133
    if len(sys.argv)>1:
        first,last=map(int,sys.argv[1:3])
        for i in range(first,last+1):
            print('Rendering',i,flush=True)
            for a in ['16:9','9:16']:
                page.evaluate('async ([i,a])=>{aspect=a;await choose(data.catalog[i-1],false);await paint(timing().duration*.29)}',[i,a])
                assert page.evaluate('!!asset?.stage'),(i,a)
                if i in (14,56,57,58,119,124,132):
                    page.evaluate('async()=>{for(let t of [.05,.53,.78,.94,.29])await paint(timing().duration*t)}')
                buf=page.evaluate("""()=>{const el=document.createElement('canvas');el.width=256;el.height=144;let c=el.getContext('2d');c.drawImage(screenCanvas,0,0,256,144);return el.toDataURL('image/webp',.84).split(',')[1]}""")
                assert len(buf)>180
                if a=='16:9':Path('checks/%03d.webp'%i).write_bytes(base64.b64decode(buf))
                assert page.locator('#screen').get_attribute('width')==('1080' if a=='9:16' else '1920')
    else:
        page.screenshot(path='checks/home.png')
        page.locator('#prompt').fill("Яагаад гаригууд нарыг тойрон эргэдэг вэ?")
        page.locator('#generate').click()
        page.wait_for_function("scenes.length===4 && scenes[0].id===96 && !!asset")
        page.locator('#prompt').fill('Хар нүхний гэрэл')
        page.locator('#generate').click()
        page.wait_for_function("scenes[0].id===85 && !!asset")
        page.locator('#tall').click()
        page.wait_for_function("screenCanvas.width===1080 && !!asset")
        page.screenshot(path='checks/portrait.png')
        page.locator('#wide').click()
        page.wait_for_function('screenCanvas.width===1920 && !!asset')
        page.locator('#example').click()
        page.locator('#generate').click()
        page.wait_for_function("scenes.length===4 && scenes[0].kind==='stick'")
        page.locator('#copy').click()
        assert page.locator('#reel button').count()==5
        page.locator('#undo').click()
        assert page.locator('#reel button').count()==4
        page.screenshot(path='checks/studio.png')
        page.evaluate("""async()=>{await changeSet(['stick','lesson','science','motion','chart'].map(k=>item('Үр дүн 20% болон 80% байна.',k,'Тайлбар',1)))}""")
        page.locator('#size').select_option('720p')
        with page.expect_download(timeout=150000) as dl:page.locator('#export').click()
        dl.value.save_as('checks/test.mp4')
        if all(Path('checks').glob('Frames-*')) and list(Path('checks').glob('Frames-*')):
            assert page.evaluate('data.catalog.every(r=>r.image.length>100)')
        b.close()
        b=p.chromium.launch(executable_path=chrome,args=['--disable-webgl'])
        page=b.new_page()
        page.goto(path.as_uri())
        page.locator('#export:enabled').wait_for(timeout=45000)
        page.evaluate('()=>choose(data.catalog[84],false)')
        assert page.evaluate('asset.lightMode')
        page.locator('#play').click()
        page.wait_for_timeout(700)
        assert page.evaluate('clock>0 && playing')
        print('Software-only playback OK')
    b.close()
