// Offline source-label coverage audit; no external requests or model code.
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
const [root,target,out,renderDir]=process.argv.slice(2);
if(renderDir)fs.mkdirSync(renderDir,{recursive:true});
const {startStaticServer}=await import(pathToFileURL(path.join(root,'core/render/server.mjs')));
const {launchHeadlessBrowser,resolveTargetUrl}=await import(pathToFileURL(path.join(root,'core/render/browser.mjs')));
const resolved=resolveTargetUrl(target,'',root);
const srv=await startStaticServer({rootDir:root,extraMount:resolved.extraMount});
let browser;
const result={};
try{
  browser=await launchHeadlessBrowser();
  for(const [aspect,width,height] of [['16:9',1920,1080],['9:16',1080,1920]]){
    const context=await browser.newContext({viewport:{width,height},deviceScaleFactor:.5});
    const errors=[];
    const page=await context.newPage();
    try{
      page.on('pageerror',e=>errors.push(e.message));
      await page.route('**/*',route=>{
        const url=route.request().url();
        return url.startsWith(srv.baseUrl+'/')||url.startsWith('data:')||url.startsWith('blob:')?route.continue():route.abort();
      });
      await page.goto(srv.baseUrl+resolved.urlPath+'?aspect='+encodeURIComponent(aspect)+'&capture=1',{waitUntil:'networkidle',timeout:30000});
      await page.waitForFunction(()=>window.READY===true&&typeof window.__EXPLAINER_READCHECK__==='function',null,{timeout:20000});
      const sample=await page.evaluate(()=>{
        const duration=Number(window.DUR)||24;
        let cyrillicFrames=0;
        for(let i=0;i<12;i++){
          const frame=window.__EXPLAINER_READCHECK__((i+.45)*duration/12);
          if(frame.texts?.some(t=>/[А-Яа-яӨөҮүЁё]/.test(t.text)))cyrillicFrames++;
        }
        return {labels:Array.isArray(window.RAINY_MN_UNTRANSLATED)?window.RAINY_MN_UNTRANSLATED:null,cyrillicFrames};
      });
      let changingFrames=null;
      if(renderDir){
        const images=[];
        for(const fraction of [.08,.72]){
          await page.evaluate(f=>window.__EXPLAINER_READCHECK__(f*window.DUR),fraction);
          images.push(await page.screenshot({path:path.join(renderDir,aspect.replace(':','x')+'-'+fraction+'.png')}));
        }
        changingFrames=images.every(b=>b.length>1000)&&!images[0].equals(images[1]);
      }
      result[aspect]={...sample,errors,changingFrames};
    }catch(error){
      const state=await page.evaluate(()=>({ready:window.READY===true,readcheck:typeof window.__EXPLAINER_READCHECK__,duration:window.DUR??null})).catch(()=>null);
      result[aspect]={audit_error:String(error).slice(0,600),errors,state};
    }finally{await context.close()}
    fs.writeFileSync(out,JSON.stringify(result),'utf8');
  }
  fs.writeFileSync(out,JSON.stringify(result),'utf8');
}finally{
  if(browser)await browser.close();
  await srv.close();
}
