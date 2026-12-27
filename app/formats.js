// Read data only. Never execute imported JavaScript, Python, TSX, SVG or paths.
const modes={template:'Сангийн загвар',motion:'Хөдөлгөөнт гарчиг',lesson:'Хичээлийн самбар',science:'Шинжлэх ухаан',stick:'Хүүхэлдэйн хөтлөгч',chart:'Тоон үзүүлэлт',photo:'Миний зураг'};
function shortTitle(t){
  const first=sentences(String(t))[0]||'';
  if(first.length<=84)return first.replace(/[.]$/,'');
  const cut=first.slice(0,79);
  return cut.slice(0,cut.lastIndexOf(' ')<20?79:cut.lastIndexOf(' '))+'…';
}
function terms(s){
  const skip=/^(?:болон|гэдэг|дугаар|болдог|байна|байдаг|байж|тухай|болох|тулд|тэгээд|гээд|эхлээд|дараа|жишээ|хэдэн|ямар|хэрхэн|яагаад|энэхүү|ингэж|үүнийг|үүгээр|тухайн|зөвхөн|үүнийг|олон|ямар|хэрэгтэй|болно|гэж|юм|зүйл|тэгвэл|хэрэв|таван|тэр|энэ|эсвэл|одоо|дээр|монгол|видео|уншина|очдог|дамжина)$/i;
  return [...new Set((s.match(/[а-яёөүa-z]+|[0-9]+(?:[.,][0-9]+)?%?/ig)||[]).filter(x=>(x.length>=4||/^(?:[0-9]|AI|эх|ус|нар|сар|дуу|тоо|хүү|зам)/i.test(x))&&!skip.test(x)))];
}
function matchesTitle(s,row){
  if(!row)return 0;
  const words=terms(row.title+' '+row.tags).map(v=>v.toLowerCase());
  return terms(s).filter(x=>words.some(w=>x.toLowerCase()===w||w.length>=5&&x.toLowerCase().startsWith(w.slice(0,Math.max(5,w.length-2))))).length;
}
const roundTime=v=>Math.max(1,Math.min(90,Math.round(v*30)/30));
function item(text,kind='motion',title='',duration=0,id=0,photo=''){
  text=String(text).trim();
  if(text.length>650)throw Error('Үзэгдлийн тайлбар 650 тэмдэгтээс хэтэрлээ. Богино хэсгүүдэд хуваана уу.');
  const row=data.catalog[Number(id)-1];
  if(!Object.hasOwn(modes,kind)||kind==='template'&&!row)throw Error('Төслийн загвар танигдсангүй.');
  if(photo&&!/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(photo))throw Error('Зургийн формат буруу байна.');
  return {kind,id:row?row.i:0,text,title:String(title||shortTitle(text)||'Шинэ үзэгдэл').slice(0,88),duration:roundTime(Number(duration)||Math.max(3,Math.ceil(text.length/12))),photo};
}
function sentences(t){
  return t.trim().replace(/(\d)\.(?=\d)/g,'$1\uE000').split(/(?<=[.!?…])\s+|\n+/u).map(x=>x.replaceAll('\uE000','.').trim()).filter(Boolean);
}
function chunks(t,max){
  let result=[];
  for(let l of sentences(t)){
    while(l.length>max){
      let k=l.lastIndexOf(' ',max);
      if(k<max*.4)k=max;
      result.push(l.slice(0,k));l=l.slice(k).trim();
    }
    if(l)result.push(l);
  }
  return result;
}
function planText(t){
  t=t.trim();
  if(!t)throw Error('Эхлээд сэдэв эсвэл тайлбар оруулна уу.');
  let parts=chunks(t,170),topic=t.replace(/^(?:\d+[- ]?р?\s+)?загвар\s*/i,'');
  const hit=/^0*(\d{1,3})$/.exec(t),match=hit?data.catalog[+hit[1]-1]:classify(topic);
  // Only expand short topic requests with catalog text when the match has lexical support.
  let covered=false;
  if(match){
    let names=cleanWords(match.title+' '+match.tags+' '+match.text);
    covered=!!hit||cleanWords(topic).some(k=>k.length>=3&&!/^(яагаад|тухай|ямар|хэрхэн|тайлбар|бичлэг|видео|гэдэг|гэж|яаж|загвар)$/.test(k)&&names.some(n=>n===k||k.length>=5&&n.startsWith(k.slice(0,5))));
  }
  if(covered && parts.length===1 && t.length<=64 && !/[.!]$/.test(t)){
    return {desc:'Жишээ зохиол · '+match.title,rows:sentences(match.text).map((v,i,a)=>Object.assign(item(v,'template',match.title,match.duration/a.length,match.i),{part:[i/a.length,(i+1)/a.length]}))};
  }
  const rows=parts.map((v,i)=>{
    const kind=/\d+[.,]?\d*\s*(%|₮|мянга|сая|тэрбум|хувь)/i.test(v)?'chart':
    /атом|электрон|протон|молекул|гараг|сансар|дэлхий|нарны|тойрог зам/i.test(v)?'science':
    /хичээл|дараа нь|эхлээд|алхам|холбоо|суралц/i.test(v)?'lesson':
    /\?|багш|сурагч|найз|хүүхэд/i.test(v)?'stick':(i%3===1?'lesson':'motion');
    const r=classify(v);
    if(kind!=='chart'&&matchesTitle(v,r)>=2){
      return item(v,'template',r.title,Math.max(5,Math.ceil(v.length/12)),r.i);
    }
    return item(v,kind);
  });
  return {desc:'Таны эхээр үүсгэв',rows};
}
function splitImported(text,kind,title,duration){
  const copy=String(text).trim();
  if(copy.length<=550)return [item(copy,kind,title,duration)];
  const parts=[];
  for(const v of chunks(copy,400)){
    if(parts.length&&parts.at(-1).length+v.length+1<=500)parts[parts.length-1]+=' '+v;
    else parts.push(v);
  }
  return parts.map((v,i)=>item(v,kind,title?title+' · '+(i+1):shortTitle(v),duration?duration*v.length/copy.length:0))
}
function fromData(d){
  if(Array.isArray(d?.stories)){
    return d.stories.flatMap(s=>splitImported([s.narration||s.facts||s.highlights||s.deck||s.headline||s.topic].flat().join(' '),'motion',s.headline||s.topic));
  }
  if(!Array.isArray(d?.scenes))throw Error('Үзэгдлийн жагсаалт олдсонгүй.');
  return d.scenes.flatMap((s,i)=>{
    if(d.rainy===2){
      const it=item(s.text,s.kind,s.title,s.duration,s.id,s.photo);
      if(Array.isArray(s.part)&&s.part.length===2&&s.part.every(x=>Number.isFinite(x)&&x>=0&&x<=1)&&s.part[0]<s.part[1])it.part=s.part;
      return it;
    }
    if(Array.isArray(s.layers)){
      const words=s.layers.filter(l=>l.type==='text'&&!l.hidden).map(l=>l.text);
      if(!words.length)throw Error('Үзэгдэлд текстэн давхарга алга.');
      return item(words.slice(1).join(' ')||words[0],'motion',words[0],s.duration);
    }
    let t=s.beats?.map(b=>b.say).filter(Boolean).join(' ')||s.lines?.map(l=>l.text).join(' ')||s.narration||s.text;
    if(!t)throw Error('Унших тайлбаргүй үзэгдэл байна · '+(i+1));
    return splitImported(String(t).replace(/[|*]/g,' ').replace(/\s+/g,' '),s.beats?'science':s.shots?'stick':'lesson',s.title||s.shots?.find(x=>x.text)?.text||s.chapter,s.duration);
  });
}
async function readFile(file){
  if(file.size>22e6)throw Error('22 МБ хүртэлх төсөл нээнэ.');
  const src=await file.text(),name=file.name.toLowerCase();
  if(/\.(json|rainy)$/.test(name)){
    const d=JSON.parse(src);
    return {rows:fromData(d),aspect:d.aspect||(d.height>d.width?'9:16':'16:9'),prompt:d.rainy===2?String(d.prompt||''):'',captions:d.captions!==false};
  }
  if(/\.ya?ml$/.test(name)){
    if(!native)throw Error('YAML зохиолыг Windows програмаас нээнэ үү.');
    return {rows:fromData(await api('yaml',src))};
  }
  if(name.endsWith('.md')&&/^## /m.test(src)){
    const rows=src.split(/^## /m).slice(1).map(x=>{
      const [title,...rest]=x.trim().split('\n');
      const copy=rest.filter(s=>!/^\*\*On screen:|^---/i.test(s.trim())).join(' ').trim();
      return item(copy||title,'motion',title.replace(/^\d+\.\s*/,''));
    });return {rows};
  }
  return planText(src);
}
function download(raw,name,type='application/json'){
  const a=document.createElement('a'),u=URL.createObjectURL(raw instanceof Blob?raw:new Blob([raw],{type}));
  a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),60000);
}
function toOpen(){
  const [width,height]=dimensions();
  return {version:1,name:'Rainy Explain',width,height,fps:30,assets:[],audio:[],scenes:scenes.map((s,i)=>({
    id:'sc'+i,name:s.title,duration:s.duration,background:'#101628',layers:[s.title,s.text].map((text,j)=>({
      type:'text',text,id:'sc'+i+'L'+j,x:width*.08,y:height*(j?.47:.18),w:width*.84,h:height*.26,
      fontFamily:'Arial',fontSize:Math.round(Math.min(width,height)*(j?.04:.065)),color:j?'#f4f4ff':'#bdaaff',
      enter:{type:'slideUp',duration:Math.min(.4,s.duration*.25)}
    }))
  }))};
}
function toGve(){
  const [w,h]=dimensions();
  let at=0;
  const cards=scenes.map(s=>{let r={start:at,end:at+s.duration,title:s.title,copy:s.text};at=r.end;return r});
  return 'import { useTime } from "gve";\nexport const meta = '+JSON.stringify({width:w,height:h,fps:30,duration:at})+';\nconst cards = '+JSON.stringify(cards)+';\n'+
  'export default function Film(){const t=useTime();const s=cards.find(x=>t<x.end)??cards[cards.length-1];const opacity=Math.max(0,Math.min(1,(t-s.start)*3));return <div class="absolute inset-0" style={{backgroundColor:"#101628"}}><h1 class="absolute text-[70px] font-semibold" style={{x:80,y:'+Math.round(h*.28)+',width:'+(w-160)+',color:"#bfa6ff",opacity}}>{s.title}</h1><p class="absolute text-[44px]" style={{x:80,y:'+Math.round(h*.54)+',width:'+(w-160)+',color:"#ffffff",opacity}}>{s.copy}</p></div>}\n';
}
function sideFormat(f){
  if(f==='open')download(JSON.stringify(toOpen(),null,2),'Rainy-OpenVibeCut.json');
  if(f==='gve')download(toGve(),'Rainy-GVE.tsx','text/plain');
  if(f==='blen')download('# Rainy Explain\n\n'+scenes.map((s,i)=>'## '+(i+1)+'. '+s.title+'\n\n**On screen:** '+modes[s.kind]+'\n\n'+s.text).join('\n\n'),'Rainy-Script.md','text/markdown');
  if(f==='cue')download(JSON.stringify({date:new Date().toISOString().slice(0,10),stories:scenes.map((s,i)=>({id:'story-'+i,headline:s.title,deck:s.title,highlights:[s.title],narration:sentences(s.text)}))},null,2),'Rainy-CueStudio.json');
  if(f==='srt'){
    let n=0;
    download('\uFEFF'+timing().rows.filter(r=>r.text).map(r=>++n+'\n'+Reel.fmtSrtTime(r.start)+' --> '+Reel.fmtSrtTime(r.end)+'\n'+r.text+'\n').join('\n'),'Rainy.srt','text/plain');
  }
}
