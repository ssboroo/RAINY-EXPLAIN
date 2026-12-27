from wait_ui import until
import sys,shutil,os,base64,json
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
        page.evaluate("()=>{$('captions').checked=false}")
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
                if a=='16:9':
                    Path('checks/%03d.webp'%i).write_bytes(base64.b64decode(buf))
                    cuts=page.evaluate('''()=>{
                      const m=asset.stage.meta;
                      return [...new Set([0,...(m.chapters||[]).map(c=>c.start/m.duration).filter(v=>v>0&&v<1),1])].sort((a,b)=>a-b);
                    }''')
                    Path('checks/%03d.cuts'%i).write_text(json.dumps(cuts))
                    result=page.evaluate('''async i=>{
                      let own='Анарын туршилт '+i+' · 27.5% өсөлт.';
                      let plan=planText(own,[i]);
                      await changeSet(plan.rows);await paint(.7);
                      return scenes[0].id===i&&scenes[0].text===own&&timing().rows[0].text===own&&!!asset.stage&&scenes[0].hideLabels
                    }''',i)
                    assert result,(i,'custom text')
                assert page.locator('#screen').get_attribute('width')==('1080' if a=='9:16' else '1920')
    else:
        page.screenshot(path='checks/home.png')
        page.locator('#prompt').fill("Яагаад гаригууд нарыг тойрон эргэдэг вэ?")
        page.locator('#generate').click()
        until(page,"scenes.length===1 && scenes[0].id===96 && scenes[0].text===$('prompt').value && !!asset")
        page.locator('#prompt').fill('Хар нүхний гэрэл')
        page.locator('#generate').click()
        until(page,"scenes[0].id===85 && !!asset")
        page.locator('#tall').click()
        until(page,"screenCanvas.width===1080 && !!asset")
        page.screenshot(path='checks/portrait.png')
        page.locator('#wide').click()
        until(page,'screenCanvas.width===1920 && !!asset')
        page.locator('#example').click()
        page.locator('#generate').click()
        until(page,"scenes.length===4 && scenes[2].id===54 && !!asset")
        page.locator('#copy').click()
        assert page.locator('#reel button').count()==5
        page.locator('#undo').click()
        assert page.locator('#reel button').count()==4
        page.screenshot(path='checks/studio.png')
        script="Номин дэлгүүр 23.5% хямдарлаа. Өнөөдөр хүргэнэ."
        page.locator('#prompt').fill(script)
        for i in [11,128]:page.locator('[data-pick="%d"]'%i).click()
        page.locator('#generate').click()
        until(page,"scenes.length===2 && scenes[0].id===11 && scenes[1].id===128 && !!asset")
        assert page.evaluate("scenes.map(s=>s.text).join(' ')") == script
        page.locator('#addText').click()
        page.locator('#layerText').fill('Өнөөдөр 23.5%')
        page.locator('#keyframe').click()
        page.evaluate('()=>jump(1.5)')
        page.locator('#lx').fill('70')
        assert page.evaluate("currentLayer().keys.length===2 && pose(currentLayer(),1.5).lx===70")
        page.screenshot(path='checks/layers.png')
        page.locator('#cut').click()
        assert page.evaluate("scenes.length===3 && scenes.map(s=>s.text).join(' ')===$('prompt').value")
        page.locator('#undo').click()
        assert page.evaluate("scenes.length===2 && scenes[0].layers.length===2")
        with page.expect_download(timeout=10000) as file: page.locator('#project').click()
        file.value.save_as('checks/reopen.rainy')
        page.locator('#new').click()
        page.locator('#file').set_input_files('checks/reopen.rainy')
        until(page,"scenes.length===2 && scenes[0].layers[1].keys.length===2 && manual && !!asset")
        assert page.evaluate("scenes[0].layers[0].layerText===scenes[0].text")
        page.locator('.card[data-id="3"]').click()
        until(page,"scenes[0].id===3 && !!asset")
        assert page.evaluate("scenes[0].text==='Номин дэлгүүр 23.5% хямдарлаа.' && scenes[0].layers.at(-1).layerText==='Өнөөдөр 23.5%'")
        page.locator('#intro').click()
        until(page,"scenes.length===8 && scenes[0].kind==='aurora' && !!asset")
        page.screenshot(path='checks/intro.png')
        page.evaluate("""async()=>{await changeSet(['stick','lesson','science','motion','chart'].map(k=>item('Үр дүн 20% болон 80% байна.',k,'Тайлбар',1)))}""")
        page.locator('#size').select_option('720p')
        until(page,'screenCanvas.width===1280 && !!asset')
        with page.expect_download(timeout=150000) as dl:page.locator('#export').click()
        dl.value.save_as('checks/test.mp4')
        page.locator('#layerFile').set_input_files('checks/home.png')
        until(page,"currentLayer()?.type==='image'")
        page.locator('#layerFile').set_input_files('checks/test.mp4')
        until(page,"currentLayer()?.type==='video'")
        page.evaluate("()=>jump(.65)")
        page.evaluate("()=>restore({...project(),scenes:fromData(project())})")
        assert page.evaluate("scenes[0].layers.length===2 && cache.size===2")
        print('Own script, title, template replacement, keyframes, split, undo, image/video layer import, save & reopen OK')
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
