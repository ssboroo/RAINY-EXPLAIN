const Pro=(()=>{
 const main=document.querySelector('main');
 function layout(side){
   if(!side){
     main.classList.toggle('offL',innerWidth<670);main.classList.toggle('offR',innerWidth<970);
   }else{
     main.classList.toggle('off'+side);
     if(innerWidth<970&&!main.classList.contains('off'+side))main.classList.add('off'+(side==='L'?'R':'L'));
   }
   $('leftDock').ariaPressed=String(!main.classList.contains('offL'));
   $('rightDock').ariaPressed=String(!main.classList.contains('offR'));
   if(scenes.length){syncHandles();Space.ui()}
 }
 async function bind(){
   mount();Assist.bind();await shortcuts();layout();$('leftDock').onclick=()=>layout('L');$('rightDock').onclick=()=>layout('R');
   let band=()=>innerWidth<670?0:innerWidth<970?1:2,prev=band();
   window.addEventListener('resize',()=>{if(prev!==band()){prev=band();layout()}});
   new ResizeObserver(()=>{if(scenes.length){syncHandles();Space.ui()}}).observe($('stage'));
   $('renderOpts').hidden=!native;
 }
 let selection=new Set(),clipboard=[],copiedStyle=null,overrides={},pending=null,loopIn=null,loopOut=null;
 const selected=()=>tab==='clip'?film.clips.filter(c=>c.id===focusId||selection.has(c.id)):[];
 const targets=()=>selected().filter(c=>!film.locks[c.lane]);
 const click=id=>()=>$(id).click();
 const clear=()=>{selection.clear()};
 function reset(){clear();loopIn=null;loopOut=null}
 const single=c=>{selection=new Set(!c?[]:c.group?film.clips.filter(v=>v.group===c.group).map(v=>v.id):[c.id])};
 const multi=rows=>{
   stop();selection=new Set(rows.map(c=>c.id));focusId=rows.at(-1)?.id||'';chosen=-1;pane('clip');syncClip();reel();syncHandles();
 };
 function apply(list,at=clock){
   invalidate();transitionMemo=null;multi(list);persist();jump(at);
 }
 function read(c,src){
   c.group=/^m[a-z0-9]{1,64}$/.test(src.group)?src.group:'';
   c.disabled=!!src.disabled;
   c.ramp=['up','down','peak','dip'].includes(src.ramp)?src.ramp:'';
   c.low=bound(+src.low||0,0,1);c.high=bound(+src.high||1,c.low+.00001,1);
   c.gate=!!src.gate;c.equalize=!!src.equalize;c.reverseMask=!!src.reverseMask;
   for(let k of ['hue','angleMask'])c[k]=bound(+src[k]||0,-180,180);
   for(let k of ['scaleMask','sizeMask'])c[k]=bound(+src[k]||100,1,180);
   for(let k of ['xMask','yMask'])c[k]=bound(+src[k]||0,-100,100);
   c.volumeKeys=(Array.isArray(src.volumeKeys)?src.volumeKeys:[]).filter(v=>Number.isFinite(v.t)&&Number.isFinite(v.g)).slice(0,500).map(v=>({t:bound(v.t,0,900),g:bound(v.g,0,200)})).sort((a,b)=>a.t-b.t);
 }
 function decorate(b,c){
   b.classList.toggle('multi',selection.size>1&&selection.has(c.id));
   if(c.group)b.classList.add('grouped');if(c.disabled)b.classList.add('muted');
   b.oncontextmenu=e=>{
     e.preventDefault();if(!selection.has(c.id))multi([c]);
     let menu=$('rightClick');menu.replaceChildren();
     for(let id of ['split','trimL','trimR','copy','paste','attrs','applyAttrs','group','ungroup','audio','freeze','disable','ripple','delete']){
       const cmd=commands.find(a=>a[0]===id);
       menu.append(button(cmd[2]+'   '+binding(cmd),()=>{menu.hidePopover();cmd[3]()}));
     }
     menu.showPopover();menu.style.left=bound(e.clientX,0,innerWidth-menu.offsetWidth)+'px';menu.style.top=bound(e.clientY,0,innerHeight-menu.offsetHeight)+'px';
   };
 }
 function pointer(e,c,row){
   if(e.button!==0)return true;
   if(e.ctrlKey||e.shiftKey||e.metaKey){
     const prev=selected();multi(prev.includes(c)?prev.filter(v=>v!==c):[...prev,c]);return true;
   }
   const where=snapFrame((e.clientX-row.getBoundingClientRect().left-91)/pixels);
   if($('razor').ariaPressed==='true'){multi([c]);cut('split',where);return true}
   if(e.target.classList.contains('edge'))return false;
   const group=c.group?film.clips.filter(v=>v.group===c.group):[c];
   const list=selection.has(c.id)&&selection.size>1?selected():group;
   if(list.length<2)return false;
   if(list.some(v=>film.locks[v.lane])){notice('Бүлэгт түгжээтэй зам байна.');return true}
   const low=Math.min(...list.map(v=>v.start)),high=Math.max(...list.map(v=>v.start+v.len)),old=list.map(v=>v.start);
   let moved=false;stop();
   drag(e,dx=>{
     if(!moved&&Math.abs(dx)<3)return;
     if(!moved){remember();moved=true}
     const shift=snapFrame(bound(dx/pixels,-low,900-high));
     list.forEach((v,i)=>{v.start=snapFrame(old[i]+shift);const el=document.querySelector('[data-clip="'+v.id+'"]');if(el)el.style.left=(91+v.start*pixels)+'px'});
   },()=>{if(moved)apply(list,c.start);else{multi([...group.filter(v=>v!==c),c]);jump(where)}});
   return true;
 }
 function compact(lanes){
   for(let lane of lanes){
     let cursor=0;
     for(let c of film.clips.filter(v=>v.lane===lane).sort((a,b)=>a.start-b.start)){
       c.start=snapFrame(cursor);cursor+=c.len;
     }
   }
 }
 function cut(action,t=snapFrame(clock)){
   t=snapFrame(t);
   const active=film.clips.filter(c=>!film.locks[c.lane]&&t>c.start+.015&&t<c.start+c.len-.015);
   let list=action==='all'||!selected().length?active:active.filter(c=>selection.has(c.id)||c.id===focusId);
   if(tab!=='clip'&&!film.solo&&action==='split')return split();
   if(!list.length)return notice('Клипийн дотор таслах кадраа сонгоорой.');
   if((action==='all'||action==='split')&&film.clips.length+list.length>500)return notice('500 клип хүртэл эвлүүлнэ.');
   remember();let after=[];
   for(let c of list){
     const k=t-c.start,left=sliceClip(c,0,k),right=sliceClip(c,k,c.len);
     if(action==='trimL')Object.assign(c,right);
     else if(action==='trimR')Object.assign(c,left);
     else{
       Object.assign(c,left,{fadeOut:0});right.id=filmId();right.group='';right.fadeIn=0;film.clips.push(right);
     }
     after.push(['trimL','trimR'].includes(action)?c:right);
   }
   if($('magnet').ariaPressed==='true'&&list.some(c=>c.lane===1)&&action.startsWith('trim'))compact([1]);
   apply(after,action==='trimL'?after[0].start:t);
 }
 function remove(ripple=false){
   if(tab==='space'&&Space.selected())return $('sDelete').click();
   if(tab==='layer'&&currentLayer())return editStack('delLayer');
   if(tab==='scene'&&!film.solo)return $('remove').click();
   const rows=targets();if(!rows.length)return;
   remember();
   film.clips=film.clips.filter(c=>!rows.includes(c));
   // Collapse only the deleted intervals, never pre-existing gaps or locked lanes.
   for(let lane of new Set(rows.map(v=>v.lane))){
     if(!ripple&&!(lane===1&&$('magnet').ariaPressed==='true'))continue;
     let ranges=[];
     for(let c of rows.filter(v=>v.lane===lane).sort((a,b)=>a.start-b.start)){
       let last=ranges.at(-1);
       if(last&&last[1]>=c.start)last[1]=Math.max(last[1],c.start+c.len);
       else ranges.push([c.start,c.start+c.len]);
     }
     for(let c of film.clips.filter(v=>v.lane===lane)){
       c.start=snapFrame(c.start-ranges.reduce((n,[a,b])=>n+(c.start>=b-1e-5?b-a:0),0));
     }
   }
   apply([],ripple?Math.min(...rows.map(c=>c.start)):clock);
 }
 function capture(cut=false){
   let list=selected();if(!list.length)return;
   clipboard=structuredClone(list);if(cut)remove();else notice('Хуулсан клип · '+list.length);
 }
 function paste(at=snapFrame(clock)){
   if(!clipboard.length)return;
   const rows=structuredClone(clipboard),start=Math.min(...rows.map(v=>v.start)),groups=new Map();
   if(film.clips.length+rows.length>500||rows.some(c=>film.locks[c.lane]||c.src&&!film.pool[c.src]||at+c.start-start+c.len>900))return notice('Файл, замын түгжээ болон уртыг шалгаарай.');
   remember();
   for(let c of rows){
     c.id=filmId();c.start=snapFrame(at+c.start-start);
     if(c.group){if(!groups.has(c.group))groups.set(c.group,filmId());c.group=groups.get(c.group)}
     film.clips.push(c);film.v=Math.max(film.v,c.lane);film.a=Math.max(film.a,-c.lane);
   }
   apply(rows,at);
 }
 function duplicate(){
   if(tab==='layer'&&currentLayer())return editStack('dupeLayer');
   if(tab!=='clip')return $('copy').click();
   if(!selected().length)return;capture();paste(Math.max(...selected().map(c=>c.start+c.len)));
 }
 function batch(action){
   let rows=targets();if(!rows.length)return;
   if(action==='group'&&rows.length<2)return notice('Ctrl дарж хоёр буюу түүнээс олон клип сонгоно уу.');
   if(action==='attrs'){copiedStyle=structuredClone(focusClip());notice('Клипийн өнгө, маск, хөдөлгөөнийг хууллаа.');return}
   if(action==='applyAttrs'&&!copiedStyle)return notice('Эхлээд тохиргоогоо хуулна уу.');
   remember();const group=filmId();
   for(let c of rows){
     if(action==='group'||action==='ungroup')c.group=action==='group'?group:'';
     if(action==='mute')c.mute=!c.mute;
     if(action==='disable')c.disabled=!c.disabled;
     if(action==='louder'||action==='quieter')c.vol=bound(c.vol+(action==='louder'?5:-5),0,200);
     if(action==='applyAttrs'){
       for(let key of [...Object.keys(cpose),'light','contrast','sat','blur','preset','blend','key','flipX','flipY','fit','mask','left','top','bottom','right','tint','tolerance','hue','scaleMask','sizeMask','angleMask','xMask','yMask','reverseMask','font','color','plate','smooth'])c[key]=copiedStyle[key];
       c.keys=copiedStyle.keys.map(p=>({...p,t:p.t*c.len/copiedStyle.len}));
     }
   }
   apply(rows);
 }
 // Normalized integral of speed. Restricting the interval preserves playback across cuts.
 function integral(kind,x){
   if(kind==='up')return .25*x+.75*x*x;
   if(kind==='down')return 1.75*x-.75*x*x;
   if(kind==='peak')return x-.7*Math.sin(2*Math.PI*x)/(2*Math.PI);
   if(kind==='dip')return x+.7*Math.sin(2*Math.PI*x)/(2*Math.PI);
   return x;
 }
 function distance(c,t){
   if(!c.ramp)return t*c.speed;
   const a=c.low??0,b=c.high??1,i=integral(c.ramp,a),j=integral(c.ramp,b);
   return c.len*c.speed*(integral(c.ramp,a+(b-a)*t/c.len)-i)/Math.max(.0000001,j-i);
 }
 function sample(c,t,step){
   return c.still??(c.off+(c.reverse?distance(c,c.len)-distance(c,Math.min(c.len,t+step)):distance(c,t)));
 }
 function gain(c,t){
   const list=c.volumeKeys;if(!list?.length)return 100;
   const i=list.findIndex(p=>p.t>=t);if(i===0)return list[0].g;if(i<0)return list.at(-1).g;
   const a=list[i-1],b=list[i];return a.g+(b.g-a.g)*bound((t-a.t)/Math.max(.0001,b.t-a.t),0,1);
 }
 function slice(c,r,a,b){
   if(c.ramp){
     const lo=c.low??0,hi=c.high??1,da=distance(c,a),db=distance(c,b);
     r.low=lo+(hi-lo)*a/c.len;r.high=lo+(hi-lo)*b/c.len;
     r.off=c.off+(c.reverse?distance(c,c.len)-db:da);r.speed=(db-da)/(b-a);
   }
   if(c.volumeKeys?.length)r.volumeKeys=[{t:0,g:gain(c,a)},...c.volumeKeys.filter(k=>k.t>a&&k.t<b).map(k=>({...k,t:k.t-a})),{t:b-a,g:gain(c,b)}];
 }
 function sync(c){
   Assist.sync(c);
   const locked=!!film.locks[c.lane],timed=['audio','video'].includes(clipType(c))&&c.still==null;
   $('makeGroup').textContent=c.group?'Салгах':'Бүлэглэх';
   $('selCount').textContent=selected().length+' сонгосон';
   $('speedBox').hidden=!timed;$('masksBox').hidden=!c.src||c.lane<0;
   for(let k in knobs){
     const el=$('pro_'+k);el.disabled=locked;
     if(el.type==='checkbox')el.checked=!!c[k];else el.value=c[k]??knobs[k];
   }
   $('gainList').replaceChildren();
   for(let k of c.volumeKeys||[])$('gainList').append(button(hundred(k.t)+' с · '+k.g+'%',()=>jump(c.start+k.t)),button('×',()=>{if(locked)return;remember();c.volumeKeys=c.volumeKeys.filter(a=>a!==k);changedFilm(c)}));
   $('gainPoint').disabled=locked;
 }
 function zoom(n){
   let z=$('zoom');z.value=n?Math.round(+z.value*(n>0?1.4:.714))+n:1;
   reel();$('tracks').scrollLeft=Math.max(0,clock*pixels-$('tracks').clientWidth*.46);
   $('playhead').style.left=clipOffset()+clock*pixels+'px';
 }
 function showPane(t){if(main.classList.contains('offR'))layout('R');$(t+'Tab').click()}
 function atKey(){if(tab==='space')$('sKey').click();else if(tab==='layer')$('keyframe').click();else if(tab==='clip')$('newKey').click()}
 function navigate(d){
   const pts=[0,...film.markers,...timing().clips.flatMap(c=>[c.start,c.end]),...film.clips.flatMap(c=>[c.start,c.start+c.len])];
   const times=pts.filter(t=>d*(t-clock)>.003).sort((a,b)=>d*(a-b));if(times.length)jump(times[0]);
 }
 function tool(razor){
   $('razor').ariaPressed=String(razor);document.body.classList.toggle('blade',razor);
   notice(razor?'Клип дээр дарсан газраар хуваана · A дарж гарна.':'Клип сонгох горим');
 }
 function control(action){
   const c=focusClip();
   if(action==='freeze'||action==='audio'){
     if(tab!=='clip'||clipType(c||{})!=='video'||c.lane<0||c.still!=null)return notice('Видео клипээ сонгоно уу.');
     return doCut(action);
   }
   if(action==='range'){
     const rows=selected();if(!rows.length)return;
     loopIn=Math.min(...rows.map(v=>v.start));loopOut=Math.max(...rows.map(v=>v.start+v.len));jump(loopIn);
   }
   if(action==='in')loopIn=clock;
   if(action==='out')loopOut=clock;
   if(action==='clearRange'){loopIn=loopOut=null}
   range();notice(loopIn==null&&loopOut==null?'Хэсгийн сонголт ариллаа.':'Тоглуулах хэсэг · '+hundred(loopIn??0)+' – '+hundred(loopOut??timing().duration)+' сек');
 }
 function range(){
   $('workRange')?.remove();
   if(loopIn==null&&loopOut==null)return;
   const bar=document.createElement('i');bar.id='workRange';bar.style.left=(loopIn||0)*pixels+'px';bar.style.width=Math.max(0,(loopOut??timing().duration)-(loopIn||0))*pixels+'px';$('ruler').append(bar);
 }
 const startAt=()=>loopIn!=null||loopOut!=null?loopIn??0:null;
 const stopAt=()=>loopOut!=null&&loopOut>(loopIn??0)?loopOut:Infinity;
 const cmds=[
 ['help','F1','Гарын товчлол',()=>{$('hotkeys').showModal();renderKeys();$('findKeys').focus()}],
 ['open','Ctrl+O','Төсөл нээх',click('open')],['save','Ctrl+S','Төсөл хадгалах',click('project')],['export','Ctrl+E','Видео хадгалах',click('export')],['import','Ctrl+I','Медиа оруулах',click('quickImport')],
 ['undo','Ctrl+Z','Буцаах',()=>undo()],['redo','Ctrl+Shift+Z','Дахин хийх',()=>undo(true)],['redo2','Ctrl+Y','Дахин хийх · 2',()=>undo(true)],
 ['play','Space','Тоглуулах, зогсоох',click('play')],['listen','Shift+Space','Дуутай тоглуулах',()=>native?$('listen').click():toggle()],
 ['prev','Left','Өмнөх кадр',click('prevFrame')],['next','Right','Дараах кадр',click('nextFrame')],
 ['prior','Shift+Left','1 секунд ухрах',()=>jump(clock-1)],['later','Shift+Right','1 секунд урагшлах',()=>jump(clock+1)],
 ['left','Up','Өмнөх зааг',()=>navigate(-1)],['right','Down','Дараах зааг',()=>navigate(1)],
 ['home','Home','Эхлэл',()=>jump(0)],['end','End','Сүүлчийн кадр',()=>jump(timing().duration-1/30)],
 ['full','Ctrl+F','Бүтэн дэлгэц',click('full')],['mark','M','Тэмдэг нэмэх, арилгах',click('mark')],
 ['split','Ctrl+B','Сонгосон клип хуваах',()=>cut('split')],['split2','S','Хуваах · 2',()=>cut('split')],
 ['allCut','Ctrl+Shift+B','Бүх нээлттэй замыг хуваах',()=>cut('all')],
 ['blade','B','Хайчаар хуваах',()=>tool($('razor').ariaPressed!=='true')],['select','A','Сонгох горим',()=>tool(false)],
 ['trimL','Q','Зүүн хэсгийг тайрах',()=>cut('trimL')],['trimR','W','Баруун хэсгийг тайрах',()=>cut('trimR')],
 ['all','Ctrl+A','Бүх клип сонгох',()=>multi(film.clips.filter(c=>!film.locks[c.lane]))],
 ['selL','[','Зүүн клипүүд сонгох',()=>multi(film.clips.filter(c=>c.start<clock&&!film.locks[c.lane]))],
 ['selR',']','Баруун клипүүд сонгох',()=>multi(film.clips.filter(c=>c.start+c.len>clock&&!film.locks[c.lane]))],
 ['delete','Delete','Сонголтыг устгах',()=>remove()],['back','Backspace','Сонголтыг устгах · 2',()=>remove()],
 ['ripple','Shift+Delete','Завсаргүй устгах',()=>remove(true)],['disable','V','Клип идэвхжүүлэх, хаах',()=>batch('disable')],
 ['copy','Ctrl+C','Клип хуулах',()=>capture()],['cut','Ctrl+X','Клип хайчлах',()=>capture(true)],['paste','Ctrl+V','Хугацааны цэгт буулгах',()=>paste()],
 ['duplicate','Ctrl+D','Хувилах',duplicate],['group','Ctrl+G','Бүлэглэх',()=>batch('group')],['ungroup','Ctrl+Shift+G','Бүлгээс гаргах',()=>batch('ungroup')],
 ['attrs','Ctrl+Alt+C','Тохиргоо хуулах',()=>batch('attrs')],['applyAttrs','Ctrl+Alt+V','Тохиргоо буулгах',()=>batch('applyAttrs')],
 ['zoomIn','Ctrl+=','Хугацааны шугам томруулах',()=>zoom(1)],['zoomOut','Ctrl+-','Хугацааны шугам багасгах',()=>zoom(-1)],['fit','Shift+Z','Шугамд бүтнээр багтаах',()=>zoom(0)],
 ['snap','N','Соронз асаах, унтраах',click('snap')],['magnet','P','V1 замын завсар хаах горим',click('magnet')],
 ['in','I','Хэсгийн эхлэл',()=>control('in')],['out','O','Хэсгийн төгсгөл',()=>control('out')],['range','Shift+X','Клипээр хэсэг сонгох',()=>control('range')],['clearRange','Alt+X','Хэсгийн сонголт арилгах',()=>control('clearRange')],
 ['frame','Alt+K','Хөдөлгөөний цэг нэмэх',atKey],['freeze','F','Кадр царцаах',()=>control('freeze')],['audio','Ctrl+Shift+S','Дуу салгах',()=>control('audio')],
 ['mute','Ctrl+M','Дуу хаах, нээх',()=>batch('mute')],['louder','Ctrl+.','Дуу чангаруулах',()=>batch('louder')],['quieter','Ctrl+,','Дуу сулруулах',()=>batch('quieter')],
 ['speed','Ctrl+R','Клипийн хурд',()=>{showPane('clip');$('cSpeed').focus()}],['curve','Shift+B','Хурдны муруй',()=>{showPane('clip');$('speedBox').open=true;$('pro_ramp').focus()}],
 ['text','T','Бичвэр нэмэх',click('addText')],['guide','Shift+G','Хүрээ харуулах',click('safety')],['3d','Shift+D','3D орчин',()=>showPane('space')],
 ['leftDock','Shift+1','Сан нээх, хаах',click('leftDock')],['rightDock','Shift+2','Засвар нээх, хаах',click('rightDock')],['both','Tab','Самбарууд нээх, хаах',()=>{if(main.classList.contains('offL')&&main.classList.contains('offR'))layout();else {if(!main.classList.contains('offL'))layout('L');if(!main.classList.contains('offR'))layout('R')}}]
 ];
 const commands=cmds;
 function binding(cmd){return overrides[cmd[0]]||cmd[1]}
 function renderKeys(){
   const list=$('keyList'),q=$('findKeys').value.trim().toLowerCase();list.replaceChildren();
   for(let cmd of commands){
     if(!(cmd[2]+' '+binding(cmd)).toLowerCase().includes(q))continue;
     let row=document.createElement('div'),name=document.createElement('span');row.className='row';name.textContent=cmd[2];
     row.append(name,button(pending===cmd?'…':binding(cmd),()=>{pending=cmd;renderKeys()},pending===cmd?'record':''));list.append(row);
   }
 }
 function persistKeys(){
   try{if(native)api('keys',overrides).catch(report);else localStorage.setItem('rainKeys',JSON.stringify(overrides))}catch{notice('Товчлолыг хадгалж чадсангүй.')}
 }
 function combo(e){
   let k=e.code.replace(/^(Key|Digit|Arrow)/,'');
   k=({BracketLeft:'[',BracketRight:']',Equal:'=',Minus:'-',Comma:',',Period:'.',NumpadAdd:'=',NumpadSubtract:'-'})[k]||k;
   if(!k||/^(Shift|Control|Alt|Meta)/.test(k))return '';
   return (e.ctrlKey||e.metaKey?'Ctrl+':'')+(e.altKey?'Alt+':'')+(e.shiftKey&&k!=='='?'Shift+':'')+k;
 }
 async function shortcuts(){
   try{
     const saved=native?await api('keys'):JSON.parse(localStorage.getItem('rainKeys')||'{}');
     for(let cmd of commands)if(typeof saved?.[cmd[0]]==='string'&&saved[cmd[0]].length<38)overrides[cmd[0]]=saved[cmd[0]];
   }catch{}
   $('keyHelp').onclick=cmds[0][3];$('findKeys').oninput=renderKeys;
   $('resetKeys').onclick=()=>{overrides={};pending=null;persistKeys();renderKeys()};
   $('exitKeys').onclick=()=>$('hotkeys').close();$('hotkeys').onclose=()=>{pending=null};
   document.addEventListener('keydown',e=>{
     const key=combo(e);if(!key||e.isComposing)return;
     if(pending){
       e.preventDefault();
       let other=commands.find(a=>a!==pending&&binding(a)===key);
       if(key!=='Escape'&&!other){overrides[pending[0]]=key;persistKeys()}
       $('keyTip').textContent=other?'Давхцаж байна · '+other[2]:'Товч дээр дарж өөрчилнө. Esc дарж цуцална.';
       pending=null;renderKeys();return;
     }
     if(busy||document.querySelector('dialog[open]'))return;
     if(key==='Escape'){tool(false);if(tab==='clip')multi([]);return}
     let cmd=commands.find(a=>binding(a)===key);if(!cmd)return;
     if(key==='Tab'&&e.target.matches('input,button,select,textarea'))return;
   const editing=e.target.matches('textarea,select,input:not([type=button]):not([type=range]):not([type=checkbox]),[contenteditable=true]');
     if(editing&&!['save','help'].includes(cmd[0]))return;
     e.preventDefault();e.stopImmediatePropagation();
     if(e.repeat&&!['prev','next','later','prior','louder','quieter','zoomIn','zoomOut'].includes(cmd[0]))return;
     cmd[3]();
   },true);
 }
 const knobs={ramp:'',gate:false,equalize:false,hue:0,scaleMask:100,sizeMask:100,angleMask:0,xMask:0,yMask:0,reverseMask:false};
 function mount(){
   $('libTab').onclick=$('expandLib').onclick=()=>{
     const on=$('libTab').ariaPressed!=='true';
     selectBin(false);$('storyPane').classList.toggle('libraryOnly',on);$('storyPane').scrollTop=0;
     $('storyBtn').ariaPressed=String(!on);$('libTab').ariaPressed=String(on);
     $('expandLib').title=on?'Зохиол руу буцах':'Загварын санг томруулах';
   };
   $('razor').onclick=()=>tool($('razor').ariaPressed!=='true');
   $('magnet').onclick=()=>{
     $('magnet').ariaPressed=String($('magnet').ariaPressed!=='true');
     notice($('magnet').ariaPressed==='true'?'V1 дээр тайрах, устгахад завсар хаагдана.':'Завсар автоматаар хаахгүй.');
   };
   $('zoom').oninput=()=>{reel();$('playhead').style.left=clipOffset()+clock*pixels+'px'};
   $('tracks').addEventListener('wheel',ev=>{if(ev.ctrlKey){ev.preventDefault();zoom(ev.deltaY<0?1:-1)}},{passive:false});
   const menu=document.createElement('div');menu.id='rightClick';menu.setAttribute('popover','auto');document.body.append(menu);
   $('batchActions').innerHTML='<div class="wrap6"><span class="tag6" id="selCount"></span><button id="makeGroup">Бүлэглэх</button><button id="rip">Завсаргүй хасах</button></div>';
   $('makeGroup').onclick=()=>batch(focusClip()?.group?'ungroup':'group');$('rip').onclick=()=>remove(true);
   for(let id of ['deleteCut','remove','copyCut','copy','splitCut','cut']){
     let old=$(id).onclick;$(id).onclick=e=>{
       if(tab!=='clip'||!focusClip())return old(e);
       if(['splitCut','cut'].includes(id))cut('split');
       else if(['deleteCut','remove'].includes(id))remove();
       else duplicate();
     };
   }
   $('proTools').innerHTML=`
   <details id="speedBox"><summary>Хурдны муруй ба дуу</summary>
    <select id="pro_ramp"><option value="">Тогтмол</option><option value="up">Аажмаар хурдасгах</option><option value="down">Аажмаар удаашруулах</option><option value="peak">Голд нь хурдасгах</option><option value="dip">Голд нь удаашруулах</option></select>
    <label class="check"><input type="checkbox" id="pro_gate">Нам шуугианыг дарах</label>
    <label class="check"><input type="checkbox" id="pro_equalize">Дууны оргил түвшин тааруулах</label>
    <div class="pair"><input type="number" id="gainValue" value="100" min="0" max="200" aria-label="Чанга сул · %"><button id="gainPoint">◇ Дуу · %</button></div><div class="wrap6" id="gainList"></div></details>
   <details id="masksBox"><summary>Маск, өнгөний нарийн тохиргоо</summary>
    <div class="pair">${[['scaleMask','Өргөн',1,180],['sizeMask','Өндөр',1,180],['xMask','Байрлал X',-100,100],['yMask','Байрлал Y',-100,100],['angleMask','Өнцөг',-180,180],['hue','Өнгө · °',-180,180]].map(([k,t,a,b])=>'<label>'+t+'<input type="number" min="'+a+'" max="'+b+'" id="pro_'+k+'"></label>').join('')}</div>
    <label class="check"><input type="checkbox" id="pro_reverseMask">Маск урвуулах</label>
    <p class="hint">Доорх «Маск» цэсээс хэлбэр сонгоорой.</p></details>`;
   for(let k in knobs){
     let el=$('pro_'+k);
     el.onchange=()=>{
       let c=focusClip();if(!c||film.locks[c.lane])return;
       remember();c[k]=el.type==='checkbox'?el.checked:el.type==='number'?bound(+el.value,+el.min,+el.max):el.value;
       if(k==='ramp'){c.low=0;c.high=1}
       changedFilm(c);
     };
   }
   $('gainPoint').onclick=()=>{
     let c=focusClip();if(!c||film.locks[c.lane])return;let t=snapFrame(bound(clock-c.start,0,c.len));remember();
     c.volumeKeys=(c.volumeKeys||[]).filter(k=>Math.abs(k.t-t)>.01);c.volumeKeys.push({t,g:bound(+$('gainValue').value,0,200)});
     c.volumeKeys.sort((a,b)=>a.t-b.t);changedFilm(c);
   };
 }
 return {bind,layout,clear,reset,read,sync,decorate,pointer,range,startAt,stopAt,single,sample,slice,gain,commands,cut,targets};
})();
