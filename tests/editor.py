import sys,shutil,os,json,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path('out/Rainy-Explain-MN.html').resolve()
Path('checks').mkdir(exist_ok=True)
with sync_playwright() as p:
    chrome=os.environ.get('CHROME_PATH') or shutil.which('google-chrome') or shutil.which('chromium')
    b=p.chromium.launch(executable_path=chrome,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
    page=b.new_page(viewport={'width':1366,'height':860})
    page.on('console',lambda msg: print(msg.type,msg.text[:300]) if msg.type in ('error','warning') else None)
    page.on('pageerror',lambda e:print('PAGE ERROR',str(e)[:450]))
    def ready():
        page.locator('#export:enabled').wait_for(timeout=90000)
    page.goto(path.as_uri(),timeout=90000)
    ready()
    assert page.locator('.card').count()==133
    if len(sys.argv)==1:page.screenshot(path='checks/home.png')
    assert page.evaluate("classify('Яагаад гаригууд нарыг тойрон эргэдэг вэ?').i")==96
    page.locator('#script').fill("Хар нүхний дэргэд гэрлийн зам хэрхэн өөрчлөгддөг вэ?")
    page.locator('#ai').click()
    ready()
    assert page.locator('#name').inner_text() in ['Хар нүхний гэрэл','Гэрлийн замын загвар']
    assert page.locator('#script').input_value().startswith('Хар нүхний')
    page.locator('#tall').click()
    ready()
    assert page.locator('#screen').get_attribute('width')=='1080'
    if len(sys.argv)==1:page.screenshot(path='checks/portrait.png')
    page.locator('#wide').click()
    ready()
    page.locator('#original').click()
    if len(sys.argv)>1:
        first,last=map(int,sys.argv[1:3])
        for i in range(first,last+1):
            print('Testing',i,flush=True)
            page.evaluate('i=>choose(data.catalog[i-1],false)',i)
            ready()
            for tall in (False,True):
                if tall:page.locator('#tall').click();ready()
                if i in (14,56,57,58,119,124,132):
                    for fraction in (.03,.24,.52,.73,.96):
                        page.evaluate('t=>paint(length*t)',fraction)
                page.evaluate('()=>paint(length*.29)')
                out=page.evaluate("""()=>{const el=document.createElement('canvas');el.width=256;el.height=144;let c=el.getContext('2d');c.drawImage(screenCanvas,0,0,256,144);return el.toDataURL('image/webp',.83).split(',')[1]}""")
                if not tall:Path('checks/%03d.webp'%i).write_bytes(base64.b64decode(out))
                assert len(out)>100
                assert page.locator('#screen').get_attribute('width')==('1080' if tall else '1920')
                if tall:page.evaluate("aspect='16:9';$('wide').setAttribute('aria-pressed','true');$('tall').setAttribute('aria-pressed','false')")
        print('Rendered',first,last)
    else:
        page.evaluate('()=>choose(data.catalog[10],false)')
        ready()
        with page.expect_download(timeout=180000) as dl:
            page.locator('#export').click()
        dl.value.save_as('checks/test.mp4')
    b.close()
