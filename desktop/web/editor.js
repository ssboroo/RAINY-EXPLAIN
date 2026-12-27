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
  type:'M4 8V5h16v3M12 5v14M9 19h6',reset:'M4 4v6h6M4 10a8 8 0 1 1 1 7',
  key:'M11.1 12a3.7 3.7 0 1 1-7.4 0 3.7 3.7 0 0 1 7.4 0M7.4 12a1.15 1.15 0 1 1-2.3 0 1.15 1.15 0 0 1 2.3 0M11.1 12H21.2M16.7 12v3.35M20.1 12v2.25',
  user:'M12 12a4 4 0 1 0-4-4 4 4 0 0 0 4 4zM4 20a8 8 0 0 1 16 0'
};
function icon(node,key) {
  node.querySelector('svg')?.remove();
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 24 24');
  svg.innerHTML='<path fill="none" stroke="currentColor" stroke-width="'+(key==='key'?'2':'1.8')+'" stroke-linecap="round" stroke-linejoin="round" d="'+symbols[key]+'"/>';
  node.prepend(svg);
}
document.querySelectorAll('[data-i]').forEach(b=>icon(b,b.dataset.i));
const on=(id,fn)=>$(id).onclick=fn;
function info(msg){$('status').textContent=msg}
window.addEventListener('unhandledrejection',e=>{const message=e.reason?.message||String(e.reason);info(message);console.error(message);window.rainyActionError=message});
async function api(action,args){
  const result=await window.studio(action,args);
  if(result.error)throw Error(result.error);
  return result.data;
}
const undo=[], redo=[], audio=new Audio(), photos=new Map();
let cfg,doc,movie,idx=0,pos=0,playing=false,sound=true,prepared=null,saved='',timer=0,raf=0,clock=0,drag=-1;
let previewStamp='',exportStamp='',workingPhase=0;
const snap=()=>JSON.stringify(doc);
const basename=name=>name?.split(/[\\/]/).at(-1);
const selected=()=>doc.scenes[idx];
const px=f=>f/30*Number($('zoom').value);
const timestamp=f=>[Math.floor(f/1800),Math.floor(f/30)%60,f%30].map(v=>String(v).padStart(2,'0')).join(':');
const sec=f=>(f/30).toFixed(1)+' с';
const estimate=s=>Math.max(60,Math.round((s.subtitle.trim().split(/\s+/).length*13+22)*100/(s.rate||doc.speed)));
const audioKey=()=>JSON.stringify([doc.voice,doc.speed,doc.profile,doc.pitch,doc.pause,doc.music,doc.volume,doc.scenes.map(s=>[s.subtitle,s.readAs,s.speaker,s.record,s.rate,s.gain,s.tone,s.cue])]);
function pipeline(){
  if(!doc)return;
  const signature=snap();
  const planned=doc.scenes.length>0&&doc.scenes.every(s=>s.explainerShot?.source===s.subtitle&&s.explainerShot?.style===doc.template);
  const done=exportStamp===signature?5:previewStamp===signature?4:planned?3:doc.scenes.length?2:0;
  const active=workingPhase||Math.min(5,done+1);
  document.querySelectorAll('#workflowStrip [data-phase]').forEach(node=>{
    const phase=+node.dataset.phase;
    node.classList.toggle('done',phase<=done);
    node.classList.toggle('active',phase===active);
  });
  const item=cfg?.templates?.find(t=>t.id===doc.template);
  $('styleBadge').textContent=item?.name||'AI · Автомат стиль';
  $('styleBadge').title=item?.name||'133 загвараас AI сонгоно';
}
function clearDock(){
  const el=$('renderedPreview');el.pause();
  if(el.hasAttribute('src')){el.removeAttribute('src');el.load()}
  el.hidden=true;$('closePreview').hidden=true;
}
function dirty(){
  pipeline();
  $('dirty').textContent=saved===snap()?'':'•';
  $('undo').disabled=!undo.length;$('redo').disabled=!redo.length;
}
window.onbeforeunload=e=>{if(doc && snap()!==saved){e.preventDefault();e.returnValue=true}};
function leave(){return snap()===saved || confirm('Хадгалаагүй өөрчлөлтөө орхих уу?')}
function mark(){
  pause();clearDock();undo.push([snap(),idx]);if(undo.length>60)undo.shift();redo.length=0;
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
    scenes:doc.scenes.map((s,i)=>({...s,glyph:s.symbol?glyph(s.symbol,s.accent):null,photo:photos.get(s.picture),frames:prepared?.lengths[i]??estimate(s)}))};
  Rainy.measure(movie);
}
function inspector(){
  const s=selected();
  if(!s){
    $('heading').value='';$('line').value='';$('visualPrompt').value='';
    $('sceneTag').textContent='Үзэгдэл алга';
    $('files').textContent='Файл оруулаагүй';
    $('left').disabled=$('right').disabled=$('remove').disabled=true;
    return;
  }
  layerControls(s);showKeys58(s);
  $('action58').value=s.action58||'';
  $('takeName').textContent=s.record?basename(s.record):'Микрофон эсвэл файл · энэ үзэгдэл';
  $('removeTake').disabled=!s.record;
  $('speaker').value=s.speaker??-1;
  $('speakerLabel').textContent='Үзэгдэл '+(idx+1)+' · '+cfg.voices[speaker(s)];
  $('readAs').value=s.readAs||'';$('readAs').disabled=speaker(s)===cfg.recordVoice&&!s.aiReading;
  $('visualPrompt').value=s.visualPrompt||'';
  $('heading').value=s.title;$('line').value=s.subtitle;
  $('renderer').value=s.renderer||'';
  $('model3d').value=s.model3d||'auto';$('effect').value=s.effect;$('color').value=s.accent;
  $('sceneTag').textContent='Үзэгдэл '+String(idx+1).padStart(2,'0');
  $('files').textContent=[basename(s.picture),basename(s.record)].filter(Boolean).join(' · ')||'Файл оруулаагүй';
  $('left').disabled=idx===0;$('right').disabled=idx===doc.scenes.length-1;
  $('remove').disabled=doc.scenes.length<2;
  for(const container of ['scenes','clips']){
    [...$(container).children].forEach((el,i)=>el.classList.toggle('selected',i===idx));
  }
}
function seek(frame,follow=false){
  if(!movie.scenes.length){
    pos=0;
    Rainy.paint($('video'),movie,0);
    $('now').textContent=timestamp(0);
    $('end').textContent='/ '+timestamp(0);
    $('needle').style.left='0px';
    return;
  }
  pos=Math.min(movie.frames-1,Math.max(0,Math.round(frame)));
  const i=Rainy.paint($('video'),movie,pos);
  paintLayer($('video'),movie.scenes[i],true);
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
  paintLayer(c,scene);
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
    for(const [t] of s.camera||[]){
      const diamond=row('i','keyDot');diamond.style.left='clamp(5px,'+t+'%,calc(100% - 6px))';diamond.title=t+'%';film.append(diamond);
    }
    drop(film,i);
    clip('subs',s.subtitle,s.frames).onclick=()=>select(i);
    const speech=clip('speech',prepared?'':(speaker(s)===cfg.recordVoice&&basename(s.record))||cfg.voices[speaker(s)],s.frames);
    speech.onclick=()=>select(i);
    if(prepared){
      const wave=row('canvas');wave.width=288;wave.height=30;
      const g=wave.getContext('2d');g.fillStyle='#BDE45A';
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
  for(const field of ['title','voice','speed','fade','volume','profile','pitch','pause'])$(field).value=doc[field];
  $('size').value=doc.size.join(',');
  $('cc').classList.toggle('on',doc.captions);
  $('volText').textContent=doc.volume+'%';
  $('voiceNote').textContent=doc.voice===cfg.recordVoice?'Хэсэг бүрд бичлэг оруулна.':(doc.voice<2?'Rainy · байгалийн хоолой, интернэтгүй үед Хоолой руу шилжинэ':'Rainy · интернэтгүй монгол яриа');
  $('music').lastChild.textContent=doc.music?basename(doc.music).slice(0,18):'Хөгжим нэмэх';
  $('count').textContent=doc.scenes.length+'/60';
  $('details').textContent=doc.size.join(' × ')+'    ·    30 кадр/с';
}
function refresh(keep=false){
  updateMovie();
  const c=$('video');
  if(c.width!==doc.size[0]||c.height!==doc.size[1])[c.width,c.height]=doc.size;
  settings();cards();tracks();inspector();dirty();
  $('emptyStart').hidden=!!doc.scenes.length;
  $('stageEmpty').hidden=!!doc.scenes.length;
  if($('templates')&&!$('templates').hidden)renderTemplates();
  if(!doc.scenes.length){seek(0);return}
  if(keep)seek(pos);else select(idx);
}
async function replace(data,isSaved=false) {
  if(!data)return;
  pause();
  const next=new Map(),pics=new Map();
  for(const s of data.scenes){
    for(const u of s.underlays||[])if(u.asset&&!next.has(u.asset))next.set(u.asset,await media(u.asset));
    if(s.picture&&!pics.has(s.picture))pics.set(s.picture,await work('Зураг бэлдэж байна…','image',s.picture));
    if(s.asset&&!next.has(s.asset))next.set(s.asset,await media(s.asset));
  }
  photos.clear();pics.forEach((v,k)=>photos.set(k,v));layers=next;
  doc=data;idx=0;prepared=null;previewStamp='';exportStamp='';clearDock();undo.length=redo.length=0;saved=isSaved?snap():'';
  updateMovie();await Rainy.preload(movie);refresh();fit();
}
function fit(){
  $('zoom').value=Math.min(240,Math.floor(($('scroll').clientWidth-40)*30/Math.max(1,movie.frames)));
  tracks();$('scroll').scrollLeft=0;
}
function pause(){
  $('renderedPreview')?.pause();stopListening();activeVideo?.pause();playing=false;audio.pause();cancelAnimationFrame(raf);icon($('play'),'play');
}
async function work(label,action,args){
  $('workLabel').textContent=label;
  const bar=document.querySelector('progress');bar.removeAttribute('value');
  workingPhase=action==='new'?1:action==='explainerPlan'?3:action==='preview'?4:action==='export'?5:0;if(doc)pipeline();
  $('work').showModal();
  const poll=setInterval(async()=>{const v=await api('progress');if(v)bar.value=v},350);
  try{return await api(action,args)}
  finally{clearInterval(poll);$('work').close();workingPhase=0;if(doc)pipeline()}
}
async function exportFile(kind){
  pause();
  const name=await work('Экспорт хийж байна…','export',{doc,kind});
  if(name){if(kind==='explainer-video'||kind==='explainer-demo'||kind==='auto-film'){exportStamp=snap();pipeline()}info('Хадгаллаа · '+name);}
}
async function prepare(){
  pause();
  pause();audio.removeAttribute('src');audio.load();prepared=null;
  const result=await work('Яриа боловсруулж байна…','prepare',{doc});
  if(!result)return false;
  const fraction=(pos-movie.scenes[idx].start)/movie.scenes[idx].frames;
  prepared={...result,key:audioKey()};
  audio.src=result.audio;audio.load();
  updateMovie();pos=movie.scenes[idx].start+fraction*movie.scenes[idx].frames;
  refresh(true);fit();info('Яриа болон дүрсийг таарууллаа.');return true;
}
async function play(){
  if(!doc.scenes.length)return info('Эхлээд үзэгдэл нэмнэ үү.');
  if(playing)return pause();
  if(sound&&!prepared){
    try{if(!(await prepare()))return}
    catch(error){info(error.message+' Дуугүй үзэх бол чанга яригчийг унтраана уу.');return}
  }
  if(pos>=movie.frames-1)seek(0);
  if(sound){audio.currentTime=pos/30;await audio.play()}
  stopListening();playing=true;seek(pos);icon($('play'),'pause');clock=performance.now()-pos/.03;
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
  const draw=useModel&&$('useArt').checked&& !(/3[dд]|гурван хэмжээст/i.test(doc.title+' '+doc.scenes.map(s=>s.subtitle).join(' '))&&$('autoGeometry').checked);
  const geometry=$('autoGeometry').checked;
  const res=useModel?await work('Qwen дүрслэл сонгож байна…','plan',all?{doc,geometry}:{doc,index:idx,geometry}):
    {scenes:await api('suggest',{title:doc.title,lines:doc.scenes.map(s=>s.subtitle)})};
  if(doc!==ref)return;
  mark();
  res.scenes.forEach((s,i)=>{
    if(useModel&&!all)i=idx;
    if(all||i===idx){
      const target=doc.scenes[i];
      if(!useModel)target.title=s.title;
      if(s.action58&&s.action58!=='auto')target.action58=s.action58;
      if(s.camera)target.camera=s.camera;
      if(s.environment)target.environment=s.environment;
      if(s.model3d)Object.assign(target,{model3d:s.model3d,parts:structuredClone(s.parts)});
      target.effect=s.effect;target.accent=s.accent;target.icon=s.icon;
    }
  });
  refresh();
  if(draw&&(!geometry||res.scenes.some(s=>!s.model3d))){
    await generateMedia('art',all,true);
    return res;
  }
  if(res.created!==undefined){
    info((res.model?'AI':'Дүрэм')+' · 3D үүссэн '+res.created+' · Орлуулах дүрслэл '+res.failed);
    return res;
  }
  info(res.model?'Qwen3 дүрслэл сонголоо.':useModel?'Qwen холбогдсонгүй. Текстийн дүрмээр сонголоо.':'Текстийн дүрмээр сонголоо.');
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
    if(field==='subtitle'||field==='title')doc.templateMode='custom';
    dirty();clearTimeout(timer);
    timer=setTimeout(()=>{
      if(!doc.scenes.length)return;
      updateMovie();cards();tracks();$('scenes').children[idx]?.classList.add('selected');
      const s=movie.scenes[idx];if(s)seek(s.start+Math.floor(s.frames*.38));
    },120);
  };
  input.onblur=async()=>{
    if(!input.tracked)return;
    clearTimeout(timer);
    const ref=doc;
    updateMovie();dirty();
    if(id!=='heading'&&id!=='readAs'&&doc.scenes.length){
      const hints=await api('suggest',{title:doc.title,lines:doc.scenes.map(s=>s.subtitle)});
      if(ref!==doc)return;
      doc.scenes.forEach((s,i)=>{if(hints[i])s.icon=hints[i].icon});
    }
    if(ref===doc)requestAnimationFrame(()=>{if(ref===doc&&!playing)refresh()});
  };
}
// The preview uses a local muted proxy. The compositor reads the original media.
let layers=new Map(),activeVideo;
const names=['Сагс','Кофе','Машин','Ачааны машин','Пуужин','Гар утас','Гэр','Камер','Тусламж','Онгоц','Барилга','Дэлхий','Хүмүүс','Зоос','Чанга яригч','Байршил','Чийдэн','Хамгаалалт','Навч','Цүнх','Цаг','Өнгө','Процессор','Бэлэг','Хөгжим'];
const symbolLabel=key=>names[Object.keys(cfg.icons).indexOf(key)]||key;
function glyph(key,color){
  const mask=Rainy.mask(cfg.icons[key]);
  if(!mask)return;
  const c=row('canvas');c.width=mask.width;c.height=mask.height;
  const g=c.getContext('2d');g.drawImage(mask,0,0);g.globalCompositeOperation='source-in';
  g.fillStyle=color;g.fillRect(0,0,c.width,c.height);return c;
}
async function media(path){
  const url=await work('Медиа бэлдэж байна…','image',path);
  if(url.startsWith('data:')){
    const im=new Image();im.src=url;await im.decode();return im;
  }
  const clip=row('video');clip.loop=clip.muted=clip.playsInline=true;clip.preload='auto';
  await new Promise((done,fail)=>{
    clip.onloadeddata=done;clip.onerror=()=>fail(Error('Бичлэгийг урьдчилж харж чадсангүй.'));
    clip.src=url;
  });
  clip.onseeked=()=>{if(!playing&&activeVideo===clip)paintLayer($('video'),movie.scenes[Rainy.paint($('video'),movie,pos)])};
  return clip;
}
function paintLayer(canvas,s,live=false){
  for(const u of s.underlays||[])paintLayer(canvas,{...u,start:s.start,frames:s.frames,accent:s.accent},false);
  const im=s.symbol?(s.glyph||glyph(s.symbol,s.accent)):layers.get(s.asset);
  const video=im instanceof HTMLVideoElement;
  if(live){
    if(activeVideo!==im)activeVideo?.pause();
    activeVideo=video?im:null;
    if(video){
      const t=((pos-s.start)/30+(s.trimMs||0)/1000)%im.duration;
      if(!im.seeking&&Math.abs(im.currentTime-t)>(playing ? .14 : .016))im.currentTime=t;
      if(playing&&im.paused)im.play().catch(()=>{});
    }
  }
  if(!im||(video&&im.readyState<2))return;
  const w=canvas.width,h=canvas.height,iw=video?im.videoWidth:im.width,ih=video?im.videoHeight:im.height;
  const size=s.scale??24,k=Math.min(w/iw,h/ih)*size/100,anchor=s.anchor??2;
  const margin=Math.min(w,h)*Math.min(4,(100-size)/2)/100;
  let x=margin+(w-iw*k-margin*2)*(anchor%3)/2,y=margin+(h-ih*k-margin*2)*Math.floor(anchor/3)/2;
  if(s.endAnchor>=0){
    const t=canvas===$('video')?Math.max(0,Math.min(1,(pos-s.start)/Math.max(1,s.frames-1))):.55;
    const kf=[t,t*t*(3-2*t),t*t,1-(1-t)**2,(1-Math.cos(Math.PI*t))/2][s.ease??1];
    x+=(w-iw*k-margin*2)*(s.endAnchor%3-anchor%3)*kf/2;
    y+=(h-ih*k-margin*2)*(Math.floor(s.endAnchor/3)-Math.floor(anchor/3))*kf/2;
  }
  const g=canvas.getContext('2d');g.save();g.globalAlpha=(s.opacity??100)/100;
  g.drawImage(im,x,y,iw*k,ih*k);g.restore();
}
function layerControls(s){
  $('layerTools').hidden=!(s.asset||s.symbol);
  $('layerName').textContent=s.symbol?symbolLabel(s.symbol):basename(s.asset)||'';
  $('detach').disabled=!s.picture;$('unrecord').disabled=!s.record;
  [...$('anchors').children].forEach((b,i)=>b.classList.toggle('on',i===(s.anchor??2)));
  for(const key of ['scale','opacity']){
    $(key).value=s[key]??(key==='scale'?24:100);
    $(key+'Text').textContent=$(key).value+'%';
  }
}
function bindLayers(){
  const positions=['Зүүн дээд','Дээд төв','Баруун дээд','Зүүн төв','Гол','Баруун төв','Зүүн доод','Доод төв','Баруун доод'];
  positions.forEach((name,i)=>{
    const b=row('button');b.title=name;b.setAttribute('aria-label',name);
    b.onclick=()=>{mark();selected().anchor=i;refresh(true)};$('anchors').append(b);
  });
  for(const key of ['scale','opacity']){
    const el=$(key);
    el.oninput=()=>{
      if(!el.tracking)mark();el.tracking=true;
      selected()[key]=movie.scenes[idx][key]=+el.value;
      $(key+'Text').textContent=el.value+'%';seek(pos);dirty();
    };
    el.onchange=()=>{el.tracking=false;refresh(true)};
  }
  on('clearLayer',()=>{mark();Object.assign(selected(),{symbol:'',asset:''});refresh(true)});
  on('asset',async()=>{
    pause();tab('media');const path=await api('asset');if(!path)return;
    layers.set(path,await media(path));mark();Object.assign(selected(),{asset:path,symbol:''});refresh(true);
  });
  on('chooseSymbol',()=>{
    pause();$('symbols').replaceChildren();
    for(const key of Object.keys(cfg.icons)){
      const b=row('button');b.title=symbolLabel(key);b.setAttribute('aria-label',b.title);
      b.append(glyph(key,selected().accent));
      b.onclick=()=>{mark();Object.assign(selected(),{symbol:key,asset:''});$('symbolsBox').close();refresh(true)};
      $('symbols').append(b);
    }
    $('symbolsBox').showModal();
  });
}
const audition=new Audio();
function listenButton(running){
  $('listen').textContent=running?'Зогсоох':'Хоолой сонсох';icon($('listen'),running?'pause':'play');
}
function stopListening(){
  audition.pause();listenButton(false);$('sampleInfo').hidden=true;
}
async function listen(){
  if(!audition.paused)return stopListening();
  pause();tab('audio');$('listen').scrollIntoView({block:'nearest'});
  const result=await work('Сонгосон яриаг бэлдэж байна…','listen',{doc,index:idx});
  if(!result)return;
  const {url,seconds,peaks}=result;
  const g=$('wave').getContext('2d');
  function waveform(){
    g.clearRect(0,0,384,32);
    peaks.forEach((p,i)=>{
      const h=Math.max(2,Math.sqrt(p)*32);
      g.fillStyle=i/96<=audition.currentTime/seconds?'#54e6d2':'#566a7c';g.fillRect(i*4,16-h/2,3,h);
    });
    $('elapsed').textContent=audition.currentTime.toFixed(1)+' / '+seconds.toFixed(1)+' с';
  }
  audition.src=url;audition.ontimeupdate=waveform;audition.onended=()=>listenButton(false);
  await audition.play();waveform();$('sampleInfo').hidden=false;listenButton(true);
  $('sampleInfo').scrollIntoView({block:'nearest'});
  info('Үзэгдэл '+(idx+1)+' · '+cfg.voices[speaker(selected())]+' · '+seconds.toFixed(1)+' с');
}
function speaker(s){return s.speaker>=0?s.speaker:doc.voice}
function shortcuts(){
  const keys=[
    ['Ctrl+N','Шинэ төсөл','new'],['Ctrl+O','Төсөл нээх','open'],
    ['Ctrl+S','Төсөл хадгалах','save'],['Ctrl+E','Экспорт','export'],
    ['Ctrl+I','Давхарга оруулах','asset'],['Ctrl+Enter','Хоолой сонсох','listen'],
    ['Ctrl+Z','Буцаах','undo'],['Ctrl+Y','Дахих','redo'],
    ['Ctrl+D','Үзэгдэл хувилах','copy'],['Insert','Үзэгдэл нэмэх','add'],
    ['Delete','Үзэгдэл устгах','remove'],['Space','Тоглуулах, түр зогсоох','play'],
    ['←','Нэг кадр ухрах',()=>{pause();seek(pos-1,true)}],
    ['→','Нэг кадр ахих',()=>{pause();seek(pos+1,true)}],
    ['Shift+←','Өмнөх үзэгдэл','previous'],['Shift+→','Дараах үзэгдэл','next'],
    ['Home','Эхэнд очих',()=>{pause();seek(0,true)}],['End','Төгсгөлд очих',()=>{pause();seek(movie.frames-1,true)}],
    ['M','Дуу асаах, унтраах','sound'],['C','Хадмал солих','cc'],
    ['F','Бүтэн дэлгэц','full'],['F1','Товчлол харах','keys']
  ];
  const map=new Map();
  for(const [key,label,action] of keys){
    const line=row('div','row',label);line.append(row('kbd','end',key));$('bindings').append(line);
    map.set(key,typeof action==='function'?action:()=>$(action).click());
  }
  on('keys',()=>{pause();$('keysBox').showModal()});
  document.onkeydown=e=>{
    if(!doc||e.isComposing||e.altKey||e.metaKey||document.querySelector('dialog[open]'))return;
    const name=({ArrowLeft:'←',ArrowRight:'→'})[e.code]||e.code.replace(/^Key/,'');
    const key=(e.ctrlKey?'Ctrl+':'')+(e.shiftKey?'Shift+':'')+name;
    if(!map.has(key))return;
    if(e.target.matches('input,select,textarea')&&!['Ctrl+S','Ctrl+O','Ctrl+Enter','Ctrl+E','Ctrl+I','Ctrl+N','F1'].includes(key))return;
    e.preventDefault();if(!e.repeat||name==='←'||name==='→')map.get(key)();
  };
}

