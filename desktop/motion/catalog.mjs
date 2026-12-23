import fs from 'node:fs';
const icons={};
for(const [prefix,dir] of [['mdi','@mdi/svg/svg'],['tabler','@tabler/icons/icons/outline'],['filled','@tabler/icons/icons/filled']]){
 const path='node_modules/'+dir;
 for(const file of fs.readdirSync(path).sort()){
  if(!file.endsWith('.svg'))continue;
  let xml=fs.readFileSync(path+'/'+file,'utf8').replaceAll('currentColor','#ffffff');
  if(prefix==='mdi')xml=xml.replace('<svg ','<svg width="24" height="24" fill="#ffffff" ');
  icons[prefix+'/'+file.slice(0,-4)]=xml;
 }
}
console.log(Object.keys(icons).length);
if(Object.keys(icons).length<10000)throw Error('Missing icon pack');
fs.writeFileSync('../web/catalog.json',JSON.stringify(icons));
