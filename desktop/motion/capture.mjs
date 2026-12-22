import puppeteer from 'puppeteer-core'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {dirname,join} from 'node:path'
import {once} from 'node:events'
const base=import.meta.dirname, job=process.argv[2]
const {title,shots,size:[width,height],fade}=JSON.parse(readFileSync(job,'utf8'))
const exe=[process.env.RAINY_CHROME,join(base,'chrome','chrome-headless-shell.exe'),
 ...['ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'].flatMap(k=>['Microsoft/Edge/Application/msedge.exe','Google/Chrome/Application/chrome.exe'].map(p=>join(process.env[k]||'',p))),
 '/usr/bin/chromium'].find(p=>p&&existsSync(p))
if(!exe) throw Error('Chrome эсвэл Edge олдсонгүй.')
const browser=await puppeteer.launch({executablePath:exe,headless:'shell',args:['--disable-background-networking','--disable-dev-shm-usage','--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage()
 await page.setViewport({width,height})
 await page.setOfflineMode(true)
 let failure
 page.on('pageerror',e=>failure=e)
 const duration=shots.reduce((v,s)=>v+s.frames,0)/30
 await page.setContent(`<!DOCTYPE html><meta charset="utf-8"><style>*{margin:0}body{overflow:hidden;background:#081323}</style>
 <main data-composition-id="rain" data-width="${width}" data-height="${height}" data-fps="30" data-duration="${duration}">
 <canvas id="art" class="clip" data-start="0" data-duration="${duration}" data-track-index="1" width="${width}" height="${height}"></canvas></main>`)
 for(const f of ['scene.js','runtime.js'])await page.addScriptTag({path:join(base,f)})
 await page.waitForFunction('window.__playerReady',{timeout:15000})
 await page.evaluate(args=>window.setup(...args),[title,shots.length,fade])
 let frame=0
 for(const [i,shot] of shots.entries()){
   await page.evaluate(args=>window.loadShot(...args),[shot,i])
   for(let f=0;f<shot.frames;f++,frame++){
     if(failure)throw failure
     const jpg=await page.evaluate(n=>{
       const p=window.__player
       p.seek(n/30)
       return window.paint(Math.round(p.getTime()*30))
     },frame)
     if(!process.stdout.write(Buffer.from(jpg,'base64')))await once(process.stdout,'drain')
     if(frame%6===0)writeFileSync(join(dirname(job),'progress'),String(frame+1))
   }
 }
}finally{await browser.close()}
