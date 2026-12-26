import asyncio, json, re, sys, os, pathlib, threading,http.server
from playwright.async_api import async_playwright
P=pathlib.Path
ids=sorted([(int(a),b) for a,b in re.findall(r'^\| (\d+) \| \[\x60([^\x60]+)',P('engine/styles/INDEX.md').read_text(),re.M)])
assert len(ids)==133
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def __init__(self,*a,**k):super().__init__(*a, directory='engine',**k)
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
  sem=asyncio.Semaphore(3)
  async def run(i,id):
   dest=P('stats/%03d.json'%i)
   if dest.exists():return
   async with sem:
    page=await b.new_page(viewport=dict(width=576,height=324))
    page.on("pageerror", lambda e: print(i,str(e)[:120],flush=True))
    page.on("response",lambda r: print(i,r.status,r.url[:150],flush=True) if r.status>=400 else None)
    await page.add_init_script("""window.drawn=new Set(); for(const fn of ['fillText','strokeText']){let f=CanvasRenderingContext2D.prototype[fn]; CanvasRenderingContext2D.prototype[fn]=function(t,...a){if(t&&String(t).trim())window.drawn.add(String(t));return f.call(this,t,...a)}}""")
    try:
     await page.goto(f'http://127.0.0.1:{s.server_port}/styles/{id}/demo/index.html?capture=1')
     await page.wait_for_function('window.READY===true',timeout=30000)
     v=await page.evaluate("""()=>{let st=window.STAGE;let a=[];for(let k=0;k<6;k++){seekTo((k+.6)*st.meta.duration/6); a.push(st.frameTexts.map(e=>e.text))}return {meta:st.meta,seen:[...drawn],texts:a}}""")
     import base64
     preview=await page.evaluate("""()=>{const c=document.createElement("canvas");const st=window.STAGE;seekTo(st.meta.duration*.29);c.width=256;c.height=144;let ctx=c.getContext("2d");for(let f of st.wrapper.querySelectorAll("canvas"))ctx.drawImage(f,0,0,256,144);return c.toDataURL("image/webp",.80).split(",")[1]}""")
     dest.with_suffix(".webp").write_bytes(base64.b64decode(preview))
     dest.write_text(json.dumps(v,ensure_ascii=False))
     print('done',i,len(v['seen']),flush=True)
    except Exception as e:print('FAIL',i,str(e)[:150],flush=True)
    finally:await page.close()
  await asyncio.gather(*(run(*i) for i in ids))
  await b.close()
  assert len(list(P("stats").glob("*.webp")))==133
asyncio.run(main())
