"""Exercise the real rendered frame, the 3D inspector and compact editor."""
import os,shutil,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from wait_ui import until
def check(page,output):
    ev=page.evaluate
    dest=Path(output);dest.mkdir(exist_ok=True)
    print('Startup:',ev('[glOk,asset.id,!!asset.stage,Space.keys().length]'),flush=True)
    for w,h in ((1920,1080),(1366,768),(1280,720),(1093,614),(1024,576),(853,480),(768,510)):
        page.set_viewport_size({'width':w,'height':h})
        page.wait_for_timeout(150)
        dims=ev("""()=>{let rect=k=>document.querySelector(k).getBoundingClientRect();
        return [document.body.scrollWidth,document.body.scrollHeight,rect('#stage').width,rect('#stage').height,rect('#tracks').height,rect('#export').right,rect('footer').bottom,rect('header').width,$('panel').scrollWidth-$('panel').clientWidth,document.querySelector('aside').scrollWidth-document.querySelector('aside').clientWidth]}""")
        print(w,h,dims,flush=True)
        page.screenshot(path=str(dest/('layout-%d.png'%w)))
        assert dims[0]<=w+1 and dims[1]<=h+1 and dims[2]>=260 and dims[3]>110 and dims[4]>55 and dims[5]<=w+1 and dims[6]<=h+1
    page.set_viewport_size({'width':1366,'height':768});page.wait_for_timeout(200)
    ev('async()=>{await choose(data.catalog[0],false);await jump(1.1)}')
    page.locator('#spaceTab').click()
    ev('()=>jump(1.1)')
    print('3D template:',ev('[Space.keys().length,Space.keys().slice(0,10),Space.selected(),$("sNode").value]'),flush=True)
    page.screenshot(path=str(dest/'template6.png'))
    assert ev('Space.keys().length>2')
    ev("""()=>{const first=Space.selected();$('s_x').value=0.61;$('s_x').dispatchEvent(new Event('input'));return jump(1.1)}""")
    assert ev('scenes[0].spatial.edits[Space.selected()].x===.61')
    page.locator('#new').click()
    until(page,'scenes[0].kind==="motion" && !!asset')
    page.locator('#spaceTab').click()
    page.locator('#sAdd').select_option('box')
    until(page,'!!Space.selected() && Space.selected()[0]==="u"')
    ev('()=>jump(0)')
    page.locator('#sKey').click()
    ev('()=>jump(2)')
    page.locator('#s_ry').fill('120')
    page.locator('#s_ry').blur()
    ev('()=>jump(1)')
    page.screenshot(path=str(dest/'shape6.png'))
    print('Keys:',ev('scenes[0].spatial.edits[Space.selected()]'),flush=True)
    assert ev('Math.abs(Space.at(scenes[0].spatial.edits[Space.selected()],1).ry-75)<.1')
    ev("()=>restore({...project(),scenes:fromData(project())})")
    assert ev('Object.values(scenes[0].spatial.edits)[0].keys.length===2')
    print('3D editing, interpolation and project restore OK',flush=True)
if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        page=browser.new_page()
        page.on('pageerror',lambda e:print('ERROR',str(e)[:450],flush=True))
        page.on('console',lambda m: print(m.type,m.text[:280],flush=True) if m.type in ('error','warning') else None)
        page.goto(Path('out/Rainy-Explain-MN.html').resolve().as_uri())
        page.locator('#export:enabled').wait_for(timeout=35000)
        check(page,'StudioQA')
        browser.close()