let reference='';
function packState(){
  $('cloneHere').disabled=$('cloneAll').disabled=!cfg.packs.voice;
  on('mcpConfig',async()=>info(await api('mcpConfig')));
}
async function generateMedia(pack,all=false,automatic=false){
  pause();
  if(!cfg.packs[pack])return;
  const args={pack,doc,automatic,index:all?null:idx};
  if(pack==='voice'){
    if(!reference||!$('ownVoice').checked){
      tab('audio');$('personalVoice').open=true;
      throw Error('Жишээ бичлэг, болон зөвшөөрөл шаардлагатай.');
    }
    if(all&&doc.scenes.some(s=>s.record)&&!confirm('Бүх үзэгдлийн яриаг солих уу? Эх файлууд хэвээр үлдэнэ.'))return;
    Object.assign(args,{reference,consent:true});
  }
  const results=await work(pack==='voice'?'Өөрийн өнгөөр монгол яриа үүсгэж байна…':'Шинэ дүрслэл зурж байна…','generateMedia',args);
  if(!results.length&&automatic)return;
  if(!results.length)return info('Зураггүй үзэгдэл алга. Энэ үзэгдлийг дахин зурахын тулд Шинэ зураг дарна уу.');
  if(pack==='art'){
    for(const [,path] of results)photos.set(path,await api('image',path));
  }
  mark();
  for(const [i,path,vectors] of results){
    const s=doc.scenes[i];
    if(pack==='voice')Object.assign(s,{record:path,speaker:cfg.recordVoice,aiReading:(s.readAs||s.subtitle).trim()});
    else Object.assign(s,{picture:path,aiArt:true,renderer:'',model3d:'auto',parts:[],vectors:vectors||s.vectors||[]});
  }
  updateMovie();await Rainy.preload(movie);refresh();
  if(pack==='voice')await listen();
  else info(results.length+' шинэ зураг үүсгэлээ.');
}
function setKey58([t,x,y,z]){
  $('at58').value=t;$('x58').value=x;$('y58').value=y;$('zoom58').value=z;
}
function showKeys58(s){
  const host=$('keys58');host.replaceChildren();
  setKey58(s.camera?.[0]||[0,0,0,110]);
  for(const k of s.camera||[]){
    const b=row('button','',k[0]+'%');
    b.onclick=()=>{pause();const sc=movie.scenes[idx];seek(sc.start+(sc.frames-1)*k[0]/100);setKey58(k)};
    host.append(b);
  }
  const paint=$('paints58');paint.replaceChildren();
  $('svg58').disabled=!s.vectors?.length;
  (s.vectors||[]).forEach((v,i)=>{
    const color=row('input');color.type='color';color.value=v.color;color.title='Давхарга '+(i+1);
    color.onchange=()=>{mark();v.color=color.value;refresh(true)};
    paint.append(color);
  });
}
function bindGeneration(){
  $('action58').onchange=()=>{mark();selected().action58=$('action58').value;refresh(true)};
  on('place58',()=>{
    const sc=movie.scenes[idx],t=Math.round(100*(pos-sc.start)/Math.max(1,sc.frames-1));
    const point=rainyCamera(selected().camera,t/100)||[0,0,0,110];
    setKey58([t,...point.slice(1).map(Math.round)]);
  });
  for(const id of ['key58','erase58'])on(id,()=>{
    pause();
    const inputs=['at58','x58','y58','zoom58'].map($);
    if(!inputs.every(el=>el.value!==''&&el.reportValidity()))return;
    const k=inputs.map(el=>el.valueAsNumber);
    const s=selected(),arr=(s.camera||[]).filter(p=>p[0]!==k[0]);
    if(id==='key58')arr.push(k);
    if(arr.length>32)return info('32 хүртэл цэг оруулна уу.');
    mark();s.camera=arr.sort((a,b)=>a[0]-b[0]);refresh(true);
    const sc=movie.scenes[idx];seek(sc.start+(sc.frames-1)*k[0]/100);setKey58(k);
  });
  on('svg58',async()=>{const name=await api('svg58',{vectors:selected().vectors});if(name)info(name)});
  on('vector58',async()=>{
    pause();const s=selected();
    const items=await work('Qwen вектор зурж байна…','vector58',{prompt:s.visualPrompt||s.subtitle});
    if(!s.aiArt&&s.parts?.length&&!confirm('3D загварыг вектор зургаар солих уу?'))return;
    if(!s.aiArt||!s.picture)await generateMedia('art');
    if(selected()!==s||!s.picture)return;
    mark();s.vectors=items;refresh(true);
  });
  packState();
  $('useArt').checked=$('newArt').checked=cfg.packs.art;
  $('newArt').onchange=()=>$('useArt').checked=$('newArt').checked;
  $('useArt').onchange=()=>$('newArt').checked=$('useArt').checked;
  $('refMic').hidden=!window.rainyMic;
  for(const [id,action] of [['refMic','referenceMic'],['refFile','reference'],['forgetVoice','clearReference']]){
    on(id,async()=>{
      pause();const path=await api(action);
      if(!path&&action!=='clearReference')return;
      reference=path||'';$('ownVoice').checked=false;
      $('refName').textContent=reference?basename(reference):'Бичлэг сонгоогүй';
    });
  }
  on('cloneHere',()=>generateMedia('voice'));on('cloneAll',()=>generateMedia('voice',true));
  on('makeArt',()=>generateMedia('art'));on('makeAllArt',()=>generateMedia('art',true));
  on('shapeText',async()=>{
    pause();
    const prompt=(selected().visualPrompt||selected().subtitle).trim();
    const parts=await work('Текстээс шинэ 3D гадаргуу зохиож байна…','sculpt',{prompt:prompt.slice(0,320)});
    mark();Object.assign(selected(),{model3d:'custom',parts,picture:'',aiArt:false,renderer:''});refresh();
    await watch('rainy-3d',idx);
  });
  editText('visualPrompt',selected,'visualPrompt');
}

