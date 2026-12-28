// Local analysis. Work on a separate media element; commit edits as one undo step.
const Assist=(()=>{
 function speech(pcm,c){
   const n=Math.round(c.len*30),keep=[];
   for(let i=0;i<n;i++){
     let energy=0;
     for(let j=0;j<735;j+=7){
       let t=i/30+j/22050,v=pcm[Math.round(Pro.sample(c,t,1/22050)*22050)]||0;energy+=v*v;
     }
     if(energy<105*330*330)continue;
     let tail=keep.at(-1);
     if(!tail||i-tail[1]>10)keep.push([Math.max(0,i-4),i+1]);else tail[1]=i+1;
   }
   return keep.filter(([a,b])=>b-a>3).map(([a,b])=>[a/30,Math.min(b+5,n)/30]);
 }
 function commit(c,ranges){
   if(!ranges.length)return notice('Ялгаж болох хэсэг олдсонгүй.');
   if(ranges.length+film.clips.length>501)return notice('Нийт 500 хүртэл клип хадгална.');
   let cursor=c.start;
   const rows=ranges.map(([a,b])=>{
     let out=sliceClip(c,a,b);out.id=filmId();out.group='';out.start=snapFrame(cursor);cursor+=out.len;
     if(a>.001)out.fadeIn=0;if(b<c.len-.001)out.fadeOut=0;return out;
   });
   remember();film.clips.splice(film.clips.indexOf(c),1,...rows);
   changedFilm(rows[0],rows[0].start);notice(rows.length+' хэсэг · '+hundred(cursor-c.start)+' секунд. Ctrl Z дарж буцаана.');
 }
 function offset(prev,next,w,h,cx,cy,r=7){
   let best=Infinity,mx=0,my=0;
   const radius=6;
   if(cx<r+radius||cy<r+radius||cx>=w-r-radius||cy>=h-r-radius)return null;
   let min=255,max=0;
   for(let y=-radius;y<=radius;y+=2)for(let x=-radius;x<=radius;x+=2){
     let i=(cy+y)*w+cx+x;min=Math.min(min,prev[i]);max=Math.max(max,prev[i]);
   }
   if(max-min<20)return null;
   for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++){
     let cost=.8*(i*i+j*j);
     for(let y=-radius;y<=radius;y+=2){
       let idx=(cy+y)*w+cx,delta=j*w+i;
       for(let x=-radius;x<=radius;x+=2)cost+=Math.abs(prev[idx+x]-next[idx+x+delta]);
       if(cost>=best)break;
     }
     if(cost<best){best=cost;mx=i;my=j}
   }
   return best>49*46?null:[mx,my];
 }
 function motion(prev,next,w,h){
   const offsets=[];
   for(let y=18;y<h-16;y+=20)for(let x=18;x<w-16;x+=26){let d=offset(prev,next,w,h,x,y);if(d)offsets.push(d)}
   if(offsets.length<3)return [0,0];
   return [0,1].map(k=>offsets.map(v=>v[k]).sort((a,b)=>a-b)[Math.floor(offsets.length/2)]);
 }
 async function scan(c,mode){
   if(c.len>60)throw Error('Дүрс шинжлэхдээ клипийг 60 секунд хүртэл хуваана уу.');
   const el=await mediaElement(film.pool[c.src]),canvas=document.createElement('canvas');
   const w=canvas.width=192,h=canvas.height=108,g=canvas.getContext('2d',{willReadFrequently:true});
   let prev,dx=0,dy=0,last=0,points=[],ranges=[],step=mode==='detect'?6:3;
   try{
     for(let i=0;i<Math.round(c.len*30)&&!abort;i+=step){
       let t=i/30,source=bound(mediaTime(c,t),0,Math.max(0,el.duration-1/30));
       if(Math.abs(el.currentTime-source)>.001)await new Promise((ok,fail)=>{
         let timer=setTimeout(()=>fail(Error('Видео уншсангүй.')),6500);
         el.onseeked=()=>{clearTimeout(timer);ok()};el.currentTime=source;
       });
       g.drawImage(el,0,0,w,h);const rgb=g.getImageData(0,0,w,h).data,y=new Uint8Array(w*h);
       let diff=0;
       for(let n=0;n<y.length;n++){let k=n*4;y[n]=(rgb[k]+2*rgb[k+1]+rgb[k+2])>>2;if(prev)diff+=Math.abs(prev[n]-y[n])}
       if(mode==='detect'){
         if(diff/y.length>42&&t-last>.39&&c.len-t>.39){ranges.push([last,t]);last=t}
       }else{
         if(prev){
           const [a,b]=mode==='track'?offset(prev,y,w,h,Math.round(w/2+dx),Math.round(h/2+dy),12)||[0,0]:motion(prev,y,w,h);
           dx+=a;dy+=b;
         }
         points.push({t,dx,dy});
       }
       prev=y;notice('Кадр шинжилж байна · '+Math.round(100*t/c.len)+'%');
     }
   }finally{el.removeAttribute('src');el.load()}
   if(abort)return;
   if(mode==='detect'){
     if(!ranges.length)return notice('Огцом солигдсон кадр олдсонгүй.');
     ranges.push([last,c.len]);return commit(c,ranges);
   }
   if(!points.some(p=>p.dx||p.dy))return notice('Хөдөлгөөн илэрсэнгүй. Тод ялгарах дүрстэй клип сонгоно уу.');
   const keys=points.map(({t,dx,dy},i)=>{
     const p=activeCam(c,t),window=points.slice(Math.max(0,i-5),i+6),average=k=>window.reduce((n,v)=>n+v[k],0)/window.length;
     const r=filmRect(c,1920,aspect==='16:9'?1080:1920*16/9,t),angle=p.rot*Math.PI/180;
     const vx=(dx-(mode==='track'?0:average('dx')))*r.bw/(w*Math.max(.01,1-(c.left+c.right)/100))*(c.flipX?-1:1);
     const vy=(dy-(mode==='track'?0:average('dy')))*r.bh/(h*Math.max(.01,1-(c.top+c.bottom)/100))*(c.flipY?-1:1);
     return {t,x:bound(p.x-100*(vx*Math.cos(angle)-vy*Math.sin(angle))/1920,-150,250),
       y:bound(p.y-100*(vy*Math.cos(angle)+vx*Math.sin(angle))/(aspect==='16:9'?1080:1920*16/9),-150,250),
       rot:p.rot,alpha:p.alpha,zoom:Math.min(600,p.zoom*(mode==='track'?1:1.07))};
   });
   remember();c.keys=keys;changedFilm(c,c.start);
   notice('Хөдөлгөөний '+keys.length+' цэг үүсгэлээ. Урьдчилан үзээд Ctrl Z дарж буцааж болно.');
 }
 async function run(mode){
   let c=focusClip();if(!c||busy||film.locks[c.lane]||c.still!=null)return;
   stop();abort=false;lock(true);
   try{
     if(mode==='quiet'){
       let pcm=await decodeSamples(c.src);if(!pcm.length)throw Error('Дууны зам олдсонгүй.');
       let keep=speech(pcm,c);if(!abort)commit(c,keep);
     }else await scan(c,mode);
   }catch(e){report(e)}
   finally{lock(false);if(abort)notice('Шинжилгээг цуцаллаа.');await jump(clock)}
 }
 function bind(){
   const box=document.createElement('details');box.id='assist';
   box.innerHTML='<summary>Автоматаар засах</summary><div class="wrap6"><button id="quiet">Чимээгүй зай хасах</button><button id="detect">Үзэгдлээр хуваах</button><button id="stabilize">Чичиргээ багасгах</button><button id="track">Төвийн цэг дагах</button></div><p class="hint">Сонгосон клипт үйлчилнэ. Дүрс шинжилгээ 60 секунд хүртэл. Дагах ба тогтворжуулах үед хөдөлгөөний цэгүүд солигдоно.</p>';
   $('proTools').prepend(box);for(let k of ['quiet','detect','stabilize','track'])$(k).onclick=()=>run(k);
 }
 function sync(c){
   $('assist').hidden=!['audio','video'].includes(clipType(c))||c.still!=null;
   for(let k of ['detect','stabilize','track'])$(k).hidden=c.lane<0;
   for(let b of $('assist').querySelectorAll('button'))b.disabled=!!film.locks[c.lane];
 }
 return {bind,sync,offset,motion,speech,run};
})();
