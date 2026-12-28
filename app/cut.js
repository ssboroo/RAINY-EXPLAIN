// Absolute, frame-snapped clips. Time in media sources and project time are independent.
function blankFilm(solo=false){return {solo,pool:{},clips:[],markers:[],v:2,a:1,locks:{},mute:{}}}
let film=blankFilm(),focusId='',clipMedia=new Map(),samples=new Map(),thumbs=new Map(),pendingLink='',mediaBusy=false;
const snapFrame=x=>Math.round(x*30)/30;
const filmId=()=>'m'+crypto.randomUUID().replaceAll('-','');
const focusClip=()=>film.clips.find(c=>c.id===focusId);
const filmEnd=()=>Math.max(0,...film.clips.map(c=>c.start+c.len));
const hasFilm=()=>film.solo||film.clips.length||Object.keys(film.pool).length;
const clipOffset=()=>hasFilm()?91:0;
const sortedFilm=()=>film.clips.slice().sort((a,b)=>a.lane-b.lane);
const cpose={x:50,y:50,zoom:100,rot:0,alpha:100};
const clipDefault={...cpose,lane:1,start:0,len:5,off:0,speed:1,reverse:false,vol:100,mute:false,fadeIn:0,fadeOut:0,fit:'contain',smooth:true,flipX:false,flipY:false,mask:'rect',left:0,right:0,top:0,bottom:0,preset:'none',light:100,contrast:100,sat:100,blur:0,blend:'source-over',key:false,tint:'#00ff00',tolerance:95,text:'Шинэ бичвэр',font:61,color:'#ffffff',plate:true};
const ctl=k=>$('c'+k[0].toUpperCase()+k.slice(1));
const onAir=(c,t)=>!c.disabled&&t>=c.start-1e-7&&t<c.start+c.len-1e-7&&!film.mute[c.lane];
const mediaTime=(c,t)=>Pro.sample(c,t,1/30);
const envelope=(c,t)=>bound(Math.min(c.fadeIn?t/c.fadeIn:1,c.fadeOut?(c.len-t)/c.fadeOut:1),0,1);
function clipType(c){return c.src?film.pool[c.src]?.type:'text'}
function clipLabel(c){return c.src?film.pool[c.src]?.name:c.text}
function activeCam(c,t){
  const list=c.keys;
  if(!list.length)return c;
  let i=list.findIndex(p=>p.t>=t);
  if(i<0)return list.at(-1);if(i===0)return list[0];
  const a=list[i-1],b=list[i],u=bound((t-a.t)/Math.max(1e-6,b.t-a.t),0,1),k=c.smooth?u*u*(3-2*u):u;
  const pose={};for(let p in cpose)pose[p]=a[p]+(b[p]-a[p])*k;return pose;
}
function putKey(c,t){
  t=snapFrame(bound(t,0,c.len));
  const old=activeCam(c,t),p={t};for(let k in cpose)p[k]=old[k];
  c.keys=c.keys.filter(v=>Math.abs(v.t-t)>.016);c.keys.push(p);c.keys.sort((a,b)=>a.t-b.t);return p;
}
function validClipValue(k,x){
  const el=ctl(k),d=clipDefault[k];
  if(k==='lane')return Number.isInteger(x)&&x!==0&&Math.abs(x)<=10?x:1;
  if(typeof d==='boolean')return !!x;
  if(typeof d==='number')return Number.isFinite(+x)?bound(+x,+el.min,+el.max):d;
  if(el.tagName==='SELECT')return [...el.options].some(o=>o.value===x)?x:d;
  if(el.type==='color')return /^#[0-9a-f]{6}$/i.test(x)?x:d;
  return String(x).slice(0,500);
}
function parseFilm(raw){
  let f=blankFilm(!!raw?.solo);if(!raw)return f;
  for(let n of ['v','a'])f[n]=bound(Math.floor(+raw[n])||1,1,10);
  for(let k of ['locks','mute'])for(let n=-10;n<=10;n++)if(raw[k]?.[n])f[k][n]=true;
  for(let [key,m] of Object.entries(raw.pool||{})){
    if(!/^m[a-z0-9]{1,64}$/.test(key)||!['video','audio','image'].includes(m.type)||
      !(native&&/^[\da-f]{32}\.[a-z0-9]{2,5}$/.test(m.file)||/^data:(video\/(mp4|webm|quicktime)|image\/(png|jpeg|webp)|audio\/[\w.+-]+);base64,/i.test(m.data)))throw Error('Медиа санг Windows хувилбараар нээнэ үү.');
    f.pool[key]={name:String(m.name).slice(0,200),type:m.type,duration:bound(+m.duration||5,.033,86400),file:m.file&&/^[\da-f]{32}\.[a-z0-9]{2,5}$/.test(m.file)?m.file:null,data:m.data||''};
  }
  if(!Array.isArray(raw.clips)||raw.clips.length>500)throw Error('500 хүртэл клип нээнэ.');
  for(let src of raw.clips){
    const c={...clipDefault,id:filmId(),src:src.src||'',keys:[]};
    if(c.src&&!Object.hasOwn(f.pool,c.src))throw Error('Клипийн эх файл дутуу байна.');
    for(let k in clipDefault)c[k]=validClipValue(k,src[k]??clipDefault[k]);
    for(let a of (src.keys||[]).slice(0,500)){
      let p={t:bound(+a.t||0,0,900)};for(let k in cpose)p[k]=validClipValue(k,a[k]??c[k]);c.keys.push(p);
    }
    if(Number.isFinite(src.still))c.still=bound(src.still,0,86400);
    Pro.read(c,src);f.clips.push(c);
  }
  f.markers=(raw.markers||[]).filter(n=>Number.isFinite(n)&&n>=0&&n<=900).slice(0,500);
  return f;
}
function filmSource(m){return m.file?'media/'+m.file:m.data}
function clearFilmCache(){
  for(let p of clipMedia.values())p.then(el=>{if(el?.tagName==='VIDEO'){el.removeAttribute('src');el.load()}}).catch(()=>{});
  Pro.reset();clipMedia.clear();paintMedia.clear();thumbs.clear();samples.clear();focusId='';
}
function selectBin(v){
  closeFX();$('storyPane').classList.remove('libraryOnly');$('libTab').ariaPressed='false';
  $('storyPane').hidden=v;$('binPane').hidden=!v;
  $('storyBtn').setAttribute('aria-pressed',!v);$('binBtn').setAttribute('aria-pressed',v);
  if(v)drawBin();
}
function mediaElement(m){
  return new Promise((ok,bad)=>{
    let el=m.type==='image'?new Image():document.createElement(m.type);
    const error=()=>{clearTimeout(timer);bad(Error('Уншигдсангүй · '+m.name+' · Медиа сангаас дахин холбоно уу.'))};
    let timer=setTimeout(error,30000);
    el.onerror=error;el[m.type==='image'?'onload':'onloadeddata']=()=>{clearTimeout(timer);ok(el)};
    if(m.type!=='image'){el.preload='auto';el.playsInline=true;el.muted=true}
    el.src=filmSource(m);
  });
}
function clipElement(c){
  if(!clipMedia.has(c.id))clipMedia.set(c.id,mediaElement(film.pool[c.src]));
  return clipMedia.get(c.id);
}
async function decodeSamples(id){
  if(!samples.has(id)){
    const m=film.pool[id];
    samples.set(id,(async()=>{
      try{
        if(m.file){
          const response=await api('samples',{file:m.file});
          return new Int16Array(await response.arrayBuffer());
        }
        const bytes=await (await fetch(m.data)).arrayBuffer(),ac=new OfflineAudioContext(1,1,22050);
        let d=await ac.decodeAudioData(bytes),pcm=new Int16Array(Math.min(900*22050,d.length));
        for(let channel=0;channel<d.numberOfChannels;channel++){
          let values=d.getChannelData(channel);
          for(let i=0;i<pcm.length;i++)pcm[i]+=Math.round(bound(values[i],-1,1)*32766/d.numberOfChannels);
        }return pcm;
      }catch{return new Int16Array(0)}
    })());
  }
  return samples.get(id);
}
function drawWave(can,pcm,c){
  if(!pcm.length||!can.isConnected)return;
  const w=can.width=bound(Math.floor(c.len*pixels),48,1500),h=can.height=32,ct=can.getContext('2d');
  ct.fillStyle=c.mute?'#a3a4bb':'#7ef9d5';
  for(let x=0;x<w;x++){
    let peak=0;
    for(let j=0;j<32;j++){
      const i=Math.floor(mediaTime(c,(x+j/32)*c.len/w)*22050);
      peak=Math.max(peak,Math.abs(pcm[i]||0));
    }
    let height=bound(peak/18000*c.vol/100*h,1,h);ct.fillRect(x,(h-height)*.5,1,height);
  }
}
async function makeThumb(id,m){
  if(thumbs.has(id))return thumbs.get(id);
  let el=await mediaElement(m);if(m.type==='audio')return '';
  let can=document.createElement('canvas');can.width=240;can.height=135;
  let x=can.getContext('2d'),w=el.videoWidth||el.width,h=el.videoHeight||el.height,k=Math.min(240/w,135/h);
  x.drawImage(el,(240-w*k)/2,(135-h*k)/2,w*k,h*k);
  let thumb=can.toDataURL('image/jpeg',.78);thumbs.set(id,thumb);return thumb;
}
function drawBin(){
  let grid=$('binGrid');grid.replaceChildren();
  for(let [id,m] of Object.entries(film.pool)){
    let row=document.createElement('div');row.className='binItem';
    let b=button(m.name,()=>addSource(id)),pic=document.createElement('span');
    pic.className='assetName';pic.textContent=m.type==='audio'?'Аудио':'…';
    b.prepend(pic);b.draggable=true;b.title=m.name;
    b.ondragstart=e=>e.dataTransfer.setData('application/x-film',id);
    if(m.type!=='audio')makeThumb(id,m).then(src=>{let img=new Image();img.src=src;img.draggable=false;pic.replaceWith(img)}).catch(()=>pic.textContent='Дахин холбоно уу');
    let tag=document.createElement('small');tag.textContent=m.type==='image'?'Зураг':fmt(m.duration);tag.style.pointerEvents='none';
    row.append(b,tag,button('×',()=>{
      if(film.clips.some(c=>c.src===id))return notice('Энэ файлыг ашиглаж буй клипийг эхлээд хасна уу.');
      remember();delete film.pool[id];drawBin();update();
    },'minus'),button('Дахин холбох',()=>{pendingLink=id;$('relinkFile').click()},'link'));
    grid.append(row);
  }
}
async function ingest(files,relink='',auto=true){
  if(busy||mediaBusy||!files.length)return;
  mediaBusy=true;stop();selectBin(true);
  try{
    for(let file of files){
      const type=file.type.split('/')[0];
      if(!['video','audio','image'].includes(type)||!file.size||file.size>2e9)throw Error('2 ГБ хүртэлх видео, дуу эсвэл зураг сонгоно уу.');
      if(relink&&type!==film.pool[relink]?.type)throw Error('Ижил төрлийн файл сонгоно уу.');
      notice('Уншиж байна · '+file.name);
      const m={name:file.name,type};
      if(native)m.file=(await api('store',file)).file;
      else{
        if(file.size>55e6||JSON.stringify(project()).length+file.size*1.34>81e6)throw Error('Том файлыг Windows хувилбарт нээнэ үү.');
        m.data=await fileData(file);
      }
      const el=await mediaElement(m);m.duration=type==='image'?5:Number.isFinite(el.duration)?el.duration:5;
      const id=relink||filmId();remember();
      film.pool[id]=m;
      if(relink)clearFilmCache();
      if(type!=='audio')await makeThumb(id,m);
      drawBin();invalidate();reel();persist();
      if(relink)await jump(clock);
      else if(film.solo&&auto)addSource(id);
      if(type!=='image')decodeSamples(id).then(pcm=>{
        if(!pcm.length&&type==='audio')notice('Дуу тайлагдсангүй. WAV эсвэл MP3 сонгоно уу.');
      });
    }
    notice(relink?'Файлыг дахин холболоо.':film.solo?'Замд нэмлээ. Клипээ сонгож засна уу.':'Медиа сангаас клипээ доод зам руу чирнэ үү.');
  }catch(e){report(e)}finally{mediaBusy=false}
}
function newFilm(){
  remember();
  restore({film:blankFilm(true),scenes:[item('','motion','Шинэ эвлүүлэг',5)],options:{...options,voice:false,projectName:'Миний эвлүүлэг'}});
  selectBin(true);pane('clip');notice('Файлуудаа оруулаарай. Бичлэгүүдийг дарааллаар нь байрлуулна.');
}
function fitClip(c){
  c.start=snapFrame(bound(c.start,0,900-1/30));
  c.len=snapFrame(bound(c.len,1/30,900-c.start));
  c.off=Math.max(0,c.off);
}
function changedFilm(c,at=clock){
  Pro.single(c);transitionMemo=null;delete $('play').dataset.first;
  invalidate();stop();focusId=c?.id||'';chosen=-1;pane('clip');syncClip();reel();persist();jump(at);
}
function addSource(src,lane,at){
  const m=film.pool[src];if(!m||busy)return;
  lane=lane??(m.type==='audio'?-1:1);
  if(film.locks[lane]||(lane<0)!==(m.type==='audio'))return notice('Тохирох, түгжээгүй замыг сонгоно уу.');
  let start=at??Math.max(0,...film.clips.filter(c=>c.lane===lane).map(c=>c.start+c.len));
  if(start>=900||film.clips.length>=500)return notice('15 минут, 500 клип хүртэл эвлүүлнэ.');
  remember();let c={...clipDefault,id:filmId(),src,lane,keys:[],start,len:m.duration,zoom:lane>1?45:100};
  fitClip(c);film.clips.push(c);changedFilm(c,c.start+Math.min(.08,c.len/2));
}
function addFilmText(){
  if(film.clips.length>=500)return;
  remember();film.v=Math.max(film.v,2);
  const c={...clipDefault,id:filmId(),src:'',keys:[],lane:film.v,start:clock,len:Math.max(1/30,Math.min(4,timing().duration-clock)),y:75};
  fitClip(c);film.clips.push(c);changedFilm(c,c.start);$('cText').select();
}
function selectFilmClip(c,at){
  Pro.single(c);stop();focusId=c.id;chosen=-1;pane('clip');syncClip();reel();
  jump(at??(onAir(c,clock)?clock:c.start+Math.min(.15,c.len/2)));
}
function sliceClip(c,a,b){
  const copy=structuredClone(c),first=activeCam(c,a),last=activeCam(c,b);
  copy.start=c.start+a;copy.len=b-a;copy.off+=c.speed*(c.reverse?c.len-b:a);
  Pro.slice(c,copy,a,b);
  if(copy.keys.length){
    let point=(p,t)=>Object.fromEntries([['t',t],...Object.keys(cpose).map(k=>[k,p[k]])]);
    copy.keys=[point(first,0),...c.keys.filter(k=>k.t>a&&k.t<b).map(k=>({...k,t:k.t-a})),point(last,b-a)];
  }
  fitClip(copy);return copy;
}
function doCut(action){
  let c=focusClip();if(!c||busy)return;
  if(film.locks[c.lane])return notice('Зам түгжээтэй байна.');
  const t=snapFrame(clock-c.start);
  if(action==='split'&&(t<.032||t>c.len-.032))return notice('Клипийн дотор таслах кадраа сонгоно уу.');
  if(action==='audio'&&clipType(c)!=='video')return;
  if(!['delete','reset'].includes(action)&&film.clips.length>=500)return;
  remember();
  if(action==='delete'){film.clips.splice(film.clips.indexOf(c),1);changedFilm(null);return}
  if(action==='reset'){Object.assign(c,{hue:0,scaleMask:100,sizeMask:100,angleMask:0,xMask:0,yMask:0,reverseMask:false});for(let k of [...Object.keys(cpose),'light','contrast','sat','blur','preset','blend','key','flipX','flipY','fit','mask','left','top','bottom','right'])c[k]=clipDefault[k];c.keys=[];changedFilm(c);return}
  let next=structuredClone(c);
  if(action==='split'){
    next=sliceClip(c,t,c.len);next.fadeIn=0;
    Object.assign(c,sliceClip(c,0,t),{fadeOut:0});
  }else if(action==='audio'){
    let n=1;while(n<=10&&(film.locks[-n]||film.clips.some(k=>k.lane===-n&&k.start<c.start+c.len&&k.start+k.len>c.start)))n++;
    if(n>10)return notice('Дууны зам дүүрсэн байна.');
    film.a=Math.max(n,film.a);next.lane=-n;next.mute=false;c.mute=true;
  }else if(action==='freeze'){
    next.still=mediaTime(c,bound(t,0,c.len));next.start=clock;next.len=2;next.mute=true;
    let n=c.lane+1;
    while(n<=10&&(film.locks[n]||film.clips.some(v=>v.lane===n&&v.start<clock+2&&v.start+v.len>clock)))n++;
    if(n>10)return notice('Дүрсний сул зам олдсонгүй.');
    film.v=Math.max(film.v,n);next.lane=n;next.keys=[];
  }else next.start=c.start+c.len;
  next.id=filmId();fitClip(next);film.clips.push(next);changedFilm(next,next.start);
}
function syncClip(){
  const c=focusClip();$('clipProps').hidden=!c;$('clipEmpty').hidden=!!c;
  $('clipTitle').textContent=c?clipLabel(c):'Клип сонгоно уу';
  if(!c)return;
  Pro.sync(c);
  if($('clipPane').dataset.selected!==c.id){$('clipPane').scrollTop=0;$('clipPane').dataset.selected=c.id}
  let type=clipType(c),aud=c.lane<0;
  $('cvVisual').hidden=aud;$('cvMedia').hidden=type==='text';$('cvText').hidden=type!=='text';
  for(let e of document.querySelectorAll('.cvTime'))e.hidden=!['audio','video'].includes(type)||c.still!=null;
  for(let e of document.querySelectorAll('.cvMovie'))e.hidden=aud||type!=='video'||c.still!=null;
  $('cLane').replaceChildren();
  for(let i=1;i<=(aud?film.a:film.v);i++)$('cLane').add(new Option((aud?'A':'V')+i,aud?-i:i));
  for(let k in clipDefault){
    let el=ctl(k);if(typeof c[k]==='boolean')el.checked=c[k];else el.value=typeof c[k]==='number'?hundred(c[k]):c[k];
    el.disabled=!!film.locks[c.lane];
  }
  $('newKey').disabled=!!film.locks[c.lane];
  $('volNumber').textContent=c.vol+'%';$('clipKeys').replaceChildren();
  for(let p of c.keys){
    $('clipKeys').append(button(hundred(p.t)+' с',()=>jump(c.start+p.t)),button('×',()=>{
      if(film.locks[c.lane])return;remember();c.keys.splice(c.keys.indexOf(p),1);changedFilm(c);
    }));
  }
  syncFilmHandles();
}
function clipEdit(k){
  const c=focusClip(),el=ctl(k);
  if(!c||film.locks[c.lane]||el.type==='number'&&el.value==='')return;
  let val=validClipValue(k,typeof clipDefault[k]==='boolean'?el.checked:k==='lane'?+el.value:el.value);
  if(k==='lane'&&film.locks[val]){syncClip();return}
  if(!el.dataset.dirty){remember();el.dataset.dirty='1'}
  let target=k in cpose&&c.keys.length?putKey(c,clock-c.start):c;
  if(k==='speed'&&c.speed!==val){
    const scale=c.speed/val;c.len*=scale;for(let k of c.volumeKeys||[])k.t*=scale;for(let key of c.keys)key.t*=scale;
  }
  target[k]=val;fitClip(c);
  if(k==='vol')$('volNumber').textContent=c.vol+'%';
  if(['speed','off','start','len','vol','fadeIn','fadeOut','lane','mute','reverse'].includes(k))invalidate();
  stop();reel();persist();jump(bound(clock,c.start,c.start+c.len-.001));
}
function filmRows(p){
  const host=$('filmTracks'),active=hasFilm();host.replaceChildren();$('strip').classList.toggle('hasFilm',!!active);
  $('reel').hidden=$('lanes').hidden=film.solo;
  for(let mark of film.markers){
    let b=button('▼',e=>{if(e.shiftKey){remember();film.markers=film.markers.filter(m=>m!==mark);reel();persist()}else jump(mark)},'marker');
    b.onpointerdown=e=>e.stopPropagation();b.title='Shift + даралт · хасах';b.style.left=mark*pixels+'px';$('ruler').append(b);
  }
  Pro.range();if(!active)return;
  for(let lane=film.v;lane>=-film.a;lane--){
    if(!lane)continue;
    const row=document.createElement('div');row.className='filmRow'+(lane<0?' audio':'');row.dataset.lane=lane;
    const lab=document.createElement('div');lab.className='filmLabel';
    const label=document.createElement('span');label.textContent=(lane<0?'A':'V')+Math.abs(lane);lab.append(label);
    for(let [field,name] of [['locks','Түг'],['mute',lane<0?'Дуу':'Нуу']]){
      let btn=button(name,()=>{remember();film[field][lane]=!film[field][lane];syncClip();update(true)});
      btn.dataset.on=!!film[field][lane];btn.title=field==='locks'?'Замыг түгжих':'Замыг нуух эсвэл дууг хаах';lab.append(btn);
    }
    row.append(lab);host.append(row);
    row.ondragover=e=>e.preventDefault();
    row.ondrop=e=>{
      e.preventDefault();let id=e.dataTransfer.getData('application/x-film');
      if(id){e.stopPropagation();addSource(id,lane,Math.max(0,(e.clientX-row.getBoundingClientRect().left-91)/pixels))}
    };
    row.onpointerdown=e=>{if(e.target===row)jump((e.clientX-row.getBoundingClientRect().left-91)/pixels)};
    for(let c of film.clips.filter(c=>c.lane===lane)){
      let b=button('',null,'filmBar'+(c.id===focusId?' sel':'')+(film.mute[lane]?' muted':''));
      Pro.decorate(b,c);b.dataset.clip=c.id;b.style.left=(91+c.start*pixels)+'px';b.style.width=Math.max(3,c.len*pixels)+'px';
      if(lane>0&&c.src){
        let img=new Image();img.draggable=false;b.append(img);
        if(thumbs.has(c.src))img.src=thumbs.get(c.src);else makeThumb(c.src,film.pool[c.src]).then(u=>img.src=u).catch(()=>{});
      }
      let name=document.createElement('span');name.textContent=clipLabel(c)+' · '+hundred(c.len)+' с'+(c.speed===1?'':' · '+c.speed+'×');
      b.title=name.textContent;b.append(name);
      if(c.src&&['video','audio'].includes(clipType(c))&&!c.mute&&c.still==null){
        const cv=document.createElement('canvas');b.append(cv);decodeSamples(c.src).then(pcm=>drawWave(cv,pcm,c));
      }
      for(let edge of ['left','right']){let h=document.createElement('i');h.className='edge '+edge;b.append(h)}
      b.onpointerdown=e=>{
        e.stopPropagation();
        if(film.locks[lane])return selectFilmClip(c);
        if(Pro.pointer(e,c,row))return;
        const left=e.target.classList.contains('left'),right=e.target.classList.contains('right');
        const initial=structuredClone(c),a=c.start,end=a+c.len,k=pixels;
        const target=(e.clientX-row.getBoundingClientRect().left-91)/k;
        const stops=[0,clock,...film.markers,...p.clips.flatMap(x=>[x.start,x.end]),...film.clips.filter(x=>x!==c).flatMap(x=>[x.start,x.start+x.len])];
        const snap=t=>$('snap').ariaPressed==='true'?(stops.find(x=>Math.abs(x-t)<6/k)??t):t;
        let moved=false,destination=lane;stop();
        drag(e,(dx,dy,event)=>{
          if(!moved){if(Math.hypot(dx,dy)<3)return;remember();moved=true}
          if(left||right){
            let u=left?bound(snap(a+dx/k),Math.max(0,a-(!['video','audio'].includes(clipType(c))||c.reverse?900:initial.off/initial.speed)),end-1/30):a;
            let v=right?bound(snap(end+dx/k),a+1/30,c.reverse?end+initial.off/c.speed:900):end;
            Object.assign(c,sliceClip(initial,u-a,v-a));
          }else{
            c.start=bound(snap(a+dx/k),0,900-c.len);fitClip(c);
            let dest=+document.elementFromPoint(event.clientX,event.clientY)?.closest('.filmRow')?.dataset.lane;
            if(dest*lane>0&&!film.locks[dest])destination=dest;
            b.style.pointerEvents='none';b.style.transform='translateY('+dy+'px)';b.style.zIndex=8;
          }
          b.style.left=91+c.start*k+'px';b.style.width=c.len*k+'px';name.textContent=hundred(c.start)+' → '+hundred(c.start+c.len);
        },()=>{
          if(moved){c.lane=destination;changedFilm(c,c.start+Math.min(.08,c.len/2))}
          else selectFilmClip(c,bound(target,c.start,c.start+c.len-.001));
        });
      };
      row.append(b);
    }
  }
}
async function seekFilm(t){
  let active=film.clips.filter(c=>c.lane>0&&c.src&&onAir(c,t));
  await Promise.all(active.map(async c=>{
    let el=await clipElement(c);paintMedia.set(c.id,el);
    if(clipType(c)!=='video')return;
    const time=bound(mediaTime(c,t-c.start),0,Math.max(0,el.duration-1/30));
    if(Math.abs(time-el.currentTime)<.001&&!el.seeking)return;
    await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>{el.removeEventListener('seeked',done);reject(Error('Кадр унших хугацаа хэтэрлээ.'))},10000);
      const done=()=>{clearTimeout(timer);resolve()};
      el.addEventListener('seeked',done,{once:true});el.currentTime=time;
    });
  }));
}
const paintMedia=new Map();
function filmRect(c,w,h,at){
  let el=paintMedia.get(c.id),p=activeCam(c,at),sw=el?.videoWidth||el?.naturalWidth||w,sh=el?.videoHeight||el?.naturalHeight||h;
  let sx=sw*c.left/100,sy=sh*c.top/100;
  sw*=Math.max(.01,1-(c.left+c.right)/100);sh*=Math.max(.01,1-(c.top+c.bottom)/100);
  let scale=(c.fit==='cover'?Math.max:Math.min)(w/sw,h/sh),z=p.zoom/100;
  let bw=(c.fit==='stretch'?w:sw*scale)*z,bh=(c.fit==='stretch'?h:sh*scale)*z;
  if(!c.src){bw=w*.86*z;bh=h*.21*z}
  return {el,p,sx,sy,sw,sh,bw,bh,x:p.x*w/100,y:p.y*h/100};
}
const looks={mono:'grayscale(1)',warm:'sepia(.3) saturate(1.2)',cool:'hue-rotate(15deg) saturate(.8)',vivid:'contrast(1.18) saturate(1.48)',film:'sepia(.42) contrast(.94) brightness(1.05)',none:''};
let mat;
function matte(el,c,sx,sy,sw,sh,bw,bh){
  mat??=document.createElement('canvas');
  const scale=Math.min(1,1920/Math.max(sw,sh));
  const width=Math.max(1,Math.floor(sw*scale)),height=Math.max(1,Math.floor(sh*scale));
  if(mat.width!==width||mat.height!==height){mat.width=width;mat.height=height}
  const cx=mat.getContext('2d',{willReadFrequently:true});
  cx.clearRect(0,0,width,height);cx.drawImage(el,sx,sy,sw,sh,0,0,width,height);
  const im=cx.getImageData(0,0,width,height),a=im.data,v=parseInt(c.tint.slice(1),16);
  const r=v>>16,g=(v>>8)&255,b=v&255;
  for(let i=0;i<a.length;i+=4){
    const d=Math.sqrt((a[i]-r)**2+(a[i+1]-g)**2+(a[i+2]-b)**2);
    a[i+3]*=bound((d-c.tolerance)/34,0,1);
  }
  cx.putImageData(im,0,0);ctx.drawImage(mat,-bw/2,-bh/2,bw,bh);
}
function composeFilm(t,w,h){
  for(let c of sortedFilm()){
    if(c.lane<0||!onAir(c,t))continue;
    let u=t-c.start,{el,p,sx,sy,sw,sh,bw,bh,x,y}=filmRect(c,w,h,u);
    if(c.src&&!el)continue;
    ctx.save();
    try{
      ctx.translate(x,y);ctx.rotate(p.rot*Math.PI/180);ctx.scale(c.flipX?-1:1,c.flipY?-1:1);
      ctx.globalAlpha=bound(envelope(c,u)*p.alpha/100,0,1);ctx.globalCompositeOperation=c.blend;
      if(!c.src){
        if(c.plate)box(-bw/2,-bh/2,bw,bh,14,'#080a17da');
        typeBlock(c.text,0,0,bw*.94,bh*.93,c.font*Math.min(w,h)/1080*p.zoom/100,c.color);
        continue;
      }
      if(c.mask!=='rect'){
        ctx.beginPath();ctx.save();
        if(c.reverseMask)ctx.rect(-bw/2,-bh/2,bw,bh);
        ctx.translate((c.xMask||0)*bw/100,(c.yMask||0)*bh/100);
        ctx.rotate((c.angleMask||0)*Math.PI/180);ctx.scale((c.scaleMask||100)/100,(c.sizeMask||100)/100);
        if(c.mask==='circle'){let radius=Math.min(bw,bh)*.5;ctx.moveTo(radius,0);ctx.arc(0,0,radius,0,Math.PI*2)}
        if(c.mask==='half')ctx.rect(-bw/2,-bh/2,bw*.5,bh);
        if(c.mask==='oval')ctx.ellipse(0,0,bw/2,bh/2,0,0,Math.PI*2);
        if(c.mask==='triangle'){ctx.moveTo(0,-bh/2);ctx.lineTo(bw/2,bh/2);ctx.lineTo(-bw/2,bh/2);ctx.closePath()}
        if(c.mask==='round')ctx.roundRect(-bw/2,-bh/2,bw,bh,Math.min(bw,bh)*.14);
        if(c.mask==='diamond'){ctx.moveTo(0,-bh*.5);ctx.lineTo(bw*.5,0);ctx.lineTo(0,bh*.5);ctx.lineTo(-bw*.5,0);ctx.closePath()}
        ctx.restore();ctx.clip('evenodd');
      }
      if(c.preset!=='none'||c.light!==100||c.contrast!==100||c.sat!==100||c.blur||c.hue)
        ctx.filter=(looks[c.preset]+' hue-rotate('+(c.hue||0)+'deg) brightness('+c.light+'%) contrast('+c.contrast+'%) saturate('+c.sat+'%) blur('+c.blur*Math.min(w,h)/1080+'px)').trim();
      if(c.key)matte(el,c,sx,sy,sw,sh,bw,bh);else ctx.drawImage(el,sx,sy,sw,sh,-bw/2,-bh/2,bw,bh);
    }finally{ctx.restore()}
  }
}
function syncFilmHandles(){
  let c=focusClip(),el=$('filmHandles'),{w,h,x,y}=rectangle();
  Object.assign($('safe').style,{left:x+w*.05+'px',top:y+h*.05+'px',width:w*.9+'px',height:h*.9+'px'});
  el.hidden=!!(!c||c.lane<0||!onAir(c,clock)||tab!=='clip'||playing||busy||film.locks[c.lane]);if(el.hidden)return;
  let r=filmRect(c,w,h,clock-c.start);
  Object.assign(el.style,{left:x+r.x-r.bw/2+'px',top:y+r.y-r.bh/2+'px',width:r.bw+'px',height:r.bh+'px',transform:'rotate('+r.p.rot+'deg)'});
  for(let k in cpose)if(ctl(k)!==document.activeElement)ctl(k).value=hundred(r.p[k]);
}
function dragFilm(e){
  if(busy||playing)return;
  let {w,h,x,y,r}=rectangle(),mx=e.clientX-r.left-x,my=e.clientY-r.top-y;
  let resize=e.target.id==='filmSize',c=resize?focusClip():sortedFilm().reverse().find(k=>{
    if(k.lane<0||!onAir(k,clock)||film.locks[k.lane])return false;
    let q=filmRect(k,w,h,clock-k.start),a=q.p.rot*Math.PI/180,u=mx-q.x,v=my-q.y;
    return Math.abs(u*Math.cos(a)+v*Math.sin(a))<q.bw/2&&Math.abs(v*Math.cos(a)-u*Math.sin(a))<q.bh/2;
  });
  if(!c)return;
  e.stopImmediatePropagation();selectFilmClip(c);
  let p={...activeCam(c,clock-c.start)},dest;
  drag(e,(dx,dy)=>{
    if(!dest){remember();dest=c.keys.length?putKey(c,clock-c.start):c}
    if(resize)dest.zoom=bound(p.zoom*(1+(dx+dy)/Math.max(8,Math.hypot(mx-w*p.x/100,my-h*p.y/100))),1,600);
    else{dest.x=bound(p.x+100*dx/w,-150,250);dest.y=bound(p.y+100*dy/h,-150,250)}
    jump(clock);
  },()=>{syncClip();reel();persist()});
}
async function mixFilm(p,under){
  const list=film.clips.filter(c=>!c.disabled&&c.src&&!film.mute[c.lane]&&!c.mute&&c.still==null&&clipType(c)!=='image'&&c.vol);
  if(!list.length&&!under)return null;
  const sr=22050,n=Math.min(900*sr,Math.max(under?.length||0,Math.ceil(filmEnd()*sr),p.frames*735));
  let mix=new Float32Array(n),any=!!under;if(under)mix.set(under.subarray(0,n));
  for(let c of list){
    let pcm=await decodeSamples(c.src);if(!pcm.length)continue;
    any=true;
    const start=Math.round(c.start*sr),end=Math.min(n-start,Math.round(c.len*sr));
    let peak=0,normal=1,follower=0,keyIndex=0;
    if(c.equalize){for(let n=Math.floor(c.off*sr);n<Math.min(pcm.length,(c.off+c.len*c.speed)*sr);n++)peak=Math.max(peak,Math.abs(pcm[n]));if(peak>0)normal=bound(29204/peak,.1,8)}
    let keys=c.volumeKeys||[],a=keys[0],b=keys[1];
    for(let j=0;j<end;j++){
      const t=j/sr,index=Pro.sample(c,t,1/sr)*sr,i=Math.floor(index),u=index-i;
      if(i<0||i>=pcm.length)continue;
      let v=((1-u)*pcm[i]+u*(pcm[i+1]??pcm[i]));
      if(c.gate){follower=Math.max(follower*.99935,Math.abs(v));v*=bound((follower-120)/410,.055,1)}
      while(b&&t>=b.t){a=b;b=keys[++keyIndex+1]}
      const g=!a?100:!b?a.g:a.g+(b.g-a.g)*bound((t-a.t)/Math.max(.00001,b.t-a.t),0,1);
      mix[start+j]+=v*normal*g*.01*c.vol/100*envelope(c,t);
    }
  }
  if(!any)return null;
  let peak=32767;
  for(let i=0;i<n;i++)peak=Math.max(peak,Math.abs(mix[i]));
  const pcm=new Int16Array(n);
  for(let i=0;i<n;i++)pcm[i]=mix[i]*32767/peak;
  return pcm;
}
function addSubtitles(raw){
  const stamp=s=>s.split(':').reduce((v,n)=>v*60+Number(n.replace(',','.')),0);
  const chapters=raw.replace(/\r/g,'').trim().split(/\n\s*\n/);
  let clips=[];
  for(let line of chapters){
    let a=line.split('\n'),j=a.findIndex(t=>t.includes('-->'));
    if(j<0)continue;
    let m=/(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)/.exec(a[j]);if(!m)continue;
    let start=stamp(m[1]),len=stamp(m[2])-start;
    if(!(start>=0&&start<900&&len>0))continue;
    let c={...clipDefault,id:filmId(),src:'',start,len,keys:[],text:a.slice(j+1).join(' ').replace(/<[^>]*>/g,'').slice(0,500),y:82,font:49};
    fitClip(c);clips.push(c);
  }
  if(!clips.length||clips.length+film.clips.length>500||film.v===10)return notice('SRT файлаа шалгана уу. Нэг төсөлд 500 хүртэл клип нэмнэ.');
  remember();film.v++;for(let c of clips)c.lane=film.v;
  film.clips.push(...clips);changedFilm(clips[0],clips[0].start);notice(clips.length+' хадмал нэмлээ.');
}
let recording;
async function microphone(){
  if(recording?.state==='recording'){recording.stop();return}
  let stream;
  try{
    stream=await navigator.mediaDevices.getUserMedia({audio:true});
    const at=clock,chunks=[],rec=new MediaRecorder(stream);
    recording=rec;rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
    rec.onstop=async()=>{
      stream.getTracks().forEach(t=>t.stop());$('mic').textContent='● Дуу бичих';$('mic').classList.remove('recording');
      const file=new File(chunks,['Уншлага.webm'],{type:'audio/webm'});
      const ids=new Set(Object.keys(film.pool));
      await ingest([file],'',false);
      const id=Object.keys(film.pool).find(i=>!ids.has(i));
      if(id){const pcm=await decodeSamples(id);if(pcm.length)film.pool[id].duration=pcm.length/22050;addSource(id,-1,at)}
    };
    rec.start();$('mic').textContent='■ Дуусгах';$('mic').classList.add('recording');
    setTimeout(()=>{if(rec.state==='recording')rec.stop()},900000);
  }catch{stream?.getTracks().forEach(t=>t.stop());notice('Микрофоны зөвшөөрөл болон төхөөрөмжөө шалгана уу.')}
}
function bindFilm(){
  $('storyBtn').onclick=()=>selectBin(false);$('binBtn').onclick=()=>selectBin(true);
  $('newFilm').onclick=newFilm;
  $('quickImport').onclick=$('bring').onclick=()=>{selectBin(true);$('bringInput').click()};
  $('bringInput').onchange=e=>{ingest([...e.target.files]);e.target.value=''};
  $('relinkFile').onchange=e=>{ingest([...e.target.files],pendingLink);e.target.value=''};
  $('readSrt').onclick=()=>$('srtFile').click();
  $('srtFile').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(f&&f.size<1e6)addSubtitles(await f.text())};
  $('mic').onclick=microphone;
  $('projectName').addEventListener('input',()=>{if(film.solo)$('name').textContent=$('projectName').value});
  $('addVideo').onclick=()=>{selectBin(true);$('bringInput').click()};
  const localImage=$('addImage').onclick;
  $('addImage').onclick=()=>{if(film.solo){selectBin(true);$('bringInput').click()}else localImage()};
  for(let id of ['mic','separate'])$(id).hidden=!native;
  document.addEventListener('dragover',e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault()});
  document.addEventListener('drop',e=>{if(e.dataTransfer.files.length){e.preventDefault();ingest([...e.dataTransfer.files])}});
  $('clipTab').onclick=()=>{pane('clip');syncClip()};
  for(let k in clipDefault){
    let el=ctl(k);el.oninput=()=>clipEdit(k);el.onchange=()=>{delete el.dataset.dirty;syncClip()};
    el.addEventListener('blur',()=>delete el.dataset.dirty);
  }
  $('newKey').onclick=()=>{
    let c=focusClip();if(!c||film.locks[c.lane])return;remember();putKey(c,clock-c.start);syncClip();update();
  };
  for(let [id,a] of Object.entries({copyCut:'copy',splitCut:'split',deleteCut:'delete',resetFX:'reset',freeze:'freeze',separate:'audio'}))$(id).onclick=()=>doCut(a);
  for(let [id,a] of [['cut','split'],['copy','copy'],['remove','delete']]){
    let fn=$(id).onclick;$(id).onclick=e=>{
      if(focusClip()&&tab==='clip')doCut(a);else if(!film.solo)fn(e);else notice('Эхлээд клипээ сонгоно уу.');
    };
  }
  let oldText=$('addText').onclick;
  $('addText').onclick=()=>film.solo||tab==='clip'?addFilmText():oldText();
  $('prevFrame').onclick=()=>jump(snapFrame(clock)-1/30);$('nextFrame').onclick=()=>jump(snapFrame(clock)+1/30);
  $('safety').onclick=()=>{$('safe').hidden=!$('safe').hidden;syncFilmHandles()};
  $('snap').onclick=()=>$('snap').ariaPressed=String($('snap').ariaPressed!=='true');
  $('plusV').onclick=$('plusA').onclick=e=>{
    let k=e.target.id==='plusV'?'v':'a';
    if(film[k]===10)return notice('Нэг төрөлд 10 хүртэл зам нэмнэ.');
    remember();film[k]++;reel();persist();
  };
  $('mark').onclick=()=>{
    remember();let mark=snapFrame(clock);
    if(film.markers.includes(mark))film.markers=film.markers.filter(t=>t!==mark);else film.markers.push(mark);
    reel();persist();
  };
  $('grip').onpointerdown=e=>{
    let height=document.querySelector('footer').offsetHeight;
    drag(e,(x,y)=>{document.documentElement.style.setProperty('--foot',bound(height-y,155,innerHeight-370)+'px');syncFilmHandles()});
  };
  $('filmSize').onpointerdown=dragFilm;
  screenCanvas.addEventListener('pointerdown',e=>{if(tab==='clip'||film.solo&&tab!=='layer'&&tab!=='space')dragFilm(e)},true);
}
