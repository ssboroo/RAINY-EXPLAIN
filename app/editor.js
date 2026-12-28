const $=id=>document.getElementById(id);
const cats=['Бүх ангилал','Бүтээгдэхүүн ба апп','Богино видео','AI ба технологи','Баримтат өгүүлэмж','Бизнес, түүх ба газрын зураг','Шинжлэх ухаан ба инженерчлэл','Сэтгэл зүй ба ном','Дүрслэл ба дизайн'];
const fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const screenCanvas=$('screen'),ctx=screenCanvas.getContext('2d',{alpha:false});
let data,importMap,selected,aspect='16:9',clock=0;
function cleanWords(s){return (s.toLowerCase().match(/[a-zа-яёөү0-9]+/g)||[]).map(w=>data.latin[w]||w)}
function classify(text){
  const scores=new Float64Array(data.catalog.length);
  for(const w of cleanWords(text)){
    if(w.length<2)continue;
    const terms=['='+w];
    for(const n of [3,4])for(let i=0;i<w.length+2-n;i++)terms.push(('^'+w).slice(i,i+n));
    for(let k of terms){
      let x=data.model[k];if(!x)continue;
      for(let i=1;i<x.length;i+=2)scores[x[i]]+=x[0]*x[i+1]*(k[0]==='='?1.65:1);
    }
  }
  let max=Math.max(...scores);
  return max>0?data.catalog[scores.indexOf(max)]:null;
}
function gallery(){
  const q=cleanWords($('search').value),cat=+$('cat').value;
  const rows=data.catalog.filter(r=>(!cat||r.cat===cat)&&q.every(w=>(r.title+' '+r.tags+' '+r.text).toLowerCase().includes(w)||/^\d+$/.test(w)&&+w===r.i));
  $('count').textContent=rows.length;
  const el=$('grid');el.replaceChildren();
  if(!rows.length){el.textContent='Загвар олдсонгүй.';return}
  for(let r of rows){
    let b=document.createElement('button');b.className='card';b.dataset.id=r.i;
    b.setAttribute('aria-pressed',r.i===selected?.i);
    const thumb=document.createElement('span');thumb.className='thumb';
    const [a,c,d]=r.colors;
    thumb.style.background='radial-gradient(ellipse at 68% 40%,'+d+' 0%,transparent 52%),linear-gradient(130deg,'+a+','+c+')';
    if(r.image){const img=new Image();img.alt='';img.loading='lazy';img.src='data:image/webp;base64,'+r.image;thumb.append(img)}
    let index=document.createElement('em');index.textContent=String(r.i).padStart(3,'0');thumb.append(index);
    let title=document.createElement('strong');title.textContent=r.title;b.append(thumb,title);
    b.onclick=()=>{if(!busy)choose(r)};
    let tile=document.createElement('div');tile.className='tile';
    let pick=button('+',()=>selectPick(r.i),'pick');pick.title='Сонгох · '+r.title;pick.dataset.pick=r.i;
    tile.append(b,pick);el.append(tile);
  }
  setPicks();
}
const native=location.hostname==='127.0.0.1'&&/^\/[a-f0-9]{48}\/$/.test(location.pathname);
const notice=msg=>{$('note').textContent=msg};
function status(msg){$('message').hidden=!msg;$('message').textContent=msg}
const pad=i=>String(i).padStart(2,'0');
let scenes=[],pos=0,active,sceneTime=0,asset,historyList=[],future=[],saveTimer,busy=false,abort=false,playing=false,runId=0,rev=0,previewAudio,previewURL,dirty=false;
let voiceTimes=null,glOk=false,screenPos=-1;
const limit=40;
async function api(route,body=null,extra={}){
  let r;
  try{r=await fetch(route,{method:'POST',body:typeof body==='string'||body instanceof Blob||body instanceof Uint8Array?body:body==null?null:JSON.stringify(body),headers:{'X-Rainy':'1',...extra}})}
  catch{throw Error('Дотоод програмтай холбогдсонгүй. Rainy Explain-ийг дахин нээнэ үү.')}
  if(!r.ok){let msg=await r.json().catch(()=>({}));throw Error(msg.error||'Дотоод ажиллагаа амжилтгүй боллоо.')}
  return ['samples','preview'].includes(route)?r:await r.json();
}
function report(e){console.error(e);notice(/[а-яөү]/i.test(e.message)?e.message:'Файлаа шалгаад дахин оролдоно уу.')}
function dimensions(){let s=$('size').value==='720p'?[1280,720]:$('size').value==='2160p'&&busy?[3840,2160]:[1920,1080];return aspect==='9:16'?s.reverse():s}
function project(){
  const opts={};
  for(let [k,d] of Object.entries(options))opts[k]=typeof d==='boolean'?$(k).checked:typeof d==='number'?+$(k).value:$(k).value;
  return {rainy:6,film,aspect,prompt:$('prompt').value,scenes,captions:$('captions').checked,pos,options:opts,manual,picks,media:usedMedia(scenes,bed,media),bed};
}
function persist(){
  clearTimeout(saveTimer);
  saveTimer=setTimeout(async()=>{
    try{let t=JSON.stringify(project());if(native)await api('draft',t);else localStorage.setItem('rainy-draft-2',t)}
    catch{notice('Автоматаар хадгалагдсангүй. «Төсөл хадгалах» дарна уу.')}
  },420);
}
function remember(){
  transitionMemo=null;
  historyList.push(snapshot());
  if(historyList.length>16)historyList.shift();
  future=[];
}
function timing(){
  const clips=[],rows=[];
  let f=0;
  if(film.solo){
    let frames=Math.max(1,Math.round((filmEnd()||5)*30)),duration=frames/30;
    return {frames,duration,clips:[{start:0,end:duration,dur:duration,cues:[0]}],rows:[{index:0,text:'',frames,start:0,end:duration}]};
  }
  scenes.forEach((s,i)=>{
    const start=f,lines=chunks(s.text,aspect==='16:9'?76:51);if(!lines.length)lines.push('');
    const count=Math.max(lines.length,Math.round(s.duration*30)),cues=[];
    lines.forEach((text,j)=>{
      let frames=voiceTimes?.[rows.length]||Math.floor(count*(j+1)/lines.length)-Math.floor(count*j/lines.length);
      cues.push(f/30);
      rows.push({index:i,text,frames,start:f/30,end:(f+frames)/30});f+=frames;
    });
    clips.push({start:start/30,end:f/30,dur:(f-start)/30,cues});
  });
  const n=Math.round(filmEnd()*30);
  if(n>f){rows.push({index:scenes.length-1,text:'',frames:n-f,start:f/30,end:n/30});f=n}
  return {rows,clips,frames:f,duration:f/30};
}
function reel(){
  const nav=$('reel'),p=timing();
  $('totalScenes').textContent=film.solo?'Клип · '+film.clips.length:'Үзэгдэл · '+scenes.length;
  const old=nav.scrollLeft;nav.replaceChildren();
  scenes.forEach((s,i)=>{
    let b=document.createElement('button');b.setAttribute('aria-pressed',i===pos);b.draggable=true;
    const img=s.kind==='photo'?s.photo:s.kind==='template'&&data.catalog[s.id-1]?.image?'data:image/webp;base64,'+data.catalog[s.id-1].image:'';
    if(img){
      let strip=document.createElement('i');strip.className='reelThumb';strip.style.backgroundImage='url("'+img+'")';b.append(strip);
    }
    const no=document.createElement('span'),l=document.createElement('b');l.textContent=s.title||modes[s.kind];no.textContent=pad(i+1)+'  ·  '+Number(p.clips[i].dur.toFixed(1))+' сек';
    b.append(no,l);b.onclick=()=>{focusId='';pane('scene');go(i)};
    b.ondragstart=e=>e.dataTransfer.setData('application/x-rainy',String(i));
    b.ondragover=e=>e.preventDefault();b.ondrop=e=>{e.preventDefault();let k=e.dataTransfer.getData('application/x-rainy');if(/^\d+$/.test(k))move(+k,i)};
    nav.append(b);
  });
  nav.scrollLeft=old;tracks(p);
  $('seek').max=p.duration;$('total').textContent=fmt(p.duration);
  $('back').disabled=pos===0;$('forward').disabled=pos===scenes.length-1;$('remove').disabled=scenes.length<2&&!focusClip();$('add').disabled=film.solo;
  $('undo').disabled=!historyList.length;$('redo').disabled=!future.length;
}
function panel(focus=true){
  const s=scenes[pos];selected=s.kind==='template'?data.catalog[s.id-1]:null;
  $('name').textContent=s.title||modes[s.kind];$('group').textContent=selected?String(selected.i).padStart(3,'0')+'   /   '+cats[selected.cat]:modes[s.kind];
  if(film.solo){$('group').textContent='Олон замт эвлүүлэг';$('name').textContent=$('projectName').value}
  $('sceneNo').textContent='Үзэгдэл '+pad(pos+1);
  $('script').value=s.text;$('title').value=s.title;$('duration').value=+s.duration.toFixed(2);$('kind').value=s.kind;
  $('length').textContent=s.text.length+' / 650';$('original').hidden=!selected;$('attach').hidden=s.kind!=='photo';
  $('wide').setAttribute('aria-pressed',aspect==='16:9');$('tall').setAttribute('aria-pressed',aspect==='9:16');
  for(let b of document.querySelectorAll('.card'))b.setAttribute('aria-pressed',+b.dataset.id===selected?.i);
  syncPanel();reel();
  if(focus&&!film.solo&&tab!=='clip')$('reel').children[pos]?.scrollIntoView({block:'nearest',inline:'nearest'});
}
function invalidate(){
  voiceTimes=null;
  if(previewURL)URL.revokeObjectURL(previewURL);
  previewURL=null;previewAudio=null;
}
function stop(){
  runId++;playing=false;previewAudio?.pause();
  $('play').textContent='▶';$('play').ariaLabel='Тоглуулах';$('listen').textContent='▷ Сонсох';
}
async function go(i,changed=false,focus=true){
  if(!scenes[i]||busy)return;
  stop();if(changed){invalidate();persist()}
  if(changed)transitionMemo=null;
  if(pos!==i||changed){dirty=false;chosen=-1}
  pos=i;panel(focus);
  const p=timing(),c=p.clips[pos];
  try{await paint(film.solo?0:c.start+Math.min(1.7,c.dur*.23),p)}catch(e){report(e);status('');$('export').disabled=false}
  $('play').dataset.first='1';
}
async function choose(row,keep=!!scenes[pos].custom||dirty||scenes[pos].kind!=='template'||!!scenes[pos].layers?.length){
  if(busy)return;
  remember();if(film.solo){film.solo=false;pane('scene')}let old=scenes[pos];
  if(keep){
    let hit=rankParts(old.text).find(x=>x.r.i===row.i);
    const first=!old.custom;
    scenes[pos]={...old,spatial:Space.retarget(old,row.i),custom:true,kind:'template',id:row.i,edits:{},part:segment(hit,old.text),hideLabels:true,
      title:first?shortTitle(old.text):old.title,autoTitle:first||old.autoTitle};
    bindCopy(scenes[pos]);chosen=-1;
  }else{scenes[pos]=item(row.text,'template',row.title,row.duration,row.i);chosen=-1}
  dirty=keep;
  await go(pos,true);
}
function changeSet(rows,index=0){
  if(!rows.length||rows.length>limit)throw Error('1–40 үзэгдэл оруулна уу. Том эхийг хэсэгчилнэ үү.');
  remember();film.solo=false;focusId='';scenes=rows;dirty=false;chosen=-1;pane('scene');return go(index,true);
}
function move(i,to){
  if(busy||!scenes[i]||!scenes[to])return;
  remember();scenes.splice(to,0,scenes.splice(i,1)[0]);go(to,true);
}
function restore(d){
  let files=usedMedia(d.scenes,d.bed,d.media||{});
  const restored=parseFilm(d.film);
  clearFilmCache();film=restored;selectBin(film.solo);syncClip();
  cache.clear();audioCache=null;bed=d.bed?.src?d.bed:null;media=files;
  manual=!!d.manual;picks=Array.isArray(d.picks)?d.picks.filter(i=>Number.isInteger(i)&&data.catalog[i-1]).slice(0,limit):[];
  fields(readFields(d.options,options),options);chosen=-1;pane(film.solo?'clip':'scene');setPicks();
  scenes=d.scenes;aspect=d.aspect==='9:16'?'9:16':'16:9';
  $('prompt').value=d.prompt||'';$('captions').checked=d.captions!==false;
  dirty=false;return go(scenes[d.pos]?d.pos:0,true);
}
function undo(redo=false){
  let a=redo?future:historyList,b=redo?historyList:future;
  if(!a.length||busy)return;
  b.push(snapshot());restore(a.pop());
}
function cycleMedia(){
  const mark=++rev;$('sandbox').replaceChildren();asset=null;
  return mark;
}
async function imageOf(src){
  if(!src)return null;
  const img=new Image();img.src=src;
  try{await img.decode();return img}catch{return null}
}
async function visual(s){
  let row=data.catalog[s.id-1],id=s.kind==='template'?row.id:s.kind==='photo'?s.photo:s.kind;
  let light=$('simple').checked;
  if(asset&&asset.id===id&&asset.aspect===aspect&&asset.light===light)return asset;
  const key=cycleMedia();
  let now={id,aspect,light};
  if(s.kind==='template'&&!light&&HTMLScriptElement.supports?.('importmap')&&(glOk||!/WebGLRenderer|createPhysicalWorld|createThreeScene|getContext[(]['"]webgl/.test(data.scenes[row.id]))){
    status('Загвар нээж байна…');
    const frame=document.createElement('iframe');frame.tabIndex=-1;
    let init='('+installMongolian.toString()+')('+JSON.stringify({text:row.text,title:row.title})+','+JSON.stringify(aspect)+');';
    const hook="window.addEventListener('error',e=>window.sceneError=e.message||'module',true);window.addEventListener('unhandledrejection',e=>window.sceneError=String(e.reason));";
    const early='<script>'+hook+init+'</script><script type="importmap">'+importMap+'</script>';
    frame.srcdoc=data.scenes[row.id].replace('<head>',()=>'<head>'+early);
    $('sandbox').replaceChildren(frame);
    try{
      for(let n=0;n<390;n++){
        if(key!==rev)return;
        let win=frame.contentWindow;
        if(win?.sceneError)throw Error(win.sceneError);
        if(win?.READY&&win.STAGE?.renderCallback){
          now.stage=win.STAGE;break;
        }
        await wait(30);
      }
      if(!now.stage)throw Error('timeout')
    }catch(e){if(key!==rev)return;console.warn(row.id,e);$('sandbox').replaceChildren()}
  }
  if(!now.stage&&s.kind==='template'){
    now.lightMode=true;
    now.img=await imageOf(row.image?'data:image/webp;base64,'+row.image:'');
  }else if(s.kind==='photo')now.img=await imageOf(s.photo);
  if(key!==rev)return;
  status('');asset=now;return now;
}
function drawAt(t,p){
  const i=p.clips.findIndex(c=>c.end>t+1e-7);
  const k=i<0?scenes.length-1:i,s=scenes[k],clip=p.clips[k];
  const subt=p.rows.find(r=>r.end>t+1e-7)||p.rows.at(-1);
  active=s;clock=Math.min(p.duration,Math.max(0,t));
  let tau=Math.max(0,clock-clip.start),r=Reel.clamp(tau/clip.dur),part=s.part||[0,1];
  sceneTime=(part[0]+(part[1]-part[0])*r)*(data.catalog[s.id-1]?.duration||clip.dur);
  const [w,h]=dimensions();
  if(screenCanvas.width!==w||screenCanvas.height!==h){screenCanvas.width=w;screenCanvas.height=h}
  const mediaOnly=film.solo||clock>clip.end+.0001;
  let st=asset?.stage;Space.begin(s,tau);
  if(mediaOnly){
    ctx.fillStyle='#090a10';ctx.fillRect(0,0,w,h);composeFilm(clock,w,h);
    if(film.solo)Space.overlay(w,h);
    if(film.solo)for(let l of s.layers||[])drawLayer(l,tau,w,h);
  }else{
  baseStart(s,w,h);
  if(st){
    try{
      let win=st.canvas.ownerDocument.defaultView;
      win.rainyCopy=s.text;win.rainyEdits=s.edits||{};win.cleanType=!!s.hideLabels;win.seenLabels=new Set();
      win.rainFrame=Space.renderTemplate;
      try{st.seekTo(Math.min(st.meta.duration-.001,sceneTime))}finally{win.rainFrame=null}
      ctx.fillStyle=st.meta.bg;ctx.fillRect(0,0,w,h);
      for(const el of st.wrapper.querySelectorAll('canvas'))ctx.drawImage(el,0,0,w,h);
    }catch(e){asset.stage=null;asset.lightMode=true;st=null;console.warn(e)}
  }
  if(!st){
    if(s.kind==='designed')directorBG(s,tau,w,h);
    else if(['show','aurora'].includes(s.kind))paintShow(tau,w,h,s);
    else paintGraphic(s,tau,asset?.img,k);
  }
  finishFrame(s,tau,clip,w,h,subt);
  }
  if(!busy&&!preparingFX){
    if(k!==pos){pos=k;chosen=-1;panel();dirty=false}
    const screenX=clipOffset()+clock*pixels;
    $('playhead').style.left=screenX+'px';
    if(playing&&screenX>$('tracks').scrollLeft+$('tracks').clientWidth-12)$('tracks').scrollLeft=Math.max(0,screenX-$('tracks').clientWidth*.25);
    syncHandles();syncLabels();Space.ui();
    $('current').textContent=fmt(clock)+'.'+pad(Math.floor((clock+.000001)*30)%30);$('seek').value=clock;
    $('mode').textContent=asset?.lightMode?'Хөнгөн горим · загварын зураг, хөдөлгөөнт хугацаа, хадмал.':!glOk?'3D ашиглах боломжгүй. 2D горим идэвхтэй.':'';
  }
}
async function paint(t,p=timing()){
  const k=p.clips.findIndex(c=>c.end>t+1e-7);
  let s=scenes[k<0?scenes.length-1:k];
  let token=++paintToken;
  await prepareTransition(k,t,p,token);if(token!==paintToken)return false;
  const a=await visual(s);
  if(!a||a!==asset||token!==paintToken)return false;
  await Promise.all([prepareVisuals(s,t-p.clips[k<0?scenes.length-1:k].start),seekFilm(t),Space.prepare(s)]);
  if(token!==paintToken||a!==asset)return false;
  drawAt(t,p);$('play').disabled=false;$('seek').disabled=busy;$('export').disabled=false;return true;
}
function lock(b){
  busy=b;syncHandles();Space.hide();
  for(const el of document.querySelectorAll('aside,#panel,footer,.bar,.controls,#stage,header>*:not(#export)'))el.inert=b;
  $('export').querySelector('span').textContent=b?'Цуцлах':'Видео хадгалах';
  $('seek').disabled=b;
}
async function toggle(sound=false){
  if(playing){stop();return}
  if(busy)return;
  try{
    if(sound&&!previewAudio){
      lock(true);abort=false;notice('Монгол дуу бэлдэж байна…');
      let p=timing(),r=await api('preview',await soundPlan(p));
      if(abort){lock(false);notice('Цуцаллаа.');return}
      voiceTimes=r.headers.get('X-Frames').split(',').map(Number);
      previewURL=URL.createObjectURL(await r.blob());previewAudio=new Audio(previewURL);
      panel();lock(false);notice('Монгол дуу бэлэн боллоо.');
    }
    const p=timing();
    if(clock>=p.duration-.01||$('play').dataset.first==='1'||sound&&!film.clips.length)clock=sound||film.solo?0:p.clips[pos].start;
    if(Pro.startAt()!=null)clock=Math.min(p.duration,Pro.startAt());
    delete $('play').dataset.first;
    const token=++runId;playing=true;$('play').textContent='Ⅱ';$('play').ariaLabel='Зогсоох';
    const audio=sound?previewAudio:null;
    if(audio){audio.currentTime=clock;$('listen').textContent='Ⅱ Зогсоох';await audio.play()}
    const start=performance.now()/1000-clock;
    async function tick(){
      if(token!==runId)return;
      let t=Math.min(p.duration,Pro.stopAt(),audio?audio.currentTime:performance.now()/1000-start);
      try{await paint(t,p)}catch(e){stop();report(e);return}
      if(token!==runId)return;
      if(t>=Math.min(p.duration,Pro.stopAt())-.003||audio?.ended){stop();return}
      requestAnimationFrame(tick);
    }
    await tick()
  }catch(e){lock(false);stop();report(e)}
}
function progress(n){notice('Видео хадгалж байна · '+Math.min(100,Math.round(n*100))+'%')}
// Edge may defer HTMLCanvasElement.toBlob callbacks under heavy WebGL load.
// Read back a single JPEG on 3D scenes and yield after small frame batches.
async function captureJpeg(){
  if(active?.spatial?.adds?.length || asset?.stage?.glContainer?.childElementCount){
    const url=screenCanvas.toDataURL('image/jpeg',.95);
    if(!url.startsWith('data:image/jpeg;base64,'))throw Error('3D кадрыг уншиж чадсангүй.');
    const jpeg=atob(url.slice(url.indexOf(',')+1)),out=new Uint8Array(jpeg.length);
    for(let i=0;i<jpeg.length;i++)out[i]=jpeg.charCodeAt(i);
    return out;
  }
  const jpg=await new Promise(resolve=>screenCanvas.toBlob(resolve,'image/jpeg',.95));
  if(!jpg)throw Error('Дүрс бэлтгэхэд алдаа гарлаа.');
  return new Uint8Array(await jpg.arrayBuffer());
}
async function save(){
  if(busy){abort=true;return}
  stop();let original=pos;transitionMemo=null;lock(true);abort=false;$('folder').hidden=true;
  let job=null;
  try{
    let p=timing();
    if(mediaBusy||recording?.state==='recording')throw Error('Медиа оруулж эсвэл дуу бичиж дууссаны дараа хадгална уу.');
    if(p.rows.length>160||p.duration>900)throw Error('160 хэсэг, 15 минут хүртэлх видео хадгална.');
    if(native){
      notice($('voice').checked?'Монгол дуу үүсгэж байна…':'Видео бэлдэж байна…');
      if(!$('voice').checked){voiceTimes=null;p=timing()}
      const res=await api('begin',await soundPlan(p));
      job={'X-Job':res.token};voiceTimes=res.counts;p=timing();
      const fps=+$('fps').value,frames=p.frames*(fps/30);
      let group=[],bytes=0,first=0,beginTime=performance.now(),lastYield=beginTime;
      for(let i=0;i<frames&&!abort;i++){
        if(!await paint(i/fps,p))throw Error('Кадр зогслоо. Дахин оролдоно уу.');
        const block=await captureJpeg();
        group.push(block);bytes+=4+block.length;
        if(group.length>=10||bytes>=5e6||i===frames-1||performance.now()-lastYield>220){
          const buf=new Uint8Array(bytes),view=new DataView(buf.buffer);
          let offset=0;
          for(const part of group){view.setUint32(offset,part.length);buf.set(part,offset+4);offset+=4+part.length}
          let sent;
          for(let retry=0;retry<3;retry++){
            try{sent=await api('batch',buf,{...job,'X-Index':String(first)});break}
            catch(e){if(retry===2||abort)throw e;await wait(300*(retry+1))}
          }
          if(sent.accepted!==i+1)throw Error('Кадрын тоо зөрсөн байна.');
          group=[];bytes=0;first=i+1;lastYield=performance.now();
        }
        const elapsed=Math.max(.01,(performance.now()-beginTime)/1000),rate=(i+1)/elapsed;
        notice('Видео хадгалж байна · '+(i+1)+' / '+frames+' · '+Math.floor((i+1)*100/frames)+'%'+(elapsed>2?' · '+rate.toFixed(1)+' кадр/с · ~'+fmt(Math.max(0,(frames-i-1)/rate)):''));
      }
      if(!abort){notice('MP4 файлыг нэгтгэж байна…');let result=await api('finish',null,job);job=null;notice('Хадгаллаа · '+result.path);$('folder').hidden=false}
    }else{
      await paint(0,p);
      let movie=await encode(screenCanvas,p.duration,t=>paint(t,p),progress,()=>abort);
      if(movie&&!abort){download(movie,'Rainy-Explain.mp4');notice('MP4 бэлэн боллоо. Татсан файлуудаа шалгана уу.')}
    }
    if(abort)notice('Хадгалалтыг цуцаллаа.');
  }catch(e){report(e)}
  finally{if(job)await api('cancel',null,job).catch(()=>{});lock(false);await go(original)}
}
async function boot(){
  if(native){
    $('voiceWrap').hidden=false;$('listen').hidden=false;
    $('localLabel').textContent='Монгол · Офлайн';
    setInterval(()=>api('alive').catch(()=>notice('Програмыг дахин нээнэ үү.')),20000);
    window.addEventListener('pagehide',()=>{fetch('close',{method:'POST',headers:{'X-Rainy':'1'},keepalive:true}).catch(()=>{})});
  }else $('localLabel').textContent='Офлайн · Дуугүй';
  status('133 загвар ачаалж байна…');
  let stream=new Blob([Uint8Array.from(atob($('source').textContent.trim()),c=>c.charCodeAt(0))]).stream();
  data=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();
  $('source').remove();window.rainyGlossary=data.glossary;
  const imports={};
  for(let [key,src] of Object.entries(data.modules))imports[key]=URL.createObjectURL(new Blob([src],{type:'text/javascript'}));
  importMap=JSON.stringify({imports});
  let test=document.createElement('canvas').getContext('webgl2');
  glOk=!!test&&HTMLScriptElement.supports?.('importmap');test?.getExtension('WEBGL_lose_context')?.loseContext();
  $('simple').checked=false;
  await Space.load(imports);
  if($('embeddedFilm'))return bootPlayer();
  cats.forEach((s,i)=>$('cat').add(new Option(s,i)));
  $('cat').onchange=gallery;$('search').oninput=gallery;
  $('wide').onclick=$('tall').onclick=e=>{
    const a=e.currentTarget.textContent;
    if(a===aspect)return;remember();aspect=a;go(pos,true);
  };
  $('size').onchange=$('simple').onchange=()=>go(pos);
  $('captions').onchange=()=>{persist();paint(clock)};
  $('voice').onchange=()=>{stop();invalidate();reel()};
  $('original').onclick=()=>{if(selected){dirty=false;choose(selected,false)}};
  $('ai').onclick=async()=>{
    let row=rankParts($('script').value).find(x=>x.ok)?.r||data.catalog[10];
    if(!row)return notice('Сэдвээ монголоор дэлгэрүүлж бичнэ үү.');
    $('search').value='';$('cat').value=0;gallery();
    document.querySelector('.card[data-id="'+row.i+'"]').scrollIntoView({block:'nearest'});
    await choose(row,true);notice('Дотоод AI сонгосон загвар · '+row.title);
  };
  $('kind').onchange=()=>{
    let s=scenes[pos],kind=$('kind').value;
    if(kind==='photo'&&!s.photo){$('kind').value=s.kind;$('photo').click();return}
    remember();s.kind=kind;s.custom=true;delete s.part;if(kind!=='template')s.layers=s.layers?.filter(l=>l.role!=='copy');
    if(kind==='template'&&!s.id){s.id=rankParts(s.text).find(h=>h.ok)?.r.i||11;s.autoTitle=true;s.hideLabels=true}
    bindCopy(s);go(pos,true);
  };
  $('attach').onclick=()=>$('photo').click();
  $('photo').onchange=async()=>{
    let f=$('photo').files[0];$('photo').value='';
    if(!f)return;
    try{
      if(f.size>16e6||!['image/webp','image/jpeg','image/png'].includes(f.type))throw Error('16 МБ хүртэлх JPG, PNG, WebP зураг сонгоорой.');
      const img=await createImageBitmap(f),can=document.createElement('canvas');
      let k=Math.min(1,1920/Math.max(img.width,img.height));can.width=img.width*k;can.height=img.height*k;
      can.getContext('2d').drawImage(img,0,0,can.width,can.height);img.close();
      const str=can.toDataURL('image/jpeg',.89);
      if(new Blob([JSON.stringify(project()),str]).size>81e6)throw Error('Зургаа багасгаад дахин оруулна уу.');
      remember();scenes[pos].photo=str;scenes[pos].kind='photo';scenes[pos].layers=scenes[pos].layers?.filter(l=>l.role!=='copy');chosen=-1;go(pos,true);
    }catch(e){report(e)}
  };
  for(const id of ['script','title','duration']){
    const el=$(id);let recorded=false;
    el.onfocus=()=>recorded=false;
    el.oninput=()=>{
      if(!recorded){remember();recorded=true}
      stop();invalidate();const s=scenes[pos];
      if(id==='script'){s.text=el.value;refreshLinked(s);
        if(!s.custom){s.custom=true;s.hideLabels=true;s.autoTitle=true;$('hideLabels').checked=true}
        if(s.autoTitle){s.title=shortTitle(s.text);bindCopy(s);$('title').value=$('name').textContent=s.title}
        dirty=true;$('length').textContent=el.value.length+' / 650'}
      if(id==='title'){s.title=el.value;s.autoTitle=false;s.custom=true;let linked=s.layers?.find(l=>l.role==='copy'||l.role==='intro');if(linked)linked.layerText=s.title;$('name').textContent=s.title}
      if(id==='duration'&&el.value)stretch(s,+el.value);
      reel();const c=timing().clips[pos];
      paint(c.start+Math.min(.9,c.dur*.4));persist();notice('');
    };
    if(id==='script')el.onchange=syncPanel;
    if(id==='duration')el.onchange=()=>el.value=+scenes[pos].duration.toFixed(2)
  }
  $('generate').onclick=async()=>{
    try{
      const p=await aiPlan();
      $('prompt').scrollTop=0;
      await changeSet(p.rows);notice(p.desc+' · '+p.rows.length+' үзэгдэл');
    }catch(e){report(e)}
  };
  $('example').onclick=()=>{$('prompt').value='Зурвас далайг яаж гаталдаг вэ? Утаснаас илгээсэн зурвас сүлжээнд очно. Далайн ёроолын шилэн кабелиар гэрлийн дохио дамжина. Нөгөө эргийн сүлжээ дохиог найзын чинь утсанд хүргэнэ.';$('prompt').focus()};
  $('add').onclick=$('copy').onclick=e=>{
    if(scenes.length>=limit)return notice('Нэг төсөлд 40 хүртэл үзэгдэл нэмнэ.');
    remember();
    const s=e.currentTarget.id==='copy'?structuredClone(scenes[pos]):item('','motion','Шинэ үзэгдэл',5);
    scenes.splice(pos+1,0,s);dirty=false;go(pos+1,true);
  };
  $('remove').onclick=()=>{if(scenes.length>1){remember();scenes.splice(pos,1);go(Math.min(pos,scenes.length-1),true)}};
  $('back').onclick=()=>move(pos,pos-1);$('forward').onclick=()=>move(pos,pos+1);
  $('undo').onclick=()=>undo();$('redo').onclick=()=>undo(true);
  $('prompt').oninput=persist;
  $('play').onclick=()=>toggle(false);$('listen').onclick=()=>toggle(true);
  $('seek').oninput=()=>{stop();delete $('play').dataset.first;paint(+$('seek').value)};
  $('export').onclick=save;$('folder').onclick=()=>api('folder').catch(report);
  $('project').onclick=()=>{
    let raw=JSON.stringify(project());
    if(new Blob([raw]).size>86e6)return notice('Төслийн зураг хэт олон байна. Хэмжээг багасгана уу.');
    download(raw,($('projectName').value||'Rainy-Project')+'.rainy');notice('Төслийг хадгаллаа.');
  };
  $('format').onchange=()=>{sideFormat($('format').value);$('format').value=''};
  $('open').onclick=()=>$('file').click();
  $('file').onchange=async()=>{
    const file=$('file').files[0];$('file').value='';if(!file)return;
    try{
      const d=await readFile(file);
      if(!d.rows.length||d.rows.length>limit)throw Error('1–40 үзэгдэл бүхий зохиол сонгоно уу.');
      remember();await restore({...d,scenes:d.rows});notice('Уншлаа · '+d.rows.length+' үзэгдэл');
    }catch(e){report(e)}
  };
  bindStudio();bindFilm();bindFX();bindDirector();Space.bind();await Pro.bind();checkModel();
  let draft;
  try{
    const d=native?await api('draft'):JSON.parse(localStorage.getItem('rainy-draft-2')||'{}');
    if([2,3,4,5,6].includes(d.rainy)&&d.scenes?.length&&d.scenes.length<=limit)draft={...d,scenes:fromData(d)};
  }catch{notice('Хадгалсан төсөл уншигдсангүй. Шинэ төсөл нээлээ.')}
  gallery();
  if(draft){await restore(draft);notice('Сүүлчийн төслийг сэргээв.')}
  else{
    let r=data.catalog[86];
    scenes=[item(r.text,'template',r.title,r.duration,r.i)];await go(0,false,false);
  }
}
boot().catch(e=>{console.error(e);status('Студи нээгдсэнгүй. Microsoft Edge эсвэл Chrome-ийн шинэ хувилбараар нээнэ үү.')});
