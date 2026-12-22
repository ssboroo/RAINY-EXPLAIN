import {createServer} from 'vite';
import {chromium} from 'playwright';
import {mkdir,writeFile} from 'node:fs/promises';
const server=await createServer({server:{host:'127.0.0.1'}});
await server.listen();
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN});
try {
  const page=await browser.newPage();
  page.on('pageerror',console.error);
  page.on('console',m=>{if(m.type()==='error')console.error(m.text())});
  await page.goto(server.resolvedUrls.local[0]+'capture.html');
  await page.waitForFunction(()=>typeof window.capture==='function');
  await mkdir('signal',{recursive:true});
  let first;
  for(let i=0;i<120;i++){
    const png=await page.evaluate(i=>window.capture(i),i);
    if(i===0)first=png;
    if(i===30 && first===png)throw Error('Motion Canvas produced a static frame');
    await writeFile('signal/'+String(i).padStart(4,'0')+'.png',Buffer.from(png,'base64'));
  }
} finally {
  await browser.close();
  await server.close();
}
