const $=id=>document.getElementById(id);
const cats=['Бүх ангилал','Бүтээгдэхүүн ба апп','Богино видео','AI ба технологи','Баримтат өгүүлэмж','Бизнес, түүх ба газрын зураг','Шинжлэх ухаан ба инженерчлэл','Сэтгэл зүй ба ном','Дүрслэл ба дизайн'];
const fmt=t=>'0'+Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const screenCanvas=$('screen'),ctx=screenCanvas.getContext('2d',{alpha:false});
let data,importMap,selected,st,aspect='16:9',clock=0,length=20,playing=false,raf=0,seq=0,dirty=false,busy=false,abort=false,lines=[],playingSince=0;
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
    b.onclick=()=>{if(!busy)choose(r)};el.append(b);
  }
}
function updateCopy(redraw=true){
  const txt=$('script').value.trim();
  const pieces=txt.match(/[^.!?\n]+[.!?]*/gu)||[];
  lines=[];
  for(let p of pieces){
    let buf='';
    for(let word of p.trim().split(/\s+/)){
      while(word.length>34){if(buf)lines.push(buf);buf='';lines.push(word.slice(0,34));word=word.slice(34)}
      if(buf.length+word.length>=(aspect==='16:9'?84:54)){lines.push(buf.trim());buf=''}
      buf=(buf+' '+word).trim();
    }
    if(buf)lines.push(buf);
  }
  length=Math.max(st?.meta.duration||selected.duration,Math.ceil(txt.length/15),Math.ceil(lines.length*1.7));
  clock=Math.min(clock,length);
  $('seek').max=length;$('total').textContent=fmt(length);
  $('length').textContent=txt.length+' / 480';
  if(st){st.canvas.ownerDocument.defaultView.rainyCopy=txt;if(redraw)paint(clock)}
}
function caption(t){
  if(!lines.length)return;
  const index=Math.min(lines.length-1,Math.floor(t/length*lines.length));
  const txt=lines[index],w=screenCanvas.width,h=screenCanvas.height;
  const portrait=w<h;
  let fs=portrait?53:47,stack=[],mw=w*(portrait?.83:.81);
  function wrap(){
    ctx.font='600 '+fs+'px "Segoe UI", Arial, sans-serif';
    let out=[],line='';
    for(let word of txt.split(' ')){
      let next=(line+' '+word).trim();
      if(line&&ctx.measureText(next).width>mw){out.push(line);line=word}else line=next;
    }
    out.push(line);return out;
  }
  do{stack=wrap();if(stack.length<=(portrait?3:2)&&stack.every(x=>ctx.measureText(x).width<=mw))break;fs-=2}while(fs>24);
  const lh=fs*1.26,sceneTime=t*st.meta.duration/length;
  // The two percentage captions occupy the bottom edge during the pie-chart comparison.
  const above=selected.i===119 && sceneTime>=4 && sceneTime<8.5;
  const cy=above?(portrait?58:28)+lh*stack.length/2:h-(portrait?260:selected.i===41?155:95)-lh*stack.length/2;
  const bw=Math.min(w*.91,Math.max(...stack.map(x=>ctx.measureText(x).width))+72);
  ctx.fillStyle='rgba(9,10,17,.83)';ctx.beginPath();ctx.roundRect((w-bw)/2,cy-lh*stack.length/2-14,bw,lh*stack.length+28,18);ctx.fill();
  ctx.textBaseline='middle';ctx.textAlign='center';ctx.fillStyle='#fff';
  stack.forEach((x,i)=>ctx.fillText(x,w/2,cy+(i-(stack.length-1)/2)*lh,mw));
}
function paint(t){
  if(!st)return;
  clock=Math.min(length,Math.max(t,0));
  st.seekTo(Math.min(st.meta.duration-.001,clock/length*st.meta.duration));
  ctx.fillStyle=st.meta.bg;ctx.fillRect(0,0,screenCanvas.width,screenCanvas.height);
  for(const c of st.wrapper.querySelectorAll('canvas'))ctx.drawImage(c,0,0,screenCanvas.width,screenCanvas.height);
  ctx.save();caption(clock);ctx.restore();
  $('current').textContent=fmt(clock);$('seek').value=clock;
}
function stop(){cancelAnimationFrame(raf);playing=false;$('play').textContent='▶';$('play').ariaLabel='Тоглуулах'}
function tick(now){
  if(!playing||!st)return;
  paint((now-playingSince)/1000);if(clock>=length)stop();else raf=requestAnimationFrame(tick);
}
function toggle(){
  if(!st||busy)return;
  if(playing){stop();return}
  if(clock>=length-.05||$('play').dataset.first==='1')clock=0;delete $('play').dataset.first;
  playingSince=performance.now()-clock*1000;playing=true;$('play').textContent='Ⅱ';$('play').ariaLabel='Түр зогсоох';raf=requestAnimationFrame(tick);
}
function status(msg){$('message').hidden=!msg;$('message').textContent=msg}
function enable(ok){for(const id of ['play','export','seek'])$(id).disabled=!ok}
async function choose(row,keep=dirty){
  if(busy)return;
  let order=++seq;
  stop();st=null;selected=row;enable(false);clock=0;
  if(!keep){$('script').value=row.text;dirty=false}
  $('name').textContent=row.title;$('group').textContent=String(row.i).padStart(3,'0')+'   /   '+cats[row.cat];
  $('note').textContent='';updateCopy();
  for(let b of document.querySelectorAll('.card'))b.setAttribute('aria-pressed',+b.dataset.id===row.i);
  status('Дүрслэл бэлдэж байна…');ctx.clearRect(0,0,screenCanvas.width,screenCanvas.height);
  const frame=document.createElement('iframe');frame.tabIndex=-1;
  let init='('+installMongolian.toString()+')('+JSON.stringify({text:row.text,title:row.title})+','+JSON.stringify(aspect)+');';
  let hook="window.addEventListener('error',e=>window.sceneError=e.message||'module',true);window.addEventListener('unhandledrejection',e=>window.sceneError=String(e.reason));";
  const early='<script>'+hook+init+'</script><script type="importmap">'+importMap+'</script>';
  frame.srcdoc=data.scenes[row.id].replace('<head>',()=>'<head>'+early);
  $('sandbox').replaceChildren(frame);
  try{
    for(let n=0;n<900;n++){
      if(seq!==order)return;
      let win=frame.contentWindow;
      if(win?.sceneError)throw Error(win.sceneError);
      if(win?.READY&&win.STAGE?.renderCallback){
        st=win.STAGE;
        screenCanvas.width=st.W;screenCanvas.height=st.H;
        updateCopy(false);paint(Math.min(1.8,length*.11));enable(true);$('play').dataset.first='1';status('');
        return;
      }
      await wait(30);
    }
    throw Error('timeout');
  }catch(err){if(seq===order){st=null;console.error(row.id,err);status('Загварыг нээж чадсангүй. Төхөөрөмжийн график хурдатгалыг шалгана уу.')}}
}
function lock(locked){
  busy=locked;
  for(const id of ['script','ai','original','wide','tall','seek','play','voice'])$(id).disabled=locked;
  $('export').querySelector('span').textContent=locked?'Цуцлах':'Видео хадгалах';
  $('grid').inert=locked;
}
function progress(n){$('note').textContent='Видео хадгалж байна · '+Math.round(n*100)+'%'}
async function save(){
  if(busy){abort=true;return}
  if(!st)return;
  if(lines.length>70){$('note').textContent='Тайлбараа 70-аас цөөн хэсэгт хуваана уу.';return}
  const pos=clock;stop();lock(true);abort=false;
  const native=window.pywebview?.api;
  try{
    progress(0);
    if(native){
      const res=await native.begin(selected.i,screenCanvas.width,screenCanvas.height,length,$('voice').checked?lines:[]);
      if(!res){$('note').textContent='Хадгалахыг цуцаллаа.';return}
      if(res.error)throw Error(res.error);
      length=res.duration;$('seek').max=length;$('total').textContent=fmt(length);
      for(let i=0;i<res.frames&&!abort;i++){
        paint(i/30);let jpg=screenCanvas.toDataURL('image/jpeg',.96).split(',')[1];
        if(!(await native.frame(jpg)))throw Error('Кадр хадгалахад алдаа гарлаа.');
        progress((i+1)/res.frames);
      }
      if(!await native.finish(!abort)&&!abort)throw Error('Файл хадгалж чадсангүй.');
    }else{
      const movie=await encode(screenCanvas,length,paint,progress,()=>abort);
      if(movie&&!abort){
        const link=document.createElement('a');link.href=URL.createObjectURL(movie);
        link.download='Rainy-Explain-'+selected.i+'.mp4';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),60000);
      }
    }
    $('note').textContent=abort?'Хадгалахыг цуцаллаа.':'Видео бэлэн боллоо · MP4 · '+screenCanvas.width+' × '+screenCanvas.height;
  }catch(e){if(native)await native.finish(false).catch(()=>{});$('note').textContent=/[а-яөү]/i.test(e.message)?e.message:'Видеог хадгалж чадсангүй. Кодлогч болон сул зайг шалгана уу.';console.error(e)}
  finally{lock(false);paint(pos)}
}
async function boot(){
  let stream=new Blob([Uint8Array.from(atob($('source').textContent.trim()),c=>c.charCodeAt(0))]).stream();
  data=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();
  $('source').remove();
  window.rainyGlossary=data.glossary;
  const imports={};
  for(let [key,src] of Object.entries(data.modules))imports[key]=URL.createObjectURL(new Blob([src],{type:'text/javascript'}));
  importMap=JSON.stringify({imports});
  cats.forEach((s,i)=>$('cat').add(new Option(s,i)));
  $('cat').onchange=gallery;$('search').oninput=gallery;
  $('wide').onclick=$('tall').onclick=e=>{
    if(!selected||busy||e.currentTarget.textContent===aspect)return;
    aspect=e.currentTarget.textContent;
    for(let k of ['wide','tall'])$(k).setAttribute('aria-pressed',$(k).textContent===aspect);
    choose(selected,true);
  };
  $('script').oninput=()=>{dirty=true;updateCopy();$('note').textContent=''};
  $('original').onclick=()=>{$('script').value=selected.text;dirty=false;updateCopy();$('note').textContent=''};
  $('play').onclick=toggle;$('seek').oninput=()=>{stop();delete $('play').dataset.first;paint(+$('seek').value)};
  $('ai').onclick=async()=>{
    let row=classify($('script').value);
    if(!row){$('note').textContent='Сэдвээ монголоор дэлгэрүүлж бичнэ үү.';return}
    dirty=true;$('search').value='';$('cat').value=0;gallery();
    document.querySelector('.card[data-id="'+row.i+'"]').scrollIntoView({block:'nearest'});
    await choose(row,true);$('note').textContent='Дотоод AI сонгосон загвар · '+row.title;
  };
  $('export').onclick=save;
  if(window.pywebview?.api)$('voiceWrap').hidden=false;
  window.addEventListener('pywebviewready',()=>{$('voiceWrap').hidden=false});
  gallery();await choose(data.catalog[86]);
}
boot().catch(e=>{console.error(e);status('Програмыг шинэ Microsoft Edge эсвэл Chrome дээр нээнэ үү.')});
