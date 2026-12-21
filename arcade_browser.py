from playwright.sync_api import sync_playwright
"""Isolated UI integration tests. Run after installing Playwright and the classroom dependencies."""
import tempfile,secrets,socket
from threading import Thread
import uvicorn,os,time,httpx
from unittest.mock import patch
private=tempfile.TemporaryDirectory()
os.environ.update(DATA_DIR=private.name,TEACHER_KEY=secrets.token_hex(32))
for option in ('BACKUP_DIR','QPAY_ENABLED','ESPEAK_BIN','BORODUB_WORKER','OLLAMA_MODEL'):
    os.environ.pop(option,None)
import server

with socket.socket() as sock:
    sock.bind(('127.0.0.1',0))
    port=sock.getsockname()[1]
base=f'http://127.0.0.1:{port}'
uv=uvicorn.Server(uvicorn.Config(server.app,port=port,log_level='error'))
thread=Thread(target=uv.run,daemon=True)
thread.start()
for _ in range(50):
    if uv.started:break
    time.sleep(.1)
admin=os.environ['TEACHER_KEY']
source='Монголын эзэнт гүрэн 1206 онд байгуулагдсан.\nТүүхэн баримтыг эх сурвалжаас судална.\nТүүхийн музейд эртний эд зүйлс бий.'
names=['Тоо','Зөв бичих','Түүх','Англи үг','ЭЕШ','Усны эргэлт']
with sync_playwright() as pw,patch.object(server.worker,'submit'),httpx.Client(base_url=base,headers={'X-Key':admin},trust_env=False) as http:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
 errors=[]
 def login(key,w=390):
    p=b.new_page(viewport=dict(width=w,height=880))
    p.set_default_timeout(12000)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(base)
    p.fill('[type=password]',key)
    p.click('form button')
    return p
 for mode in range(6):
    raw={0:'4+5, 7×3, 9−2',3:'apple — алим\nwater — ус\ntree — мод',5:'Нарны илчээр ус ууршина.\nУсны уур хөрөхөд үүл тогтоно.\nҮүлнээс бороо ордог.'}.get(mode,source)
    lid=http.post('/api',params=dict(title=names[mode],mode=mode),content=raw.encode()).raise_for_status().json()
    path='/api/'+lid
    for name in ['A','B']:http.post(path+'/invite',json=dict(alias=name)).raise_for_status()
    data=http.get(path).json()
    keys=[item['token'] for item in data['people']]
    p=login(keys[0])
    p.click('#play')
    cards=data['cards']
    for i,c in enumerate(cards):
        p.wait_for_selector('#challenge')
        q,correct,*other=c['game']
        if mode==2:p.click('button[data-stop="'+str(i)+'"]')
        if mode==5:
            p.locator('input[type=range]').press('End')
            p.click('#observe')
        if mode==4:
            p.locator('.cut').first.click()
            p.locator('.cut').first.click()
        if i==0:
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),mode
        if mode==1:
            p.fill('#word',correct)
            p.press('#word','Enter')
        elif mode==3:
            p.click('[data-clue="'+str(i)+'"]')
            p.get_by_role('button',name=correct,exact=True).click()
        else:
            p.get_by_role('button',name=correct,exact=True).click()
        p.wait_for_selector('#submit' if i==len(cards)-1 else '.bar strong:text("Шат '+str(i+2)+' /")')
        if not i and mode==0:
            p.click('#leave')
            p.wait_for_selector('#play')
            assert 'Үргэлжлүүлэх' in p.inner_text('#play')
            p.click('#play')
    p.click('#submit')
    p.wait_for_selector('#again')
    assert 'Мастер' in p.inner_text('.medal')
    p.click('#puzzle')
    p.wait_for_selector('.mosaic canvas')
    p.click('.mosaic button:nth-child(1)')
    p.click('.mosaic button:nth-child(2)')
    assert 'Нүүдэл 1' in p.inner_text('.arena [role=status]')
    p.click('#leave')
    if mode==0:
        p.click('#memory')
        p.wait_for_selector('.memory button')
        p.click('.memory button:nth-child(1)')
        p.click('.memory button:nth-child(2)')
        assert 'Оролдлого 1' in p.inner_text('.arena [role=status]')
        p.click('#leave')
        p2=login(keys[1])
        r=http.post(path+'/race',json=dict(seconds=120)).raise_for_status().json()
        for client in (p,p2):
            client.click('#raceAction',timeout=8000)
            client.get_by_role('button',name='9',exact=True).click()
        p.wait_for_selector('#liveRanks li:nth-child(2)',timeout=8000)
        http.post(path+'/race/'+r+'/close').raise_for_status()
        p.wait_for_selector('#challenge:text("Уралдаан өндөрлөлөө")')
        p2.close()
    p.close()
    print('mode',mode,'passed',flush=True)
 assert not errors,errors
 b.close()
uv.should_exit=True
thread.join(timeout=5)