function paintAccount(data){
  const email=data&&data.email||'';
  const until=data&&data.until||'';
  const kind=data&&data.kind||'';
  if($('accessNote'))$('accessNote').textContent=until;
  if($('licenseDot'))$('licenseDot').className='dot'+(kind?' '+kind:'');
  if($('licenseBuy'))$('licenseBuy').title=until?('Лиценз авах · '+until):'Лиценз авах';
  if($('accountBtn')){
    $('accountBtn').textContent=email?(email.length>22?email.slice(0,20)+'…':email):'Нэвтрэх';
    $('accountBtn').title=email||'Нэвтрэх';
    $('accountBtn').setAttribute('aria-label',email||'Нэвтрэх');
    $('accountBtn').classList.toggle('on',!!email);
    icon($('accountBtn'),'user');
  }
  if($('accountEmail'))$('accountEmail').textContent=email?('Gmail · '+email):'Google-ээр нэвтрээгүй';
  if($('accountPlan'))$('accountPlan').textContent=until;
  if($('accountGoogle'))$('accountGoogle').hidden=!!email;
  if($('accountSync'))$('accountSync').hidden=!email;
  if($('accountOut'))$('accountOut').hidden=!email;
  if($('licenseStatus'))$('licenseStatus').textContent=until;
  if($('licenseGmail'))$('licenseGmail').textContent=email?('Gmail · '+email):'Google-ээр нэвтрээгүй';
  if($('expires6')&&until)$('expires6').textContent=until;
  if($('gmail6'))$('gmail6').textContent=email?('Gmail · '+email):'Google-ээр нэвтрээгүй';
  if($('device6')&&data&&data.device)$('device6').value=data.device;
}
async function refreshAccount(){
  try{paintAccount(await api('license6'))}
  catch(error){paintAccount({until:error.message,kind:'expired'})}
}
function closeAccount(){
  if($('accountPop'))$('accountPop').hidden=true;
  if($('accountBtn'))$('accountBtn').setAttribute('aria-expanded','false');
}
async function openLicense(){
  closeAccount();
  await refreshAccount();
  $('licenseBox').showModal();
}
async function googleSignIn(){
  closeAccount();
  info('Google нэвтрэлт хүлээж байна…');
  paintAccount(await api('google6'));
  info('Google нэвтрэлт амжилттай.');
}
function bind(){
  bindGeneration();bindMesh58();
  $('license6').ontoggle=async()=>{
    if(!$('license6').open)return;
    await refreshAccount();
  };
  $('device6').onclick=()=>$('device6').select();
  on('licenseBuy',openLicense);
  on('accountBtn',async()=>{
    const open=$('accountPop').hidden;
    await refreshAccount();
    $('accountPop').hidden=!open;
    $('accountBtn').setAttribute('aria-expanded',open?'true':'false');
  });
  on('accountGoogle',googleSignIn);
  on('licenseGoogle',googleSignIn);
  on('accountSync',async()=>{
    paintAccount(await api('sync6'));
    info('Лиценз шинэчлэгдлээ.');
  });
  on('accountOut',async()=>{
    paintAccount(await api('logout6'));
    closeAccount();
    info('Гарлаа.');
  });
  on('licensePay',()=>api('wire6'));
  document.querySelectorAll('#licensePlans [data-plan]').forEach(button=>button.onclick=()=>{
    document.querySelectorAll('#licensePlans [data-plan]').forEach(item=>item.classList.toggle('on',item===button));
  });
  document.addEventListener('click',event=>{
    if(!$('accountBar')||$('accountBar').contains(event.target))return;
    closeAccount();
  });
  on('google6',googleSignIn);
  on('wire6',()=>api('wire6'));
  on('renew6',async()=>{
    const until=await api('renew6',{serial:$('token6').value.trim()});
    $('expires6').textContent='Хүчинтэй хугацаа • '+until;
    $('token6').value='';info('Лиценз шинэчлэгдлээ.');
  });
  bindCinema();bindLayers();shortcuts();on('listen',listen);
  editText('readAs',selected,'readAs');
  $('micTake').hidden=!window.rainyMic;
  on('micTake',async()=>{
    pause();
    const path=await api('microphone');
    if(!path)return;
    mark();Object.assign(selected(),{record:path,speaker:cfg.recordVoice,aiReading:''});prepared=null;refresh();await listen();
  });
  on('addTake',()=>$('record').click());
  on('removeTake',()=>$('unrecord').click());
  $('speaker').onchange=()=>{if(+$('speaker').value===cfg.recordVoice&&!selected().record){$('speaker').value=selected().speaker??-1;$('record').click();return}mark();selected().speaker=+$('speaker').value;refresh(true)};
  $('renderer').onchange=()=>{mark();selected().renderer=$('renderer').value;refresh()};
  $('profile').onchange=()=>{mark();doc.profile=$('profile').value;refresh(true)};
  document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));
  document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
  editText('title',()=>doc,'title');editText('heading',selected,'title');editText('line',selected,'subtitle');
  for(const field of ['speed','volume','fade','pitch','pause'])$(field).onchange=()=>{mark();doc[field]=+$(field).value;refresh()};
  $('voice').onchange=()=>{
    const v=+$('voice').value;
    if(v===cfg.recordVoice){$('voice').value=doc.voice;$('record').click();return}
    mark();doc.voice=v;
    for(const s of doc.scenes)if(s.speaker===cfg.recordVoice&&!s.record)s.speaker=-1;
    refresh();
  };
  $('volume').oninput=()=>$('volText').textContent=$('volume').value+'%';
  $('size').onchange=()=>{mark();doc.size=$('size').value.split(',').map(Number);refresh()};
  $('effect').onchange=()=>{mark();selected().effect=$('effect').value;selected().picture='';selected().aiArt=false;refresh()};
  $('color').onchange=()=>{mark();selected().accent=$('color').value;refresh()};
  on('undo',()=>historyMove(undo,redo));on('redo',()=>historyMove(redo,undo));
  on('left',()=>move(idx,idx-1));on('right',()=>move(idx,idx+1));
  on('remove',()=>{if(doc.scenes.length<2)return;mark();doc.scenes.splice(idx,1);idx=Math.min(idx,doc.scenes.length-1);refresh()});
  for(const id of ['add','copy'])on(id,()=>{
    if(doc.scenes.length>=60)return info('Нэг төсөлд 60 хүртэл үзэгдэл багтана.');
    if(id==='copy'&&!doc.scenes.length)return info('Эхлээд үзэгдэл нэмнэ үү.');
    mark();
    if(!doc.scenes.length){
      doc.scenes.push({subtitle:'Шинэ яриа',title:'Шинэ хэсэг',effect:'particles',icon:'bulb',accent:'#71e5d1'});
      idx=0;
    }else{
      doc.scenes.splice(idx+1,0,id==='copy'?{...selected()}:{subtitle:'Шинэ яриа',title:'Шинэ хэсэг',effect:'particles',icon:'bulb',accent:'#71e5d1'});
      idx++;
    }
    refresh();$('scenes').children[idx].scrollIntoView({block:'nearest'});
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
    $('templateChoice').value=doc.template?.startsWith('explainer:')?doc.template:'';
    $('importBox').showModal();
  });
  document.querySelectorAll('#exampleChips [data-idea]').forEach(chip=>{
    chip.onclick=()=>{
      $('idea').value=chip.dataset.idea;
      $('scriptBody').value=chip.dataset.script;
    };
  });
  on('create',async()=>{
    window.rainyActionError=null;
    let data;
    try{
      const auto=!$('useModel').hidden && $('autoPlan').checked;
      const script=$('scriptBody').value;
      const title=$('idea').value.trim();
      data=await work('Explainer skill · зохиол, стиль, үзэгдэл төлөвлөж байна…','new',{title,script,auto,template:$('templateChoice').value});
    }catch(e){
      info(e.message);console.error(e.message);window.rainyActionError=e.message;
      const field=$('idea').value.trim() ? $('scriptBody') : $('idea');
      field.setCustomValidity(e.message);field.reportValidity();field.setCustomValidity('');
      return;
    }
    if(!leave())return;
    data.voice=doc.voice===cfg.recordVoice?data.voice:doc.voice;for(const key of ['speed','pitch','profile','pause'])data[key]=doc[key];
    if(!/9\s*[:x]\s*16|16\s*[:x]\s*9|шорт|shorts|reels/i.test($('idea').value))data.size=doc.size;
    $('importBox').close();await replace(data);tab('script');
    info('Шинэ төсөл үүсгэлээ.');
    if(!$('useModel').hidden && $('autoPlan').checked){
      if($('autoFilm').checked)await watch('explainer-video',null,true);
    }
  });
  for(const id of ['open','code2'])on(id,async()=>{pause();if(leave()){await replace(await api(id),true);tab('script')}});
  for(const id of ['photo','record','music'])on(id,async()=>{
    pause();const path=await api(id);if(!path)return;
    if(id==='photo')photos.set(path,await work('Зураг бэлдэж байна…','image',path));
    mark();
    if(id==='music')doc.music=path;
    if(id==='record'){selected().record=path;selected().aiReading='';selected().speaker=cfg.recordVoice;prepared=null}
    if(id==='photo'){selected().renderer='';selected().picture=path;selected().aiArt=false;updateMovie();await Rainy.preload(movie)}
    refresh();
  });
  on('clearMusic',()=>{mark();doc.music='';refresh()});
  on('detach',()=>{mark();selected().picture='';refresh()});
  on('unrecord',()=>{mark();selected().record='';selected().aiReading='';if(selected().speaker===cfg.recordVoice)selected().speaker=-1;refresh()});
  on('pull',async()=>{
    pause();
    if(await work('Qwen татаж байна…','pull')){
      $('model').textContent='Ollama · Дотоод загвар бэлэн';$('pull').hidden=true;
      $('useModel').hidden=false;$('plan').disabled=false;
    }
  });
  on('plan',()=>skillPlan());on('auto',()=>skillPlan());on('applyAuto',()=>skillPlan());
  on('save',async()=>{pause();const name=await api('export',{doc,kind:'rainy'});if(name){saved=snap();dirty();info('Хадгаллаа · '+name)}});
  for(const id of ['external','export'])on(id,()=>{
    pause();$('type').value=id==='external'?'zip':doc.template?.startsWith('explainer:')?(doc.templateMode==='localized'?'explainer-demo':'explainer-video'):'explainer-video';$('type').onchange();$('exportBox').showModal();
  });
  $('type').onchange=()=>{
    $('tryVideo').hidden=['html','zip','wav'].includes($('type').value);
    $('exportNote').textContent=({html:'Дүрслэл, хадмал хадгалагдана. Давхарга болон дуу орохгүй.',
      'explainer-video':'Сонгосон хэв маягийн өнгө, Монгол яриа, хадмалтай шинэ видео. Загвар сонгоогүй бол Qwen автоматаар сонгоно.',
      'explainer-demo':'Монголчилсон эх дүрслэл, яриа, хадмал. Бүтэн орчуулгагүй загвар Монгол товч тайлбар ашиглана.',
      'auto-film':'Үзэгдэл тус бүрийн хөдөлгүүрийг AI табаас өөрчилнө. Дуу, хадмал тасралтгүй үргэлжилнэ.',
      'rainy-mix':'Тоон график, 2D зураг, 3D биетийг үзэгдэл бүрд автоматаар сонгоно.',
      'rainy-2d':'Хөдөлгөөнт вектор дүрс, тоон график, өөрийн зураг болон давхарга.',
      'rainy-3d':'Камер, гэрэлтэй 3D биет. Өөрийн зурагтай хэсгийг 2D хэлбэрээр харуулна.',
      'motion-canvas':'Motion Canvas 2D хөдөлгөөнт график, зураг, яриа, хөгжим, хадмал.',
      code2video:'Code2Video яриаг хэсэглэж, Qwen дүрслэл сонгоно. Manim хэсэг бүрийг зурна. Зураг орохгүй.',
      zip:'Засварлах эх төсөл, ярианы WAV, хадмал болон хугацааны мэдээлэлтэй багц үүсгэнэ. Давхарга орохгүй.',
      wav:'Арын хөгжимгүй яриа болон SRT хадмал үүсгэнэ.',
      mp4:doc.size.join(' × ')+'  ·  30 кадр/с  ·  H.264 / AAC'})[$('type').value] || 'Сонгосон хөдөлгүүрийн бичвэр, өнгө, хугацааны загварыг ашиглана. Canvas эффект болон зураг орохгүй.';
  };
  on('start',()=>{
    $('exportBox').close();
    return exportFile($('type').value);
  });
}
async function skillPlan(){
  if(!doc.scenes.length){info('Эхлээд Монгол зохиолоо оруулна уу.');return;}
  const result=await work('Explainer skill · 3D үзэгдэл төлөвлөж байна…','explainerPlan',{doc});
  if(!result)return;
  mark();doc.template=result.template;doc.templateMode='custom';
  result.shots.forEach((shot,i)=>{doc.scenes[i].explainerShot=shot;doc.scenes[i].effect=shot.effect});
  refresh(true);info('Explainer skill · '+result.shots.length+' үзэгдэл бэлэн');
}
async function main(){
  cfg=await api('init');
  for(const item of cfg.templates||[])$('templateChoice').add(new Option(item.name,item.id));
  $('templateSearch').oninput=renderTemplates;
  on('newFromStyle',()=>$('new').click());
  on('closePreview',clearDock);
  on('dockPreview',()=>{const src=$('watchVideo').getAttribute('src');if(src){$('watchBox').close();dockPreview(src)}});
  await refreshAccount();
  cfg.voices.forEach((v,i)=>{
    $('voice').add(new Option(v,i));
    $('speaker').add(new Option(v,i));
  });
  for(let i=-4;i<=4;i++)$('pitch').add(new Option((i>0?'+':'')+i+' хагас тон',i));
  for(const n of [0,6,10,15,24,30])$('pause').add(new Option(Number((n/30).toFixed(2))+' с',n));
  for(let i=75;i<=130;i+=5)$('speed').add(new Option(i+'%',i));
  Object.entries(cfg.sizes).forEach(([k,v])=>$('size').add(new Option(k,v.join(','))));
  Object.entries(cfg.effects).forEach(([k,v])=>$('effect').add(new Option(v,k)));
  bind();await replace(cfg.doc,true);bindPro();
  renderTemplates();
  on('emptyPrompt',()=>$('new').click());
  on('emptyTemplate',()=>tab('templates'));
  info(cfg.doc.scenes.length?'Таймлайн дээр үзэгдлээ чирж зөөнө. Зай авах товчоор тоглуулна.':'Шинэ төсөл. Санаа бичих, загвар сонгох, эсвэл үзэгдэл нэмнэ үү.');
  const status=await api('status');
  const engines={'explainer-video':'Explainer · Монгол видео','explainer-demo':'Explainer · Монгол эх загвар','rainy-mix':'AI · 2D + 3D','rainy-2d':'AI · 2D','rainy-3d':'AI · 3D','motion-canvas':'Motion Canvas',hyperframes:'HyperFrames',givemotion:'GiveMotion',manim:'Manim'};
  for(const [key,name] of Object.entries(engines)){
    if(status[key]&&!key.startsWith('explainer-'))$('renderer').add(new Option(name,key));
    if(status[key])$('type').add(new Option(name+' · MP4 + WAV + SRT',key));
    const button=row('button','',name);
    button.dataset.engine=key;
    button.append(row('b','',status[key]?'▶ Үзэх':'Бэлэн биш'));
    button.disabled=!status[key];
    button.onclick=()=>watch(key,idx);
    $('engines').append(button);
  }
  $('localBadge').dataset.ready=String(!!status.bundled_qwen);
  $('localBadge').title=status.bundled_qwen?'Qwen3 0.6B · суулгасан, офлайн':'Local загвар байхгүй';
  $('useModel').hidden=!status.bundled_qwen;
  $('plan').disabled=!status.bundled_qwen;
  $('pull').hidden=true;
  $('model').textContent=status.bundled_qwen?'523 МБ · Qwen3 0.6B · Explainer skill local найруулагч':status.local_qwen?'Ollama · Дотоод загвар бэлэн':status.ollama?'Загварыг нэг удаа татахад интернэт хэрэгтэй.':'Дотоод загвар олдсонгүй. Офлайн суулгацыг дахин ажиллуулна уу.';
}
let templateFilter='Бүгд';
function engineLabel(recipe){
  if(recipe==='explainer-video')return 'Explainer Video';
  if(recipe==='manim-explainer')return 'Manim';
  if(recipe==='hook-core-payoff'||recipe==='focus-week')return 'HyperFrames';
  if(recipe==='glow-atom'||recipe==='bars-3d'||recipe==='isometric')return '3D · Canvas';
  return 'Canvas';
}
function renderTemplates(){
  const grid=$('templateGrid');
  if(!grid)return;
  const items=cfg.templates||[];
  const filters=$('templateFilters');
  if(filters){
    const cats=['Бүгд',...new Set(items.map(item=>item.category))];
    filters.replaceChildren();
    for(const cat of cats){
      const pill=row('button','chip'+(templateFilter===cat?' on':''),cat);
      pill.type='button';
      pill.onclick=()=>{templateFilter=cat;renderTemplates()};
      filters.append(pill);
    }
  }
  const query=($('templateSearch')?.value||'').trim().toLocaleLowerCase();
  const shown=items.filter(item=>(templateFilter==='Бүгд'||item.category===templateFilter)&&(!query||[item.name,item.category,item.blurb,item.id].join(' ').toLocaleLowerCase().includes(query)));
  $('templateCount').textContent=shown.length+' / '+items.length+' загвар';
  grid.replaceChildren();
  for(const item of shown){
    const card=row('button','templateCard'+(doc&&doc.template===item.id?' on':''));
    card.type='button';
    card.dataset.template=item.id;
    const preview=row('div','templatePreview');
    preview.style.setProperty('--tone',item.accent||'#54e6d2');
    preview.dataset.ratio=item.size&&item.size[1]>item.size[0]?'9:16':'16:9';
    if(item.thumbnail){const picture=row('img');picture.src=item.thumbnail;picture.alt='';picture.loading='lazy';preview.append(picture)}
    preview.append(row('span','',item.size&&item.size[1]>item.size[0]?'9:16':'16:9'));
    const meta=row('div','templateMeta');
    meta.append(
      row('b','',item.name),
      row('small','',item.blurb),
      row('em','',item.category+' · '+item.scenes+' үзэгдэл')
    );
    const badges=row('div','templateBadges');
    badges.append(row('span','badge',item.format.replace(/\s+/g,' ')),row('span','badge',engineLabel(item.recipe)));
    if(item.license&&item.license!=='project')badges.append(row('span','badge',item.license));
    badges.append(row('span','badge',item.exactNarration?'Монгол бүтэн яриа':'AI орчуулга / товч тайлбар'));
    card.append(preview,meta,badges);
    card.onclick=async()=>{
      if(item.recipe==='explainer-video'){
        if(!doc.scenes.length){await replace(await api('template',{id:item.id}),false)}
        else{mark();doc.template=item.id;doc.templateMode='custom';refresh(true)}
        renderTemplates();
        info('Монгол загвар сонголоо · '+item.name+'. Энэ загвараар өөрийн видео үүсгэх боломжтой.');
        return;
      }
      if(!leave())return;
      const next=await api('template',{id:item.id});
      await replace(next,false);
      tab('script');
      info('Загвар хэрэглэлээ · '+item.name);
    };
    grid.append(card);
  }
}
let lastKind='auto-film',pieces=[];
function dockPreview(src){
  const video=$('renderedPreview');video.src=src;video.hidden=false;$('closePreview').hidden=false;video.play().catch(()=>info('Тоглуулах товчийг дарна уу.'));
}
async function watch(kind,index,dock=false){
  window.rainyActionError=null;
  pause();lastKind=kind;
  $('watchBox').close();$('exportBox').close();
  const label=[...$('type').options].find(o=>o.value===kind)?.textContent.split(' · MP4')[0]||kind;
  const src=await work(label+' · Видео бэлдэж байна…','preview',{doc,kind,index,previewSize:+$('previewSize').value});
  if(!src)return;
  if(kind==='explainer-video'||kind==='explainer-demo'||kind==='auto-film'){previewStamp=snap();pipeline()}
  if(dock){dockPreview(src);info('Монгол видео урьдчилсан үзлэг бэлэн.');return;}
  $('watchTitle').textContent=label+'  /  '+(index==null?'Бүх видео':'Үзэгдэл '+(index+1));
  const player=$('watchVideo');player.src=src;$('watchBox').showModal();
  player.onerror=()=>info('Видеог тоглуулж чадсангүй. Дахин бэлдэнэ үү.');player.play().catch(()=>info('Тоглуулах товчийг дарна уу.'));
}
function drawParts(){
  const list=$('partList');list.replaceChildren();
  pieces.forEach((p,i)=>{
    const box=row('div','part');
    const head=row('div','row',String(i+1)+' · '+(p[0]==='loft'?'Муруй гадаргуу':$('solid').querySelector('[value="'+p[0]+'"]').textContent));
    const color=$('material').cloneNode(true);color.removeAttribute('id');color.value=p[1];color.onchange=()=>p[1]=color.value;
    const del=row('button','','Хасах');del.onclick=()=>{pieces.splice(i,1);drawParts()};
    head.append(color,del);box.append(head);
    const grid=row('div','partGrid');
    if(p.length===8)p.push(0,0,0);
    const keys=['X','Y','Z','Өргөн','Өндөр','Гүн','X°','Y°','Z°'];
    if(p[0]==='loft')for(let j=1;j<=5;j++)for(const a of ['X','Z','Өргөн','Гүн'])keys.push(j+' · '+a);
    if(p[0]==='profile')for(let i=1;i<=8;i++)keys.push('Радиус '+i);
    keys.forEach((key,n)=>{
      const l=row('label','',key),v=row('input');v.type='number';v.step='any';v.min=n>=3&&n<=5?.001:-1000;v.max=n>=9?1:1000;if(n>=9)v.min=0;
      v.value=p[n+2]??0;v.oninput=()=>p[n+2]=v.valueAsNumber;l.append(v);grid.append(l)
    });
    box.append(grid);list.append(box)
  });
}
function bindCinema(){
  const options=(id,data)=>Object.entries(data).forEach(([k,v])=>$(id).add(new Option(v,k)));
  options('solid',{box:'Хайрцаг',sphere:'Бөмбөрцөг',cylinder:'Цилиндр',cone:'Конус',torus:'Цагираг',capsule:'Капсул',diamond:'Талст',tube:'Хоолой',profile:'Эргэлтийн биет'});
  options('material',{soil:'Хөрс',meadow:'Зүлэг',slate:'Хад',ochre:'Шаргал',green:'Шилмүүс',rose:'Ягаан',mint:'Ногоон',gold:'Алт',pearl:'Сувд',navy:'Хөх',coral:'Улаан',steel:'Ган',blue:'Цэнхэр',glass:'Шил'});
  on('oneAI',()=>skillPlan());
  on('oneWatch',()=>watch('explainer-video',idx));
  on('thisShot',()=>watch(lastKind,idx));on('allShots',()=>watch(lastKind,null));
  on('tryVideo',()=>watch($('type').value,null));
  on('saveFilm',()=>{$('watchBox').close();return exportFile(lastKind)});
  $('watchBox').onclose=()=>{const v=$('watchVideo');v.onerror=null;v.pause();v.removeAttribute('src');v.load()};
  $('model3d').onchange=()=>{
    const key=$('model3d').value;
    if(key==='custom'&&!selected().parts?.length){$('model3d').value=selected().model3d||'auto';$('build3d').click();return}
    mark();selected().renderer='';selected().model3d=key;if(key!=='auto')selected().picture='';refresh()
  };
  on('glb',async()=>{
    const model=selected().model3d,parts=selected().parts||[];
    if(!model||model==='auto')return info('Эхлээд 3D загвар сонгох эсвэл биет үүсгэнэ үү.');
    const name=await work('3D загвар хадгалж байна…','glb',{model,parts});
    if(name){if(kind==='explainer-video'||kind==='explainer-demo'||kind==='auto-film'){exportStamp=snap();pipeline()}info('Хадгаллаа · '+name);}
  });
  on('build3d',()=>{pause();$('brief').value=(selected().visualPrompt||selected().subtitle).slice(0,320);pieces=structuredClone(selected().parts||[]);drawParts();$('objectBox').showModal()});
  on('makeObject',async()=>{try{pieces=await work('3D биет зохиож байна…','model3d',{prompt:$('brief').value});drawParts()}catch(e){alert(e.message)}});
  on('appendPart',()=>{if(pieces.length>=192)return;pieces.push([$('solid').value,$('material').value,0,pieces.length,0,1,1,1,0,0,0,...($('solid').value==='profile'?[.5,.8,1,.95,.7,.4,.35,.44]:[])]);drawParts();$('partList').lastChild.scrollIntoView()});
  for(const id of ['commitParts','watchParts'])on(id,()=>{
    if(!pieces.length||pieces.some(p=>p.slice(2).some((v,i)=>!Number.isFinite(v)||Math.abs(v)>1000||(i>=3&&i<=5&&v<=0)||(i>=9&&(v<0||v>1)))))return alert('Эд анги болон хэмжээг шалгана уу.');
    mark();Object.assign(selected(),{renderer:'',parts:structuredClone(pieces),model3d:'custom',picture:''});$('objectBox').close();refresh();
    if(id==='watchParts')return watch('rainy-3d',idx)
  })
}
function bindPro(){
  const box=row('dialog'),nav=row('nav'),body=row('article'),note=row('output'),title=row('b');
  box.id='proBox';document.body.append(box);
  function button(parent,text,fn,style=''){
    const b=row('button',style,text);parent.append(b);
    b.onclick=async()=>{note.textContent='';b.disabled=true;try{await fn()}catch(e){note.textContent=e.message}finally{b.disabled=false}};
    return b;
  }
  box.append(title,nav,body,note);button(box,'Хаах',()=>box.close());
  let last=saved;
  setInterval(async()=>{
    if(!doc||snap()===saved||last===snap())return;
    const state=snap();
    try{await api('backup',JSON.parse(state));last=state}
    catch(e){info('Автомат хадгалалт амжилтгүй. '+e.message)}
  },30000);
  function field(name,values,value,lo=0,hi=100){
    const l=row('label','',name),input=row(values?'select':'input');
    if(values)for(const [v,k] of Object.entries(values))input.add(new Option(k,v));
    else Object.assign(input,{type:'number',min:lo,max:hi,required:true});
    input.value=value;l.append(input);body.append(l);return input;
  }
  const list=(a)=>Object.fromEntries(a.map((v,i)=>[i,v]));
  const anchors=list(['Зүүн дээд','Дээд','Баруун дээд','Зүүн','Төв','Баруун','Зүүн доод','Доод','Баруун доод']);
  const keys=['asset','symbol','scale','anchor','opacity','endAnchor','ease','trimMs'];
  const layer=s=>Object.fromEntries(keys.map(k=>[k,s[k]]));
  function apply(data){
    for(const el of body.querySelectorAll('input'))if(!el.reportValidity())return;
    mark();Object.assign(selected(),data);box.close();refresh(true);
  }
  function section(name,render){
    return button(nav,name,async()=>{
      for(const b of nav.children)b.classList.toggle('primary',b.textContent===name);
      body.replaceChildren();await render(selected());
    });
  }
  const first=section('Давхарга',s=>{
    const start=field('Эхлэх байрлал',anchors,s.anchor??2);
    const end=field('Дуусах байрлал',{'-1':'Хөдөлгөөнгүй',...anchors},s.endAnchor??-1);
    const ease=field('Хурд',list(['Жигд','Зөөлөн','Хурдасгах','Удаашруулах','Долгион']),s.ease??1);
    const paths=[[0,2],[2,0],[6,8],[8,6],[0,6],[6,0],[2,8],[8,2],[0,8],[8,0],[6,2],[2,6],[3,5],[5,3],[1,7],[7,1],[4,0],[4,8],[0,4],[8,4]];
    const path=field('Хөдөлгөөний зам',{'-1':'Өөрөө сонгох',...list(paths.map(([a,b])=>anchors[a]+' → '+anchors[b]))},-1);
    path.onchange=()=>{if(+path.value>=0)[start.value,end.value]=paths[+path.value]};
    start.onchange=end.onchange=()=>{path.value=-1};
    const trim=field('Бичлэгийн эхлэл · мс',null,s.trimMs??0,0,3600000);
    const scale=field('Хэмжээ · %',null,s.scale??24,10,100);
    const opacity=field('Тодрол · %',null,s.opacity??100,10,100);
    const values=()=>({anchor:+start.value,endAnchor:+end.value,ease:+ease.value,trimMs:+trim.value,scale:+scale.value,opacity:+opacity.value});
    button(body,'Хэрэглэх',()=>apply(values()),'primary');
    const back=s.underlays||[];
    if((s.asset||s.symbol)&&back.length<4&&!/\.(mp4|mov|mkv|webm|gif)$/i.test(s.asset))
      button(body,'Ард байрлуулж шинэ давхарга нээх',()=>apply({underlays:[...back,{...layer(s),...values()}],asset:'',symbol:'',endAnchor:-1,trimMs:0}));
    body.append(row('small','','Арын зураг · '+back.length+'/4. Урд талд зураг, дүрс эсвэл видео нэмж болно.'));
    back.forEach((u,i)=>{
      if(!/\.(mp4|mov|mkv|webm|gif)$/i.test(s.asset))
        button(body,'Урд гаргах · '+(u.symbol||basename(u.asset)),()=>{
          const next=back.filter((_,j)=>j!==i);
          if(s.asset||s.symbol)next.splice(i,0,layer(s));
          apply({...layer(u),underlays:next});
        });
      button(body,'Арилгах · '+(i+1),()=>apply({underlays:back.filter((_,j)=>j!==i)}));
    });
  });
  section('Таслах',s=>{
    const words=s.subtitle.trim().split(/\s+/);
    if(words.length<2||s.record||s.readAs||doc.scenes.length>=60){
      body.append(row('small','','Хоёроос олон үгтэй, бичлэг болон тусгай дуудлагагүй үзэгдэл сонгоно уу. Нийт 60 хүртэл үзэгдэл үүсгэнэ.'));return;
    }
    const scene=movie.scenes[idx];
    const count=field('Эхний хэсгийн үгийн тоо',null,Math.min(words.length-1,Math.max(1,Math.round(words.length*(pos-scene.start)/scene.frames))),1,words.length-1);
    const preview=row('small');body.append(preview);
    count.oninput=()=>{preview.textContent=words.slice(0,+count.value).join(' ')+'   /   '+words.slice(+count.value).join(' ')};
    count.oninput();
    button(body,'Хоёр үзэгдэл болгох',()=>{
      if(!count.reportValidity())return;
      const n=+count.value;
      mark();
      const next=JSON.parse(JSON.stringify(s));
      next.subtitle=words.slice(n).join(' ');next.cue=0;
      if(/\.(mp4|mov|mkv|webm|gif)$/i.test(s.asset))next.trimMs=Math.min(3600000,(s.trimMs||0)+Math.round(scene.frames*n/words.length*1000/30));
      s.subtitle=words.slice(0,n).join(' ');doc.scenes.splice(idx+1,0,next);box.close();refresh();
    },'primary');
  });
  section('Загвар',s=>{
    const effect=field('Үзэгдэл',cfg.effects,s.effect);
    const color=field('Өнгө',Object.fromEntries(['#71e5d1','#ffad65','#bea5ff','#83baff','#f897a8','#ffd84d','#32dd91','#fafafa','#ff7359','#37cfff'].map((v,i)=>[v,['Гаа','Улбар','Нил ягаан','Цэнхэр','Ягаан','Шар','Ногоон','Цагаан','Шүрэн','Хөх'][i]])), '#71e5d1');
    color.onchange=()=>{color.style.color=color.value};color.onchange();
    const layout=field('Давхаргын хөдөлгөөн',list(['Зүүнээс төв рүү','Доороос дээш','Баруунаас зүүн','Төвөөс баруун доош']),0);
    button(body,'Хэрэглэх',()=>{
      const [anchor,endAnchor,ease,scale]=[[3,4,1,30],[7,1,3,24],[5,3,0,32],[4,8,4,26]][+layout.value];
      apply({effect:effect.value,accent:color.value,anchor,endAnchor,ease,scale,symbol:s.asset?'':s.symbol||s.icon});
    },'primary');
    button(body,'Одоогийн хэв маягийг хадгалах',async()=>{
      await api('saveStyle',s);note.textContent='Энэ компьютерт хадгаллаа.';
    });
    button(body,'Миний хэв маягийг хэрэглэх',async()=>apply(await api('loadStyle')));
    body.append(row('small','','Одоогийн бичвэр болон зургийг хадгална. Хөдөлгөөн зөвхөн давхаргад үйлчилнэ.'));
  });
  section('3D',s=>{
    const kind=field('Биет',{vase:'Ваар',urn:'Домбо',tower:'Цамхаг',lamp:'Чийдэн',tree:'Мод',rocket:'Пуужин',wheel:'Дугуй',column:'Багана',block:'Барилга',stairs:'Шат'},'rocket');
    const n=field('Хувилбар · 1–100',null,1,1,100);
    button(body,'3D биет үүсгэх',async()=>apply({model3d:'custom',parts:await api('geometry',{kind:kind.value,n:+n.value})}),'primary');
    body.append(row('small','','AI · 3D горимоор урьдчилж үзнэ. Эд анги бүрийг 3D засварлагчаар өөрчилж болно.'));
  });
  section('Дуу',s=>{
    const gain=field('Ярианы түвшин · %',null,s.gain??100,0,180);
    const rate=field('Хурд',{0:'Төслийн хурд',...Object.fromEntries(Array.from({length:12},(_,i)=>[75+i*5,75+i*5+'%']))},s.rate??0);
    const tone=field('Өнгө · хагас тон',{9:'Төслийн өнгө',...Object.fromEntries(Array.from({length:9},(_,i)=>[i-4,i-4]))},s.tone??9);
    const cue=field('Эхлэлийн чимээ',list(['Чимээгүй','Нам','Өсөх','Буурах','Цохилт','Хонх','Дохио','Шилжилт','Салхи','Цуурай','Жингэнээ']),Math.ceil((s.cue||0)/50));
    const n=field('Хувилбар · 1–50',null,s.cue?(s.cue-1)%50+1:1,1,50);
    button(body,'Хэрэглэх',()=>apply({gain:+gain.value,rate:+rate.value,tone:+tone.value,cue:+cue.value?(+cue.value-1)*50+(+n.value):0}),'primary');
  });
  section('SVG сан',async s=>{
    const q=field('Англи нэрээр хайх',null,0);q.type='search';q.value='';q.placeholder='car, cloud, school';
    const color=field('Өнгө',null,0);color.type='color';color.value=s.accent;
    const gallery=row('div','wide gallery'),foot=row('footer','wide');
    body.append(gallery,foot);
    let serial=0;
    async function search(offset=0){
      const id=++serial,paint=color.value;
      const {items,count}=await api('searchIcons',{q:q.value,color:paint,offset});
      if(serial!==id)return;
      gallery.replaceChildren();foot.replaceChildren();
      for(const [key,url] of items){
        const b=button(gallery,'',async()=>{
          const path=await api('useIcon',{id:key,color:paint});
          box.close();layers.set(path,await media(path));mark();Object.assign(s,{asset:path,symbol:''});refresh(true);
        });
        b.title=key;const im=row('img');im.src=url;im.alt=key;b.append(im);
      }
      if(offset)button(foot,'Өмнөх',()=>search(offset-36));
      foot.append(row('small','',(count?offset+1:0)+'–'+(offset+items.length)+' / '+count));
      if(offset+36<count)button(foot,'Дараах',()=>search(offset+36));
    }
    q.oninput=color.onchange=()=>search();await search();
  });
  section('Сэргээх',async()=>{
    const items=await api('drafts');
    if(!items.length)body.append(row('small','','Өөрчлөлт орсон үед 30 секунд тутам хадгална. Сүүлийн 10 нооргийг эндээс сэргээнэ.'));
    for(const [id,name] of items)button(body,name,async()=>{if(leave()){const data=await api('recover',id);box.close();await replace(data)}},'wide');
  });
  on('pro',()=>{pause();title.textContent='Студи +   /   '+(idx+1)+' · '+selected().title;box.showModal();first.click()});
}
main();

