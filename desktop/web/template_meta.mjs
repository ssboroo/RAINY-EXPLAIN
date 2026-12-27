// Read only metadata from a pinned local Explainer template. No external requests.
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const [root,id,out]=process.argv.slice(2);
if(!/^[a-z0-9-]+$/.test(id))throw Error('Invalid style ID');
const {startStaticServer}=await import(pathToFileURL(path.join(root,'core/render/server.mjs')));
const {launchHeadlessBrowser}=await import(pathToFileURL(path.join(root,'core/render/browser.mjs')));
const srv=await startStaticServer({rootDir:root});
let browser;
try{
  browser=await launchHeadlessBrowser();
  const page=await browser.newPage({viewport:{width:1920,height:1080}});
  await page.route('**/*',route=>{
    const request=route.request().url();
    return request.startsWith(srv.baseUrl+'/')||request.startsWith('data:')||request.startsWith('blob:')?route.continue():route.abort();
  });
  await page.goto(srv.baseUrl+'/styles/'+id+'/demo/index.html?aspect=16%3A9&capture=1',{waitUntil:'networkidle',timeout:30000});
  await page.waitForFunction(()=>window.READY===true&&!!window.EXPLAINER_META,null,{timeout:20000});
  const meta=await page.evaluate(()=>{
    const m=window.EXPLAINER_META||{};
    return {duration:Number(m.duration)||24,narration:typeof m.narration==='string'?m.narration:'',
      captions:Array.isArray(m.captions)?m.captions.map(c=>({start:Number(c.start),end:Number(c.end),text:String(c.text||'')})):[],
      chapters:Array.isArray(m.chapters)?m.chapters.map(c=>({start:Number(c.start??c.t),end:c.end==null?null:Number(c.end),title:String(c.title||c.label||''),text:String(c.line||'')})):[]};
  });
  fs.writeFileSync(out,JSON.stringify(meta),'utf8');
}finally{
  if(browser)await browser.close();
  await srv.close();
}
