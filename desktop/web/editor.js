'use strict';
const $=id=>document.getElementById(id), row=(tag,css='',txt='')=>{
  const node=document.createElement(tag);node.className=css;node.textContent=txt;return node;
};
const symbols={
  plus:'M12 5v14M5 12h14',minus:'M5 12h14',open:'M3 19V5h7l2 3h9v11zM3 12h18',
  save:'M4 3h13l4 4v14H4zM8 3v6h8V3M8 21v-8h9v8',
  export:'M4 14v6h16v-6M12 15V3M7 8l5-5 5 5',
  script:'M5 3h10l4 4v14H5zM9 9h3M9 13h6M9 17h5',
  photo:'M3 4h18v16H3zM4 17l6-6 4 4 3-3 4 4M15 8h1',
  audio:'M9 17V6l11-3v13M9 17a3 3 0 1 1-3-3h3M20 16a3 3 0 1 1-3-3h3',
  mic:'M9 6a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0zM5 11a7 7 0 0 0 14 0M12 18v3M9 21h6',
  stars:'M10 4l2.5 6.5L19 13l-6.5 2.5L10 22l-2.5-6.5L1 13l6.5-2.5zM19 1v6M16 4h6',
  delete:'M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7M14 10v7',
  copy:'M9 9h12v12H9zM15 6V3H3v12h3',play:'M6 4l13 8-13 8z',pause:'M6 5h4v14H6zM14 5h4v14h-4z',
  prev:'M5 5v14M19 5L9 12l10 7z',next:'M19 5v14M5 5l10 7-10 7z',
  full:'M3 9V3h6M15 3h6v6M3 15v6h6M15 21h6v-6',
  cc:'M2 5h20v14H2zM10 10H6v4h4M18 10h-4v4h4',
  sound:'M3 9h4l5-4v14l-5-4H3zM15 9q3 3 0 6M18 5q7 7 0 14',
  mute:'M3 9h4l5-4v14l-5-4H3zM16 9l6 6M16 15l6-6',
  undo:'M9 4L3 10l6 6M3 10h12a6 6 0 0 1 6 6v3',
  redo:'M15 4l6 6-6 6M21 10H9a6 6 0 0 0-6 6v3',
  wave:'M3 10v4M7 7v10M12 3v18M17 7v10M21 10v4',
  fit:'M3 5v14M21 5v14M7 12h10M10 9l-3 3 3 3M14 9l3 3-3 3',
  film:'M3 4h18v16H3zM7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4',
  type:'M4 8V5h16v3M12 5v14M9 19h6',reset:'M4 4v6h6M4 10a8 8 0 1 1 1 7'
};
function icon(node,key) {
  node.querySelector('svg')?.remove();
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 24 24');
  svg.innerHTML='<path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="'+symbols[key]+'"/>';
  node.prepend(svg);
}
document.querySelectorAll('[data-i]').forEach(b=>icon(b,b.dataset.i));
const on=(id,fn)=>$(id).onclick=fn;
function info(msg){$('status').textContent=msg}
window.addEventListener('unhandledrejection',e=>info(e.reason.message));
async function api(action,args){
  const result=await window.studio(action,args);
  if(result.error)throw Error(result.error);
  return result.data;
}
const undo=[], redo=[], audio=new Audio(), photos=new Map();
let cfg,doc,movie,idx=0,pos=0,playing=false,sound=true,prepared=null,saved='',timer=0,raf=0,clock=0,drag=-1;
const snap=()=>JSON.stringify(doc);
const basename=name=>name?.split(/[\\/]/).at(-1);
const selected=()=>doc.scenes[idx];
const px=f=>f/30*Number($('zoom').value);
const timestamp=f=>[Math.floor(f/1800),Math.floor(f/30)%60,f%30].map(v=>String(v).padStart(2,'0')).join(':');
const sec=f=>(f/30).toFixed(1)+' с';
const estimate=s=>Math.max(60,Math.round((s.subtitle.trim().split(/\s+/).length*13+22)*100/doc.speed));
const audioKey=()=>JSON.stringify([doc.voice,doc.speed,doc.music,doc.volume,doc.scenes.map(s=>[s.subtitle,s.record])]);
function dirty(){
  $('dirty').textContent=saved===snap()?'':'•';
  $('undo').disabled=!undo.length;$('redo').disabled=!redo.length;
}
window.onbeforeunload=e=>{if(doc && snap()!==saved){e.preventDefault();e.returnValue=true}};
function leave(){return snap()===saved || confirm('Хадгалаагүй өөрчлөлтөө орхих уу?')}
function mark(){
  pause();undo.push([snap(),idx]);if(undo.length>60)undo.shift();redo.length=0;
}
function historyMove(from,to){
  if(!from.length)return;
  pause();to.push([snap(),idx]);
  const [state,index]=from.pop();doc=JSON.parse(state);idx=index;refresh();
}
function updateMovie(){
  if(prepared && prepared.key!==audioKey()){
    prepared=null;audio.removeAttribute('src');audio.load();
  }
  movie={size:doc.size,icons:cfg.icons,fade:doc.fade,captions:doc.captions,
    scenes:doc.scenes.map((s,i)=>({...s,photo:photos.get(s.picture),frames:prepared?.lengths[i]??estimate(s)}))};
  Rainy.measure(movie);
}
function inspector(){
  const s=selected();
  $('heading').value=s.title;$('line').value=s.subtitle;
  $('effect').value=s.effect;$('color').value=s.accent;
  $('sceneTag').textContent='Үзэгдэл '+String(idx+1).padStart(2,'0');
  $('files').textContent=[basename(s.picture),basename(s.record)].filter(Boolean).join(' · ')||'Файл оруулаагүй';
  $('left').disabled=idx===0;$('right').disabled=idx===doc.scenes.length-1;
  $('remove').disabled=doc.scenes.length<2;
  for(const container of ['scenes','clips']){
    [...$(container).children].forEach((el,i)=>el.classList.toggle('selected',i===idx));
  }
}
function seek(frame,follow=false){
  pos=Math.min(movie.frames-1,Math.max(0,Math.round(frame)));
  const i=Rainy.paint($('video'),movie,pos);
  if(i!==idx){idx=i;inspector();$('scenes').children[i]?.scrollIntoView({block:'nearest'})}
  $('now').textContent=timestamp(pos);
  $('end').textContent='/ '+timestamp(movie.frames);
  $('needle').style.left=px(pos)+'px';
  const view=$('scroll');
  if(follow && (px(pos)>view.scrollLeft+view.clientWidth-12 || px(pos)<view.scrollLeft)){
    view.scrollLeft=Math.max(0,px(pos)-40);
  }
}
function select(i){
  pause();const s=movie.scenes[i];if(s)seek(s.start+(i?Math.min(movie.fade,s.frames-1):0),true);
}
function drop(el,i) {
  el.draggable=true;
  el.ondragstart=e=>{drag=i;e.dataTransfer.setData('text/plain',i);pause()};
  el.ondragover=e=>e.preventDefault();
  el.ondrop=e=>{e.preventDefault();move(drag,i);drag=-1};
  el.ondragend=()=>drag=-1;
  el.onclick=()=>select(i);
}
function tile(scene){
  const c=row('canvas');c.width=200;c.height=Math.round(200*doc.size[1]/doc.size[0]);
  Rainy.paint(c,movie,scene.start+Math.floor(scene.frames*.55));
  return c;
}
function cards(){
  const list=$('scenes');list.replaceChildren();
  movie.scenes.forEach((s,i)=>{
    const card=row('div','card'),body=row('div');
    body.append(row('b','',s.title||s.subtitle),row('small','',String(i+1).padStart(2,'0')+'   ·   '+sec(s.frames)+'   ·   '+(s.photo?'Зураг':cfg.effects[s.effect])));
    card.append(tile(s),body);drop(card,i);list.append(card);
  });
}
function tracks(){
  const ruler=$('ruler'),z=+$('zoom').value;
  const step=z<16?10:z<42?5:z<90?2:1;
  $('roll').style.width=(px(movie.frames)+40)+'px';
  ruler.replaceChildren();
  ruler.style.backgroundImage='repeating-linear-gradient(90deg,#565965 0 1px,transparent 1px '+z*step/5+'px)';
  ruler.style.backgroundSize='100% 3px';ruler.style.backgroundRepeat='no-repeat';ruler.style.backgroundPosition='bottom';
  for(let i=0;i<=movie.frames/30;i+=step){
    const label=row('span','',timestamp(i*30).slice(0,5));label.style.left=z*i+'px';ruler.append(label);
  }
  for(const id of ['clips','subs','speech','score'])$(id).replaceChildren();
  function clip(id,text,length){
    const el=row('div','clip',text);el.style.width=px(length)+'px';$(id).append(el);return el;
  }
  movie.scenes.forEach((s,i)=>{
    const film=clip('clips','',s.frames);
    const thumb=$('scenes').children[i].querySelector('canvas');
    film.style.backgroundImage='url('+thumb.toDataURL('image/jpeg',.86)+')';
    film.append(row('b','',String(i+1).padStart(2,'0')+'   '+sec(s.frames)));
    drop(film,i);
    clip('subs',s.subtitle,s.frames).onclick=()=>select(i);
    const speech=clip('speech',prepared?'':basename(s.record)||cfg.voices[doc.voice],s.frames);
    speech.onclick=()=>select(i);
    if(prepared){
      const wave=row('canvas');wave.width=288;wave.height=30;
      const g=wave.getContext('2d');g.fillStyle='#68ddca';
      prepared.peaks[i].forEach((v,j)=>{const h=Math.max(1,Math.sqrt(v)*30);g.fillRect(j*3,15-h/2,2,h)});
      speech.append(wave);
    }
  });
  if(doc.music)clip('score',basename(doc.music)+'   ·   '+doc.volume+'%',movie.frames);
  else {
    const b=row('button','','Хөгжим нэмэх');icon(b,'plus');b.onclick=()=>$('music').click();$('score').append(b);
  }
  $('timing').textContent=prepared?'Дуутай таарсан':'Тооцоолсон хугацаа';
  $('clips').children[idx]?.classList.add('selected');
  $('needle').style.left=px(pos)+'px';
}
function settings(){
  for(const field of ['title','voice','speed','fade','volume'])$(field).value=doc[field];
  $('size').value=doc.size.join(',');
  $('cc').classList.toggle('on',doc.captions);
  $('volText').textContent=doc.volume+'%';
  $('voiceNote').textContent=['Дотоод хоолой','Microsoft онлайн','Microsoft онлайн','Хэсэг бүрд бичлэг оруулна.'][doc.voice]||'Интернэтгүй монгол яриа';
  $('music').lastChild.textContent=doc.music?basename(doc.music).slice(0,18):'Хөгжим нэмэх';
  $('count').textContent=doc.scenes.length+'/60';
  $('details').textContent=doc.size.join(' × ')+'    ·    30 кадр/с';
}
function refresh(keep=false){
  updateMovie();
  const c=$('video');
  if(c.width!==doc.size[0]||c.height!==doc.size[1])[c.width,c.height]=doc.size;
  settings();cards();tracks();inspector();dirty();
  if(keep)seek(pos);else select(idx);
}
async function replace(data,isSaved=false) {
  if(!data)return;
  pause();photos.clear();
  for(const s of data.scenes)if(s.picture && !photos.has(s.picture))photos.set(s.picture,await api('image',s.picture));
  doc=data;idx=0;prepared=null;undo.length=redo.length=0;saved=isSaved?snap():'';
  updateMovie();await Rainy.preload(movie);refresh();fit();
}
function fit(){
  $('zoom').value=Math.min(240,Math.floor(($('scroll').clientWidth-40)*30/movie.frames));
  tracks();$('scroll').scrollLeft=0;
}
function pause(){
  playing=false;audio.pause();cancelAnimationFrame(raf);icon($('play'),'play');
}
async function work(label,action,args){
  $('workLabel').textContent=label;
  const bar=document.querySelector('progress');bar.removeAttribute('value');
  $('work').showModal();
  const poll=setInterval(async()=>{const v=await api('progress');if(v)bar.value=v},350);
  try{return await api(action,args)}
  finally{clearInterval(poll);$('work').close()}
}
async function exportFile(kind){
  pause();
  const name=await work('Экспорт хийж байна…','export',{doc,kind});
  if(name)info('Хадгаллаа · '+name);
}
async function prepare(){
  pause();
  const result=await work('Яриа боловсруулж байна…','prepare',{doc});
  if(!result)return false;
  const fraction=(pos-movie.scenes[idx].start)/movie.scenes[idx].frames;
  prepared={...result,key:audioKey()};
  audio.src=result.audio;audio.load();
  updateMovie();pos=movie.scenes[idx].start+fraction*movie.scenes[idx].frames;
  refresh(true);fit();info('Яриа болон дүрсийг таарууллаа.');return true;
}
async function play(){
  if(playing)return pause();
  if(sound&&!prepared){
    try{if(!(await prepare()))return}
    catch(error){info(error.message+' Дуугүй үзэх бол чанга яригчийг унтраана уу.');return}
  }
  if(pos>=movie.frames-1)seek(0);
  if(sound){audio.currentTime=pos/30;await audio.play()}
  playing=true;icon($('play'),'pause');clock=performance.now()-pos/.03;
  function frame(){
    if(!playing)return;
    const n=Math.floor(sound?audio.currentTime*30:(performance.now()-clock)*.03);
    if(n!==pos)seek(n,true);
    if(n>=movie.frames-1 || (sound&&audio.ended))pause();else raf=requestAnimationFrame(frame);
  }
  frame();
}
function move(i,j){
  if(i<0||i===j||j<0||j>=doc.scenes.length)return;
  mark();doc.scenes.splice(j,0,...doc.scenes.splice(i,1));idx=j;refresh();
}
async function suggest(all=false,useModel=false){
  const ref=doc;
  const res=useModel?await work('Qwen дүрслэл сонгож байна…','plan',{doc}):
    {scenes:await api('suggest',{title:doc.title,lines:doc.scenes.map(s=>s.subtitle)})};
  if(doc!==ref)return;
  mark();
  res.scenes.forEach((s,i)=>{
    if(all||i===idx){
      const target=doc.scenes[i];
      if(!useModel)target.title=s.title;
      target.effect=s.effect;target.accent=s.accent;target.icon=s.icon;
    }
  });
  refresh();info(res.model?'Qwen2.5 Coder дүрслэл сонголоо.':useModel?'Qwen холбогдсонгүй. Текстийн дүрмээр сонголоо.':'Текстийн дүрмээр сонголоо.');
}
function tab(name) {
  document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===name));
  document.querySelectorAll('.pane').forEach(p=>p.hidden=p.id!==name);
}
function editText(id,target,field){
  const input=$(id);
  input.onfocus=()=>{input.tracked=false};
  input.oninput=()=>{
    if(!input.tracked){mark();input.tracked=true}
    target()[field]=input.value.replace(/\n/g,' ');
    dirty();clearTimeout(timer);
    timer=setTimeout(()=>{
      updateMovie();cards();tracks();$('scenes').children[idx].classList.add('selected');
      const s=movie.scenes[idx];seek(s.start+Math.floor(s.frames*.38));
    },120);
  };
  input.onblur=async()=>{
    if(!input.tracked)return;
    clearTimeout(timer);
    const ref=doc;
    updateMovie();dirty();
    if(id!=='heading'){
      const hints=await api('suggest',{title:doc.title,lines:doc.scenes.map(s=>s.subtitle)});
      if(ref!==doc)return;
      doc.scenes.forEach((s,i)=>{if(hints[i])s.icon=hints[i].icon});
    }
    if(ref===doc)requestAnimationFrame(()=>{if(ref===doc&&!playing)refresh()});
  };
}
function bind(){
  document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));
  document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
  editText('title',()=>doc,'title');editText('heading',selected,'title');editText('line',selected,'subtitle');
  for(const field of ['voice','speed','volume','fade'])$(field).onchange=()=>{mark();doc[field]=+$(field).value;refresh()};
  $('volume').oninput=()=>$('volText').textContent=$('volume').value+'%';
  $('size').onchange=()=>{mark();doc.size=$('size').value.split(',').map(Number);refresh()};
  $('effect').onchange=()=>{mark();selected().effect=$('effect').value;selected().picture='';refresh()};
  $('color').onchange=()=>{mark();selected().accent=$('color').value;refresh()};
  on('undo',()=>historyMove(undo,redo));on('redo',()=>historyMove(redo,undo));
  on('left',()=>move(idx,idx-1));on('right',()=>move(idx,idx+1));
  on('remove',()=>{if(doc.scenes.length===1)return;mark();doc.scenes.splice(idx,1);idx=Math.min(idx,doc.scenes.length-1);refresh()});
  for(const id of ['add','copy'])on(id,()=>{
    if(doc.scenes.length>=60)return info('Нэг төсөлд 60 хүртэл үзэгдэл багтана.');
    mark();doc.scenes.splice(idx+1,0,id==='copy'?{...selected()}:{subtitle:'Шинэ яриа',title:'Шинэ хэсэг',effect:'particles',icon:'bulb',accent:'#71e5d1'});
    idx++;refresh();$('scenes').children[idx].scrollIntoView({block:'nearest'});
    if(id==='add')$('line').select();
  });
  on('play',play);on('previous',()=>select(idx-1));on('next',()=>select(idx+1));
  on('sound',()=>{pause();sound=!sound;icon($('sound'),sound?'sound':'mute');info(sound?'Яриатай тоглоно.':'Дуугүй тоглоно.')});
  on('full',()=>document.fullscreenElement?document.exitFullscreen():$('stage').requestFullscreen());
  $('stage').ondblclick=()=>$('full').click();
  on('cc',()=>{mark();doc.captions=!doc.captions;refresh(true)});
  on('fit',fit);$('zoom').oninput=tracks;
  for(const id of ['in','out'])on(id,()=>{$('zoom').value=+$('zoom').value*(id==='in'?1.25:.8);tracks();seek(pos,true)});
  const ruler=$('ruler');
  const scrub=e=>{pause();seek((e.clientX-ruler.getBoundingClientRect().left)*30/+$('zoom').value,true)};
  ruler.onpointerdown=e=>{ruler.setPointerCapture(e.pointerId);scrub(e)};
  ruler.onpointermove=e=>{if(ruler.hasPointerCapture(e.pointerId))scrub(e)};
  on('sync',prepare);on('prepare',prepare);
  on('cancel',()=>{api('cancel');$('workLabel').textContent='Цуцалж байна…'});
  $('work').oncancel=e=>{e.preventDefault();$('cancel').click()};
  for(const id of ['new','paste'])on(id,()=>{
    pause();$('idea').value=id==='new'?'':doc.title;
    $('scriptBody').value=id==='new'?'':doc.scenes.map(s=>s.subtitle).join('\n');
    $('importBox').showModal();
  });
  on('create',async()=>{
    let data;
    try{
      data=await api('new',{title:$('idea').value,script:$('scriptBody').value});
    }catch(e){
      const field=$('idea').value.trim() ? $('scriptBody') : $('idea');
      field.setCustomValidity(e.message);field.reportValidity();field.setCustomValidity('');
      return;
    }
    if(!leave())return;
    data.voice=doc.voice===3?data.voice:doc.voice;data.speed=doc.speed;data.size=doc.size;
    $('importBox').close();await replace(data);tab('script');
    info('Шинэ төсөл үүсгэлээ.');
    if(!$('useModel').hidden && $('autoPlan').checked)await suggest(true,true);
  });
  for(const id of ['open','code2'])on(id,async()=>{pause();if(leave()){await replace(await api(id),true);tab('script')}});
  for(const id of ['photo','record','music'])on(id,async()=>{
    pause();const path=await api(id);if(!path)return;
    if(id==='photo')photos.set(path,await api('image',path));
    mark();
    if(id==='music')doc.music=path;
    if(id==='record'){selected().record=path;doc.voice=3}
    if(id==='photo'){selected().picture=path;updateMovie();await Rainy.preload(movie)}
    refresh();
  });
  on('clearMusic',()=>{mark();doc.music='';refresh()});
  on('detach',()=>{mark();selected().picture='';selected().record='';refresh()});
  on('pull',async()=>{
    pause();
    if(await work('Qwen татаж байна…','pull')){
      $('model').textContent='Ollama · Дотоод загвар бэлэн';$('pull').hidden=true;
      $('useModel').hidden=false;$('plan').disabled=false;
    }
  });
  on('plan',()=>suggest(true,true));on('auto',()=>suggest(true));on('applyAuto',()=>suggest());
  on('save',async()=>{pause();const name=await api('export',{doc,kind:'rainy'});if(name){saved=snap();dirty();info('Хадгаллаа · '+name)}});
  for(const id of ['external','export'])on(id,()=>{
    pause();$('type').value=id==='external'?'zip':'mp4';$('type').onchange();$('exportBox').showModal();
  });
  $('type').onchange=()=>{
    $('exportNote').textContent=({html:'Дүрслэл, хадмал хадгалагдана. Яриаг тааруулсан бол тухайн хугацааг ашиглана.',
      'motion-canvas':'Motion Canvas 2D хөдөлгөөнт график, зураг, яриа, хөгжим, хадмал.',
      code2video:'Code2Video яриаг хэсэглэж, Qwen дүрслэл сонгоно. Manim хэсэг бүрийг зурна. Зураг орохгүй.',
      zip:'Засварлах эх төсөл, ярианы WAV, хадмал болон хугацааны мэдээлэлтэй багц үүсгэнэ.',
      wav:'Арын хөгжимгүй яриа болон SRT хадмал үүсгэнэ.',
      mp4:doc.size.join(' × ')+'  ·  30 кадр/с  ·  H.264 / AAC'})[$('type').value] || 'Сонгосон хөдөлгүүрийн бичвэр, өнгө, хугацааны загварыг ашиглана. Canvas эффект болон зураг орохгүй.';
  };
  on('start',()=>{
    $('exportBox').close();
    return exportFile($('type').value);
  });
  document.onkeydown=e=>{
    if(document.querySelector('dialog[open]'))return;
    if(e.ctrlKey&&['s','o'].includes(e.key.toLowerCase())){e.preventDefault();$(e.key.toLowerCase()==='s'?'save':'open').click();return}
    if(['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;
    const id=e.ctrlKey?({KeyZ:'undo',KeyY:'redo',KeyD:'copy'})[e.code]:({Space:'play',Delete:'remove'})[e.code];
    if(id){e.preventDefault();$(id).click()}
    if(e.code==='ArrowLeft'||e.code==='ArrowRight'){e.preventDefault();pause();seek(pos+(e.code==='ArrowLeft'?-1:1),true)}
  };
}
async function main(){
  cfg=await api('init');
  cfg.voices.forEach((v,i)=>$('voice').add(new Option(v,i)));
  for(let i=75;i<=130;i+=5)$('speed').add(new Option(i+'%',i));
  Object.entries(cfg.sizes).forEach(([k,v])=>$('size').add(new Option(k,v.join(','))));
  Object.entries(cfg.effects).forEach(([k,v])=>$('effect').add(new Option(v,k)));
  bind();await replace(cfg.doc,true);
  info('Таймлайн дээр үзэгдлээ чирж зөөнө. Зай авах товчоор тоглуулна.');
  const status=await api('status');
  const engines={'motion-canvas':'Motion Canvas',hyperframes:'HyperFrames',givemotion:'GiveMotion',manim:'Manim',code2video:'Code2Video + Qwen'};
  for(const [key,name] of Object.entries(engines)){
    if(status[key])$('type').add(new Option(name+' · MP4 + WAV + SRT',key));
    const button=row('button','',name);
    button.dataset.engine=key;
    button.append(row('b','',status[key]?'MP4 ↓':'Бэлэн биш'));
    button.disabled=!status[key];
    button.onclick=()=>exportFile(key);
    $('engines').append(button);
  }
  $('useModel').hidden=!status.local_qwen;
  $('plan').disabled=!status.local_qwen;
  $('pull').hidden=!status.ollama||status.local_qwen;
  $('model').textContent=status.bundled_qwen?'398 МБ · Дотоод загвар бэлэн':status.local_qwen?'Ollama · Дотоод загвар бэлэн':status.ollama?'Загварыг нэг удаа татахад интернэт хэрэгтэй.':'Дотоод загвар олдсонгүй. Офлайн суулгацыг дахин ажиллуулна уу.';
}
main();