function bindMesh58(){
  const box=$('vectorBox58'), canvas=$('mesh58'), g=canvas.getContext('2d'), layers=$('layer58');
  let shapes=[],n=0,dragPoint=-1;
  const active=()=>shapes[n];
  const draft=()=>({points:[[270,690],[500,220],[730,690]],color:'#34c8aa',dx:0,dy:0});
  function paint(){
    const W=canvas.width,H=canvas.height;
    g.clearRect(0,0,W,H);
    for(const p of shapes){
      g.beginPath();
      for(const [x,y] of p.points)g.lineTo(x*W/1000,y*H/1000);
      g.closePath();g.fillStyle=p.color;g.fill();
      if(p===active()){g.strokeStyle='white';g.lineWidth=2;g.stroke()}
    }
    for(const [x,y] of active().points){
      g.beginPath();g.arc(x*W/1000,y*H/1000,6,0,2*Math.PI);
      g.fillStyle='white';g.fill();g.strokeStyle='#17384b';g.stroke();
    }
  }
  function render(){
    layers.replaceChildren(...shapes.map((_,j)=>new Option('№ '+(j+1),j)));
    layers.value=n;
    $('fill58').value=active().color;$('dx58').value=active().dx;$('dy58').value=active().dy;
    $('downV58').disabled=n===0;$('upV58').disabled=n===shapes.length-1;
    $('delV58').disabled=shapes.length===1;$('addV58').disabled=shapes.length>=64;paint();
  }
  function point(e){
    const r=canvas.getBoundingClientRect();
    return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height].map(v=>Math.round(Math.min(1,Math.max(0,v))*1000));
  }
  function hit(e){
    const [x,y]=point(e);
    return active().points.findIndex(([a,b])=>Math.hypot((x-a)*canvas.width,(y-b)*canvas.height)<16000);
  }
  canvas.onpointerdown=e=>{if(e.button===0){dragPoint=hit(e);canvas.setPointerCapture(e.pointerId)}};
  canvas.onpointermove=e=>{if(dragPoint>=0){active().points[dragPoint]=point(e);paint()}};
  canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=()=>dragPoint=-1;
  canvas.ondblclick=e=>{
    const pts=active().points;
    if(pts.length>=64)return;
    const [x,y]=point(e);
    let best=Infinity,k=0;
    pts.forEach(([a,b],i)=>{
      const [c,d]=pts[(i+1)%pts.length],dx=c-a,dy=d-b;
      const u=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1)));
      const dist=Math.hypot(x-a-u*dx,y-b-u*dy);
      if(dist<best){best=dist;k=i}
    });
    pts.splice(k+1,0,[x,y]);paint();
  };
  canvas.oncontextmenu=e=>{e.preventDefault();const i=hit(e);if(i>=0&&active().points.length>3){active().points.splice(i,1);paint()}};
  layers.onchange=()=>{n=+layers.value;render()};
  $('fill58').oninput=e=>{active().color=e.target.value;paint()};
  for(const prop of ['dx','dy'])$(prop+'58').oninput=e=>{
    active()[prop]=Math.max(-1000,Math.min(1000,Math.round(+e.target.value||0)));
  };
  on('editVector58',()=>{
    pause();const s=selected();
    shapes=s.vectors?.length?structuredClone(s.vectors):[draft()];n=0;
    canvas.height=Math.round(canvas.width*doc.size[1]/doc.size[0]);
    canvas.style.backgroundImage=s.aiArt&&photos.has(s.picture)?'url('+photos.get(s.picture)+')':'none';
    render();box.showModal();
  });
  on('addV58',()=>{shapes.push(draft());n=shapes.length-1;render()});
  on('delV58',()=>{shapes.splice(n,1);n=Math.min(n,shapes.length-1);render()});
  for(const [id,step] of [['upV58',1],['downV58',-1]])on(id,()=>{
    const [item]=shapes.splice(n,1);n+=step;shapes.splice(n,0,item);render();
  });
  on('cancelV58',()=>box.close());
  on('applyV58',async()=>{
    if(![$('dx58'),$('dy58')].every(x=>x.reportValidity()))return;
    const s=selected();
    if(!s.aiArt&&(s.parts?.length||s.picture)&&!confirm('Энэ үзэгдлийн үндсэн дүрслэлийг вектор зургаар солих уу?'))return;
    box.close();
    if(!s.aiArt||!s.picture)await generateMedia('art');
    if(s===selected()&&s.picture){mark();s.vectors=structuredClone(shapes);refresh(true)}
  });
}
