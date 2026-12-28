const currentLayer=()=>scenes[pos]?.layers?.[chosen];
function button(text,action,style=''){
  let b=document.createElement('button');b.className=style;b.textContent=text;b.onclick=action;return b;
}
function jump(time){
  stop();delete $('play').dataset.first;return paint(bound(time,0,timing().duration)).catch(report);
}
function update(reset=false){
  transitionMemo=null;
  stop();if(reset)invalidate();reel();persist();
  const p=timing(),c=p.clips[pos];jump(bound(clock,c.start,tab==='clip'?p.duration:c.end-.001));
}
function pane(name){
  tab=name;if(name!=='clip')Pro.clear();
  for(let k of ['scene','layer','sound','clip','space']){
    $(k+'Tab').setAttribute('aria-pressed',name===k);$(k+'Pane').hidden=name!==k;
  }syncHandles();Space.ui(true);
}
function pickLayer(i){
  chosen=i;pane('layer');showLayers();reel();
  let l=currentLayer();if(l&&(localTime()<l.lin||localTime()>=l.lout))jump(timing().clips[pos].start+l.lin+Math.min(.6,(l.lout-l.lin)*.5));
  syncHandles();
}
function showLayers(){
  let s=scenes[pos],layers=s.layers||[],l=currentLayer();
  $('layerCount').textContent=layers.length;$('stack').replaceChildren();
  if(!layers.length)$('stack').textContent='Доод мөрөөс текст, зураг, видео эсвэл дүрс нэмнэ үү.';
  layers.forEach((o,i)=>{
    let row=document.createElement('div');row.className='stackRow'+(i===chosen?' sel':'');
    row.append(button(layerName(o),()=>pickLayer(i)),button(o.hidden?'Харуулах':'Нуух',()=>{remember();o.hidden=!o.hidden;showLayers();update()}));
    $('stack').prepend(row);
  });
  $('properties').hidden=!l;fxForm(l);
  if(!l)return;
  $('mediaCut').hidden=l.type!=='video';$('colorBox').hidden=!!l.src||l.type==='fx';
  for(let id of ['textField','fontFields','plateField'])$(id).hidden=l.type!=='text';
  fields({...l,...pose(l,localTime())},layerFields);
  $('keys').replaceChildren();
  for(let k of l.keys){
    $('keys').append(button(k.t+' с',()=>jump(timing().clips[pos].start+k.t)),button('×',()=>{remember();l.keys.splice(l.keys.indexOf(k),1);showLayers();update()}));
  }
}
function layerName(l){if(l.type==='fx')return fxMap.get(l.fx)?.mn||'Эффект';if(l.type==='art')return artNames[l.art];return l.type==='text'?l.layerText.slice(0,45):layerNames[l.type]}
function insertLayer(type,more={}){
  let s=scenes[pos];if(s.layers?.length>=40)return notice('Нэг үзэгдэлд 40 давхарга нэмнэ.');
  remember();(s.layers??=[]).push(createLayer(type,s.duration,more));
  pickLayer(s.layers.length-1);update();
}
function editStack(action){
  let s=scenes[pos],l=currentLayer();if(!l)return;
  remember();
  if(action==='delLayer'){if(l.role==='copy'){s.title='';s.autoTitle=false} s.layers.splice(chosen,1);chosen=Math.min(chosen,s.layers.length-1)}
  else if(action==='dupeLayer'){
    if(s.layers.length>=40)return;
    let copy=structuredClone(l);delete copy.role;copy.ly+=4;s.layers.push(copy);chosen=s.layers.length-1;
  }else{
    const dest=bound(chosen+(action==='upLayer'?1:-1),0,s.layers.length-1);
    s.layers.splice(chosen,1);s.layers.splice(dest,0,l);chosen=dest;
  }
  showLayers();update();
}
function syncPanel(){
  const s=scenes[pos];fields(s,baseFields);
  $('clipStart').value=hundred((s.part?.[0]??0)*100);$('clipEnd').value=hundred((s.part?.[1]??1)*100);
  for(let id of ['clipStart','clipEnd','hideLabels'])$(id).disabled=s.kind!=='template';
  $('cuts').replaceChildren();
  if(selected){
    const bounds=selected.cuts?.length>=3?selected.cuts:[0,.25,.5,.75,1];
    for(let i=0;i<bounds.length-1;i++){
      let a=bounds[i],b=bounds[i+1];
      if(b-a<.001)continue;
      let btn=button((i+1)+'',()=>{remember();s.part=[a,b];go(pos,true,false)});
      btn.title=hundred(a*selected.duration)+' – '+hundred(b*selected.duration)+' сек';
      btn.setAttribute('aria-pressed',!!s.part&&Math.abs(a-s.part[0])<.001&&Math.abs(b-s.part[1])<.001);
      $('cuts').append(btn);
    }
    $('cuts').append(button('Бүтэн',()=>{remember();s.part=[0,1];go(pos,true,false)}));
  }
  $('directorInfo').textContent=s.kind==='designed'?'Зураглал · '+s.layers.length+' давхарга. Дүрс дээр дарж засаарай.':'';
  $('textBank').replaceChildren();$('suggest').replaceChildren();
  if(s.text)for(let hit of rankParts(s.text).filter(x=>x.ok).slice(0,3)){
    let b=button('#'+hit.r.i+' '+hit.r.title,()=>choose(hit.r,true));b.title=hit.r.title;$('suggest').append(b);
  }
  showLayers();$('audioProps').hidden=!bed;$('audioName').textContent=bed?.name||'';
}
function syncLabels(){
  const el=$('textBank');if(!$('inText').open||el.contains(document.activeElement)||playing||busy)return;
  let s=scenes[pos],win=asset?.stage?.canvas.ownerDocument.defaultView;
  let labels=[...(win?.seenLabels||[])].filter(x=>x.trim()&&x.length<220);
  el.replaceChildren();
  if(!labels.length)el.textContent='Энэ кадрт засах шошго алга.';
  for(let key of labels.slice(0,36)){
    let input=document.createElement('input');input.value=s.edits?.[key]??key;input.title=key;input.maxLength=220;
    input.onfocus=remember;
    input.oninput=()=>{(s.edits??=Object.create(null))[key]=input.value;update()};
    el.append(input);
  }
}
function rectangle(){
  let r=$('stage').getBoundingClientRect(),u=Math.min(r.width/screenCanvas.width,r.height/screenCanvas.height);
  const w=screenCanvas.width*u,h=screenCanvas.height*u;
  return {w,h,x:(r.width-w)/2,y:(r.height-h)/2,r};
}
function syncHandles(){
  syncFilmHandles();
  let el=$('handles'),l=currentLayer();
  if(!l||busy||playing||tab!=='layer'||l.hidden||localTime()<l.lin||localTime()>=l.lout){el.hidden=true;return}
  let p=pose(l,localTime()),{x,y,w,h}=rectangle();el.hidden=false;
  Object.assign(el.style,{width:w*p.lw/100+'px',height:h*p.lh/100+'px',left:x+w*(p.lx-p.lw/2)/100+'px',top:y+h*(p.ly-p.lh/2)/100+'px',transform:'rotate('+p.angle+'deg)'});
  if(l.keys.length&&!$('properties').contains(document.activeElement))fields(p,shapeFields);
}
function drag(e,fn,end){
  e.preventDefault();e.stopPropagation();
  let move=v=>fn(v.clientX-e.clientX,v.clientY-e.clientY,v);
  const done=()=>{window.removeEventListener('pointermove',move);window.removeEventListener('pointercancel',done);window.removeEventListener('pointerup',done);end?.()};
  window.addEventListener('pointermove',move);window.addEventListener('pointerup',done);window.addEventListener('pointercancel',done);
}
function canvasDrag(e){
  if(busy||playing)return;
  let {x,y,w,h,r}=rectangle(),t=localTime(),px=e.clientX-r.left-x,py=e.clientY-r.top-y;
  if(e.target===screenCanvas){
    let i=(scenes[pos].layers||[]).findLastIndex(l=>{
      if(l.hidden||t<l.lin||t>=l.lout)return false;
      let p=pose(l,t),a=p.angle*Math.PI/180,u=px-w*p.lx/100,v=py-h*p.ly/100;
      return Math.abs(u*Math.cos(a)+v*Math.sin(a))<w*p.lw/200&&Math.abs(v*Math.cos(a)-u*Math.sin(a))<h*p.lh/200;
    });
    if(i<0){chosen=-1;showLayers();syncHandles();return}pickLayer(i);
  }
  let l=currentLayer();if(!l)return;
  let p={...pose(l,t)},edited=null;
  drag(e,(dx,dy)=>{
    if(!edited){remember();edited=l.keys.length?addKey(l,t):l}
    if(e.target.dataset.resize){
      let a=p.angle*Math.PI/180;
      edited.lw=bound(p.lw+200*(dx*Math.cos(a)+dy*Math.sin(a))/w,1,220);
      edited.lh=bound(p.lh+200*(dy*Math.cos(a)-dx*Math.sin(a))/h,1,220);
    }else if(e.target.dataset.rotate)edited.angle=Math.atan2(px+dx-w*p.lx/100,h*p.ly/100-py-dy)*180/Math.PI;
    else{edited.lx=bound(p.lx+100*dx/w,-50,150);edited.ly=bound(p.ly+100*dy/h,-50,150)}
    fields(edited,shapeFields);syncHandles();jump(clock);
  },()=>{showLayers();update()});
}
let pixels=26;
function stretch(s,duration){
  let prev=s.duration;s.duration=roundTime(duration);
  for(let l of s.layers||[]){
    if(Math.abs(prev-l.lout)<.02||l.lout>s.duration)l.lout=s.duration;
    l.lin=Math.min(l.lin,l.lout-.04);
  }
}
function tracks(p){
  let strip=$('strip'),ruler=$('ruler'),lanes=$('lanes');
  pixels=Math.max(+$('zoom').value,($('tracks').clientWidth-2-clipOffset())/p.duration);
  strip.style.width=(clipOffset()+p.duration*pixels)+'px';ruler.replaceChildren();lanes.replaceChildren();
  let step=pixels<17?5:pixels<48?2:1;
  for(let t=0;t<p.duration;t+=step){let el=document.createElement('span');el.textContent=fmt(t);el.style.left=t*pixels+'px';ruler.append(el)}
  ruler.onpointerdown=e=>{
    let x=e.clientX-ruler.getBoundingClientRect().left;jump(x/pixels);drag(e,dx=>jump((x+dx)/pixels));
  };
  function lane(k=''){let el=document.createElement('div');el.className='lane '+k;lanes.append(el);return el}
  function bar(line,a,b,label,fn){
    let btn=button(label,fn);btn.title=label;btn.style.left=a*pixels+'px';btn.style.width=(b-a)*pixels+'px';line.append(btn);return btn;
  }
  let cap=lane('cap'),rows=[],spatialLine;
  p.clips.forEach((c,i)=>{
    let clip=$('reel').children[i],s=scenes[i];clip.style.width=c.dur*pixels+'px';
    const handle=document.createElement('i');handle.className='trim';clip.append(handle);
    handle.onpointerdown=e=>{
      let start=s.duration,k=pixels;remember();stop();invalidate();clip.draggable=false;
      drag(e,dx=>{stretch(s,start+dx/k);clip.style.width=s.duration*k+'px';if(i===pos)$('duration').value=hundred(s.duration)},()=>go(i,true));
    };
    bar(cap,c.start,c.end,s.text||'Тайлбар нэмэх',()=>{go(i);pane('scene');$('script').focus()});
    if(s.spatial&&Object.keys(s.spatial.edits).length){
      spatialLine??=lane('spaceLane');
      const map=Object.entries(s.spatial.edits),id=map.find(([k,v])=>v.keys.length)?.[0]||map[0][0];
      const line=bar(spatialLine,c.start,c.end,'3D · '+map.length,async()=>{pane('space');await jump(c.start+.01);Space.select(id)});
      for(let [key,d] of map)for(let pt of d.keys){
        let diamond=document.createElement('i');diamond.style.left=(pt.t*pixels)+'px';diamond.title=(d.name||key)+' · '+hundred(pt.t)+' с';
        diamond.onclick=async e=>{e.stopPropagation();pane('space');await jump(c.start+pt.t);Space.select(key)};
        line.append(diamond);
      }
    }
    (s.layers||[]).forEach((l,j)=>{
      let line=rows[j]??=lane();
      let btn=bar(line,c.start+l.lin,c.start+Math.min(c.dur,l.lout),layerName(l),null);
      if(i===pos&&j===chosen)btn.classList.add('sel');
      for(let edge of ['left','right']){let h=document.createElement('i');h.className='edge '+edge;btn.append(h)}
      btn.onpointerdown=e=>{
        const left=e.target.classList.contains('left'),right=e.target.classList.contains('right'),a=l.lin,b=l.lout,k=pixels;
        let moved=false;stop();
        drag(e,dx=>{
          if(!moved){if(Math.abs(dx)<2)return;remember();moved=true}
          if(left)l.lin=bound(a+dx/k,0,b-.04);
          else if(right)l.lout=bound(b+dx/k,a+.04,c.dur);
          else{l.lin=bound(a+dx/k,0,Math.max(0,c.dur-(b-a)));l.lout=l.lin+(b-a)}
          btn.style.left=(c.start+l.lin)*k+'px';btn.style.width=(l.lout-l.lin)*k+'px';
        },async()=>{
          if(moved&&!left&&!right)l.keys.forEach(key=>key.t+=l.lin-a);
          if(i!==pos)await go(i);
          pickLayer(j);update();
        });
      };
    });
  });
  if(bed){let a=+$('audioStart').value;bar(lane('sound'),a,a+ +$('audioLength').value,bed.name,()=>pane('sound'))}
  filmRows(p);$('playhead').style.left=(clipOffset()+clock*pixels)+'px';
}
function split(){
  let s=scenes[pos],f=localTime()/timing().clips[pos].dur,d=roundTime(f*s.duration);
  if(f*s.duration<1||s.duration-d<1||scenes.length>=limit)return notice('Хоёр талд тус бүр нэг секунд үлдэхээр хугацааг сонгоно уу.');
  remember();
  let right=structuredClone(s),[a,b]=s.part||[0,1],m=a+(b-a)*f;
  Space.split(s,right,d);s.part=[a,m];right.part=[m,b];right.transition='cut';
  right.duration=roundTime(s.duration-d);s.duration=d;
  let gaps=[...s.text.matchAll(/\s+/g)].map(m=>m.index),idx=gaps.sort((a,b)=>Math.abs(a-s.text.length*f)-Math.abs(b-s.text.length*f))[0]??s.text.length;
  right.text=s.text.slice(idx).trim();s.text=s.text.slice(0,idx);
  for(let o of [s,right])if(o.autoTitle)o.title=shortTitle(o.text);
  s.layers=(s.layers||[]).filter(l=>l.lin<d);right.layers=(right.layers||[]).filter(l=>l.lout>d);
  for(let l of s.layers){l.lout=Math.min(d,l.lout);if(l.keys.length){addKey(l,d);l.keys=l.keys.filter(k=>k.t<=d)}}
  for(let l of right.layers){
    if(l.type==='video')l.trim+=Math.max(0,d-l.lin);
    if(l.lin<d)l.anim='hold';l.lin=Math.max(0,l.lin-d);l.lout-=d;
    if(l.keys.length){addKey(l,d);l.keys=l.keys.filter(k=>k.t>=d);l.keys.forEach(k=>k.t-=d)}
  }
  for(let o of [s,right]){
    let c=o.layers.find(l=>l.role==='copy');
    if(c&&o.autoTitle)c.layerText=o.text.slice(0,320);
  }
  scenes.splice(pos+1,0,right);go(pos+1,true);
}
async function decodeBed(){
  if(audioCache?.src===bed.src)return audioCache.buffer;
  let raw=await (await fetch(media[bed.src])).arrayBuffer(),ac=new OfflineAudioContext(1,1,22050);
  let buffer=await ac.decodeAudioData(raw);audioCache={src:bed.src,buffer};return buffer;
}
async function soundPlan(p){
  let base=null;
  if(bed){
    let decoded=await decodeBed(),start=Math.round(+$('audioStart').value*22050),trim=Math.round(+$('audioTrim').value*22050);
    const n=Math.min(decoded.length-trim,Math.round(+$('audioLength').value*22050),900*22050-start);
    if(n<=0)throw Error('Нэмэлт дууны эхлэх хугацааг өөрчилнө үү.');
    let pcm=new Int16Array(n+start),channels=Array.from({length:decoded.numberOfChannels},(_,i)=>decoded.getChannelData(i));
    let volume=+$('bgVol').value/100/channels.length;
    for(let i=0;i<n;i++){
      let value=0;for(let a of channels)value+=a[i+trim];
      pcm[i+start]=Math.round(32767*bound(value*volume*Math.min(1,i/4000,(n-i)/6000),-1,1));
    }
    base=pcm;
  }
  let soundtrack=await mixFilm(p,base);
  if(soundtrack)await api('sound',new Uint8Array(soundtrack.buffer));
  return {fps:+$('fps').value,duck:$('duck').checked,rows:p.rows,voice:$('voice').checked,rate:+$('rate').value,voiceVol:+$('voiceVol').value,bed:!!soundtrack,size:dimensions()};
}
function fileData(file){
  return new Promise((ok,fail)=>{let r=new FileReader();r.onload=()=>ok(r.result);r.onerror=fail;r.readAsDataURL(file)});
}
async function importMedia(field){
  let f=field.files[0];field.value='';if(!f)return;
  let type=f.type.split('/')[0];
  if((field.id==='soundInput')!==(type==='audio')||!['audio','image','video'].includes(type))throw Error('Файлын төрлийг шалгана уу.');
  if(f.size>55e6||new Blob([JSON.stringify(project())]).size+f.size*1.34>81e6)throw Error('Нэг файл 55 МБ, төслийн нийт хэмжээ 86 МБ хүртэл байна.');
  let src='m'+crypto.randomUUID().replaceAll('-',''),value=await fileData(f);
  media[src]=value;
  usedMedia([],{src},media);
  if(type==='audio'){
    const prev=bed;remember();bed={src,name:f.name};
    try{const buf=await decodeBed();$('audioLength').value=hundred(Math.min(900,buf.duration));$('audioStart').value=$('audioTrim').value=0}
    catch{bed=prev;throw Error('Дууны файлыг тайлж чадсангүй. MP3 эсвэл WAV ашиглана уу.')}
    syncPanel();update(true);
  }else{
    let el=await openVisual(src),ratio=(el.videoWidth||el.width)/(el.videoHeight||el.height);
    const k=ratio*screenCanvas.height/screenCanvas.width;
    insertLayer(type,{src,lw:Math.min(70,62*k),lh:Math.min(62,70/k),anim:'hold'});
  }
  notice('Нэмлээ · '+f.name);
}
function intro(){
  const copy=[
    ['Санаагаа яаж хөдөлгөөнт видео болгох вэ?','Санаанаас видео хүртэл','RAINY EXPLAIN',4],
    ['Рэйни Эксплэйн Студиод монгол хэлээр эхээ бичээрэй.','Эхээ бичээрэй','Монгол хэлээр',4.6],
    ['Зуун гучин гурван загвараас дуртайгаа сонгоно.','133 загвар','Сонголт таны гарт',4.5],
    ['Эсвэл хиймэл оюун ухаанаар өгүүлбэр бүрт тохирох хэсгийг сонгуулаарай.','AI сонгох','Өгүүлбэр бүрд нэг үзэгдэл',5.4],
    ['Гарчгаа зөөж, өөрийн зураг, бичлэгээ нэмээрэй.','Текст  •  Зураг  •  Видео','Давхарга бүрийг засна',4.6],
    ['Үзэгдлээ тайрч, монгол уншлага, хадмалаа тохируулаарай.','Дүрс, дуугаа тааруул','Хугацааны шугам',5],
    ['Бүтээлээ босоо эсвэл хэвтээ хэлбэрээр хадгалаарай.','16:9   /   9:16','MP4    •    1080p',4.5],
    ['Рэйни Эксплэйн Студио. Таны санааг амилуулна.','Rainy Explain Studio','Таны санааг амилуулна',4.8]
  ];
  let rows=copy.map(([text,title,label,d],i)=>{
    let s=item(text,i===2?'show':'aurora',title,d);
    s.transition='fade';
    let main=createLayer('text',d,{role:'intro',layerText:title,fontSize:i===2?174:116,ly:45,lw:91,lh:32,anim:i%2?'slide':'pop'});
    addKey(main,0);addKey(main,d).ly=42;
    s.layers=[createLayer('rect',d,{lw:6,lh:.95,ly:26,layerColor:'#95f4d4',anim:'pop'}),main,
      createLayer('text',d,{layerText:label,ly:63,lh:12,fontSize:53,layerColor:'#a6f7e0',lin:.3,anim:'rise'})];
    return s;
  });
  remember();restore({scenes:rows,prompt:copy.map(c=>c[0]).join('\n'),options:{...options,projectName:'Rainy Explain Studio',rate:'1.15',capSize:43},captions:true});
  notice('Танилцуулга нээгдлээ. Гарчгийг сонгож засаарай.');
}
function bindStudio(){
  const icons={undo:'M9 5L3 11l6 6M4 11h10q7 0 7 8',redo:'M15 5l6 6-6 6m5-6H10q-7 0-7 8',help:'M12 21a9 9 0 1 1 .01 0M9 9a3 3 0 1 1 5 2l-2 2v.7m0 3v.2',new:'M5 3h10l4 4v14H5zM9 13h6m-3-3v6',folder:'M2 19V5h7l3 3h10l-3 11z',save:'M4 3h12l4 4v14H4zM8 3v6h7V3M8 21v-7h8v7',stars:'M10 4l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 2v6m-3-3h6',clap:'M3 9h18v11H3zM3 9l-1-4 18-3 1 4zM10 12l5 3-5 3z',start:'M5 4v16M19 4L8 12l11 8z',full:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',plus:'M12 4v16M4 12h16',cut:'M8 8l12 12M8 16L20 4M6 9a3 3 0 1 1 .1 0M6 21a3 3 0 1 1 .1 0',copy:'M9 9h11v12H9zM5 15H3V3h11v3',del:'M3 6h18M6 6l1 15h10l1-15M9 3h6M10 10v7m4-7v7',text:'M4 7V4h16v3M12 4v16M8 20h8',image:'M3 4h18v16H3zM3 18l5-6 4 4 4-5 5 6M9 9h.1',video:'M2 6h13v12H2zM15 10l7-4v12l-7-4',audio:'M9 17V6l11-3v12M6 21a3 3 0 1 1 .1 0M17 18a3 3 0 1 1 .1 0'};
  for(let b of document.querySelectorAll('[data-icon]'))b.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 24 24"><path d="'+icons[b.dataset.icon]+'"/></svg>');
  fields(options,options);$('soundTools').hidden=!native;
  $('intro').onclick=intro;$('try').onclick=()=>{$('help').close();intro()};
  $('guide').onclick=()=>$('help').showModal();$('closeHelp').onclick=()=>$('help').close();
  $('new').onclick=()=>{remember();restore({scenes:[item('','motion','Шинэ үзэгдэл',5)]})};
  $('manual').onclick=$('auto').onclick=e=>{manual=e.currentTarget.id==='manual';setPicks();persist()};
  $('clearPicks').onclick=()=>{picks=[];setPicks();persist()};
  $('start').onclick=()=>jump(0);$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('stage').requestFullscreen().catch(report);
  $('inText').ontoggle=syncLabels;
  for(let n of ['scene','layer','sound'])$(n+'Tab').onclick=()=>pane(n);
  for(let id of ['downLayer','upLayer','dupeLayer','delLayer'])$(id).onclick=()=>editStack(id);
  $('addText').onclick=()=>{
    let s=scenes[pos],hasHero=s.layers?.some(l=>l.role==='copy'||l.role==='intro');
    insertLayer('text',hasHero?{ly:14,lh:14,lw:62,plate:true,fontSize:65}:{plate:true});
  };
  $('shapes').onchange=()=>{if($('shapes').value)insertLayer($('shapes').value);$('shapes').value=''};
  for(let [k,v] of [['addVideo','video/mp4,video/webm'],['addImage','image/jpeg,image/png,image/webp']])$(k).onclick=()=>{$('layerFile').accept=v;$('layerFile').click()};
  $('layerFile').onchange=$('soundInput').onchange=e=>importMedia(e.target).catch(report);
  $('addAudio').onclick=()=>$('soundInput').click();
  $('clearAudio').onclick=()=>{remember();bed=null;audioCache=null;syncPanel();update(true)};
  $('screen').onpointerdown=$('handles').onpointerdown=canvasDrag;
  $('zoom').oninput=reel;$('cut').onclick=split;
  $('keyframe').onclick=()=>{let l=currentLayer();if(!l)return;remember();addKey(l,localTime());showLayers();update()};
  for(let key of [...Object.keys(layerFields),...Object.keys(baseFields),'clipStart','clipEnd',...Object.keys(options),'captions']){
    let el=$(key),before;
    el.onfocus=()=>before=snapshot();
    el.oninput=()=>{
      if(before){historyList.push(before);future=[];before=null;if(historyList.length>20)historyList.shift()}
      let s=scenes[pos],l=currentLayer(),raw=el.type==='checkbox'?el.checked:el.value;
      if(el.type==='number'&&raw==='')return;
      if(key in layerFields&&l){
        let val=readFields({[key]:raw},{[key]:layerFields[key]})[key];
        let target=l.keys.length&&key in shapeFields?addKey(l,localTime()):l;target[key]=val;
        if(key==='layerText')l.linked=false;
        if(key==='layerText'&&l.role){
          s.title=val.slice(0,88);s.autoTitle=false;$('title').value=$('name').textContent=s.title;
        }
        l.lin=Math.min(l.lin,s.duration-.04);l.lout=bound(l.lout,l.lin+.04,s.duration);
      }else if(key in baseFields)s[key]=readFields({[key]:raw},{[key]:baseFields[key]})[key];
      else if(key==='clipStart'||key==='clipEnd'){
        let a=bound(+$('clipStart').value,0,99),b=bound(+$('clipEnd').value,a+.1,100);s.part=[a/100,b/100];
      }
      update(['duck','rate','voice','voiceVol','audioStart','audioLength','audioTrim','bgVol'].includes(key));
    };
    el.onchange=()=>{if(key in layerFields)showLayers();if(key.startsWith('clip'))syncPanel();before=null};
  }
  window.onresize=()=>{if(scenes.length){reel();syncHandles()}};
}
