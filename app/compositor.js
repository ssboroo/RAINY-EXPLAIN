const bound=(n,a,b)=>Math.min(b,Math.max(a,n)),hundred=n=>Math.round(n*100)/100;
const layerNames={fx:'Эффект',art:'Дүрслэл',text:'Бичвэр',image:'Зураг',video:'Видео',rect:'Дөрвөлжин',circle:'Дугуй',arrow:'Сум'};
const shapeFields={lx:50,ly:45,lw:32,lh:32,angle:0,alpha:100};
const layerFields={curve:'linear',...shapeFields,layerText:'Таны бичвэр',font:'Segoe UI',fontSize:84,bold:true,align:'center',layerColor:'#ffffff',plate:false,anim:'rise',lin:0,lout:5,trim:0};
const baseFields={baseScale:100,baseX:0,baseY:0,baseBG:'#090b16',bright:100,sat:100,transition:'cut',hideLabels:false};
const options={fps:'30',duck:false,capAt:'auto',capSize:49,capColor:'#ffffff',rate:'1',voice:true,voiceVol:100,bgVol:30,audioStart:0,audioTrim:0,audioLength:10,size:'1080p',projectName:'Миний видео'};
let media={},bed=null,chosen=-1,tab='scene',cache=new Map(),audioCache,posters=[],paintToken=0;
function readFields(source,defaults){
  const result={};
  for(let [id,initial] of Object.entries(defaults)){
    let value=source?.[id]??initial,el=$(id);
    if(typeof initial==='number')value=bound(Number.isFinite(+value)?+value:initial,Number(el.min||-1e4),Number(el.max||1e4));
    else if(typeof initial==='boolean')value=!!value;
    else if(el.tagName==='SELECT'&&![...el.options].some(o=>o.value===value))value=initial;
    else if(el.type==='color'&&!/^#[a-f0-9]{6}$/i.test(value))value=initial;
    else value=String(value).slice(0,320);
    result[id]=value;
  }
  return result;
}
function fields(obj,defaults){
  for(let [id,d] of Object.entries(defaults)){
    const v=obj[id]??d;
    if(typeof d==='boolean')$(id).checked=v;else $(id).value=typeof v==='number'?hundred(v):v;
  }
}
function createLayer(type,duration,more={}){
  return {type,...layerFields,lout:duration,keys:[],lw:type==='text'?78:32,lh:type==='text'?21:32,layerColor:type==='text'?'#ffffff':'#9c87ff',...more};
}
function readExtras(it,s){
  Object.assign(it,readFields(s,baseFields),{custom:!!s.custom,autoTitle:!!s.autoTitle,edits:{},layers:[]});
  if(s.spatial)it.spatial=Space.parse(s.spatial);
  it.title=String(s.title??it.title).slice(0,88);
  for(let [k,v] of Object.entries(s.edits||{}).slice(0,500))if(typeof v==='string'&&k!=='__proto__')it.edits[k]=v.slice(0,220);
  for(const l of s.layers||[]){
    if(!Object.hasOwn(layerNames,l.type)||it.layers.length>=40)throw Error('Давхаргын өгөгдөл танигдсангүй.');
    let o={...readFields(l,layerFields),type:l.type,role:['copy','intro'].includes(l.role)?l.role:undefined,src:String(l.src||''),hidden:!!l.hidden,keys:[]};
    for(let key of (l.keys||[]).slice(0,250))if(Number.isFinite(key.t))o.keys.push({t:bound(key.t,0,90),...readFields(key,shapeFields)});
    if(o.type==='fx'){if(!fxMap.has(l.fx)||l.fx.startsWith('trans.'))throw Error('Эффект олдсонгүй.');o.fx=l.fx;o.params=fxParams(fxMap.get(l.fx),l.params)}
    if(o.type==='art')o.art=Object.hasOwn(artNames,l.art)?l.art:'network';
    if(l.linked===true)o.linked=true;
    o.keys.sort((a,b)=>a.t-b.t);it.layers.push(o);
  }
  return it;
}
function usedMedia(rows,track,db){
  let out={};
  for(let key of new Set([track?.src,...rows.flatMap(s=>(s.layers||[]).map(l=>l.src))])){
    if(!key)continue;
    if(!/^m[a-z0-9]+$/.test(key)||!/^data:(image\/(?:jpeg|png|webp)|video\/(?:mp4|webm|quicktime)|audio\/[\w.+-]+);base64,/i.test(db?.[key]))throw Error('Зураг, дуу эсвэл видео файл олдсонгүй.');
    out[key]=db[key];
  }
  return out;
}
function snapshot(){
  let {media,...d}=project();
  return {...structuredClone(d),media};
}
function localTime(){
  const c=timing().clips[pos];return bound(clock-c.start,0,c.dur);
}
function pose(layer,t){
  const keys=layer.keys;
  if(!keys?.length)return layer;
  let i=keys.findIndex(k=>k.t>=t);
  if(!i)return keys[0];if(i<0)return keys.at(-1);
  let a=keys[i-1],b=keys[i],u=Reel.clamp((t-a.t)/Math.max(.0001,b.t-a.t));
  u=curved(layer.curve,u);let obj={};for(let f in shapeFields)obj[f]=a[f]+(b[f]-a[f])*u;
  return obj;
}
function addKey(l,t){
  t=hundred(t);
  let val={t},p=pose(l,t);
  for(let k in shapeFields)val[k]=p[k];
  l.keys=l.keys.filter(k=>Math.abs(k.t-t)>.025);l.keys.push(val);l.keys.sort((a,b)=>a.t-b.t);return val;
}
function openVisual(key){
  if(!cache.has(key)){
    let src=media[key];
    if(!src)throw Error('Медиа файлын өгөгдөл байхгүй байна.');
    const img=src.startsWith('data:image/'),el=img?new Image():document.createElement('video');
    let ready=new Promise((ok,bad)=>{
      el[img?'onload':'onloadeddata']=()=>ok(el);
      el.onerror=()=>bad(Error('Файлыг уншиж чадсангүй. JPG, PNG, WebP, MP4 эсвэл WebM ашиглана уу.'));
      if(!img){el.muted=true;el.preload='auto';el.playsInline=true}
      el.src=src;
    });
    cache.set(key,{ready,el});
  }
  return cache.get(key).ready;
}
async function prepareVisuals(s,t){
  if(s.kind==='show'&&!posters.length){
    posters=await Promise.all([85,87,3,95,49,96,100,29,90,14,54,116,133,13,41,56,92,31,129,50,120,86,70,91].map(i=>data.catalog[i-1].image?imageOf('data:image/webp;base64,'+data.catalog[i-1].image):null));
  }
  for(const l of s.layers||[]){
    if(!l.src||l.hidden||t<l.lin||t>l.lout+.04&&Math.abs(l.lout-s.duration)>.02)continue;
    let el=await openVisual(l.src);
    if(l.type==='video'){
      const to=bound(t-l.lin+l.trim,0,Math.max(0,el.duration-.04));
      if(Math.abs(el.currentTime-to)>.001||el.seeking)await new Promise((ok,bad)=>{
        const done=()=>{clearTimeout(timer);el.removeEventListener('seeked',done);ok()};
        let timer=setTimeout(()=>{el.removeEventListener('seeked',done);bad(Error('Видео кадрыг уншиж чадсангүй.'))},5500);
        el.addEventListener('seeked',done);el.currentTime=to;
      });
    }
  }
}
function drawLayer(l,t,w,h){
  if(l.hidden||t<l.lin||t>=l.lout)return;
  let p=pose(l,t),a=t-l.lin,unit=Math.min(w,h)/1080;
  let bw=w*p.lw/100,bh=h*p.lh/100,x=w*p.lx/100,y=h*p.ly/100,e=1-(1-Reel.clamp(a*2.3))**3;
  ctx.save();ctx.translate(x,y);ctx.rotate(p.angle*Math.PI/180);ctx.globalAlpha=p.alpha/100;
  if(l.anim!=='hold')ctx.globalAlpha*=e;
  if(l.anim==='rise')ctx.translate(0,85*(1-e)*unit);
  if(l.anim==='slide')ctx.translate(-w*.16*(1-e),0);
  if(l.anim==='pop')ctx.scale(.6+.4*e,.6+.4*e);
  if(l.type==='fx')drawEffect(l,a,w,h,bw,bh);
  else if(l.type==='art')paintSymbol(l,bw,bh,a);
  else if(l.type==='text'){
    if(l.plate)box(-bw/2,-bh/2,bw,bh,18*unit,'#07091be3');
    const text=l.anim==='type'?l.layerText.slice(0,Math.ceil(l.layerText.length*a/Math.min(2,(l.lout-l.lin)*.7))):l.layerText;
    typeBlock(text,l.align==='left'?-bw*.46:l.align==='right'?bw*.46:0,0,bw*.93,bh*.9,l.fontSize*unit,l.layerColor,l.bold?700:400,l.align,l.font);
  }else if(l.type==='circle'){
    ctx.beginPath();ctx.ellipse(0,0,bw/2,bh/2,0,0,2*Math.PI);ctx.fillStyle=l.layerColor;ctx.fill();
  }else if(l.type==='rect')box(-bw/2,-bh/2,bw,bh,Math.min(bw,bh)*.08,l.layerColor);
  else if(l.type==='arrow'){
    ctx.scale(bw,bh);ctx.fillStyle=l.layerColor;
    ctx.beginPath();for(let [u,v] of [[-.5,-.09],[.15,-.09],[.15,-.42],[.5,0],[.15,.42],[.15,.09],[-.5,.09]])ctx.lineTo(u,v);ctx.closePath();ctx.fill();
  }else{
    let el=cache.get(l.src)?.el;
    if(el){
      const ew=el.videoWidth||el.naturalWidth,eh=el.videoHeight||el.naturalHeight,k=Math.min(bw/ew,bh/eh);
      if(ew&&eh)ctx.drawImage(el,-ew*k/2,-eh*k/2,ew*k,eh*k);
    }
  }
  ctx.restore();
}
function paintShow(t,w,h,s){
  let g=ctx.createLinearGradient(0,0,w,h);g.addColorStop(0,'#0b1229');g.addColorStop(1,'#29234b');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
  let tiled=s.kind==='show'&&posters.some(Boolean);
  if(tiled){
    const cw=Math.max(w/4,h/3*16/9),ch=cw*9/16;
    ctx.save();ctx.translate(w/2,h/2);ctx.rotate(-.12);
    for(let j=-2;j<=2;j++)for(let i=-3;i<=3;i++){
      let img=posters[((j+2)*7+i+3)%posters.length];if(!img)continue;
      let x=(i-.5+((t*.08)%1)*(j%2?1:-1))*cw,y=(j-.5)*ch;
      ctx.drawImage(img,x+7,y+7,cw-14,ch-14);
    }
    ctx.restore();ctx.fillStyle='#080c20aa';ctx.fillRect(0,0,w,h);
  }else{
    const u=Math.min(w,h);
    for(let j=0;j<3;j++){
      let x=w*(.5+.59*Math.sin(t*.29+j*2)),y=h*(.5+.48*Math.cos(t*.4+j*3));
      let z=ctx.createRadialGradient(x,y,0,x,y,u*.88);z.addColorStop(0,['#764ff2a1','#009caa8c','#543ee599'][j]);z.addColorStop(1,'#16133400');
      ctx.fillStyle=z;ctx.fillRect(0,0,w,h);
    }
    for(let j=0;j<16;j++){
      ctx.save();ctx.translate(w*.5,h*.5);ctx.rotate(j*.07+t*.09);
      const r=u*(.58+.025*j);ctx.lineWidth=u*.002;ctx.strokeStyle='#c8d4ff34';ctx.beginPath();ctx.roundRect(-r,-r,r*2,r*2,r*.42);ctx.stroke();ctx.restore();
    }
  }
}
function baseStart(s,w,h){
  ctx.save();ctx.fillStyle=s.baseBG||baseFields.baseBG;ctx.fillRect(0,0,w,h);
  let a=(s.baseScale??100)/100;
  ctx.translate(w*(.5+(s.baseX||0)/100),h*(.5+(s.baseY||0)/100));ctx.scale(a,a);ctx.translate(-w/2,-h/2);
  if((s.bright??100)!==100||(s.sat??100)!==100)ctx.filter='brightness('+(s.bright??100)+'%) saturate('+(s.sat??100)+'%)';
}
function finishFrame(s,t,clip,w,h,subt){
  ctx.restore();
  composeFilm(clock,w,h);Space.overlay(w,h);
  const lead=(s.layers||[]).find(l=>l.role==='copy');
  if(!lead&&s.kind==='template'&&s.title&&s.title!==data.catalog[s.id-1]?.title&&(!s.autoTitle||!$('captions').checked)){
    const layer=createLayer('text',clip.dur,{layerText:s.title,ly:12,lw:83,lh:15,plate:true,fontSize:54,anim:'slide'});
    drawLayer(layer,t,w,h);
  }
  let same=false;
  for(let l of s.layers||[]){
    let view=Math.abs(l.lout-s.duration)<.02?{...l,lout:clip.dur}:l;
    if(l===lead&&!l.hidden&&t>=l.lin&&t<view.lout&&s.autoTitle&&l.layerText===s.text.slice(0,320)){
      view={...view,layerText:subt.text};same=true;
    }
    drawLayer(view,t,w,h);
  }
  if(s.kind==='designed'&&(s.layers||[]).some(l=>!l.hidden&&l.linked&&t>=l.lin&&t<l.lout&&normalized(l.type==='fx'?l.params?.text||'':l.type==='text'?l.layerText:'')===normalized(subt.text)))same=true;
  if(!same)subtitle(subt.text);
  const q=Reel.clamp(Math.min(t,clip.dur-t)*5);
  if(s.transition?.startsWith('trans.'))transitionFrame(s,t,clip,w,h);
  else if(s.transition&&s.transition!=='cut'&&q<1){
    ctx.save();
    if(s.transition==='zoom'){let z=1+.12*(1-q);ctx.drawImage(screenCanvas,-w*(z-1)/2,-h*(z-1)/2,w*z,h*z)}
    ctx.fillStyle='#060815';
    if(s.transition!=='swipe')ctx.globalAlpha=1-q;
    ctx.fillRect(0,0,s.transition==='swipe'?w*(1-q):w,h);ctx.restore();
  }
}
