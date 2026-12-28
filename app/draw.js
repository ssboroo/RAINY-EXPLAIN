// All planes are time-driven. Seeking and exporting use the same draw functions.
function box(x,y,w,h,r,col){
  ctx.fillStyle=col;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill();
}
function dot(x,y,r,col){
  ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=col;ctx.fill();
}
function stroke(points,col,w=4){
  ctx.lineWidth=w;ctx.strokeStyle=col;ctx.lineCap='round';ctx.lineJoin='round';
  ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.stroke();
}
function typeBlock(t,x,y,maxW,maxH,fs,color,weight=700,align='center',font='Segoe UI'){
  if(!t)return;
  let list;
  do{
    ctx.font=Math.round(weight/100)*100+' '+fs+'px "'+font+'",Arial,sans-serif';list=[];let line='';
    for(const word of t.split(/\s+/)){
      if(line&&ctx.measureText(line+' '+word).width>maxW){list.push(line);line=''}
      line=(line+' '+word).trim();
    }
    if(line)list.push(line);
    if(list.length*fs*1.22<=maxH||fs<=14)break;
    fs-=2;
  }while(true);
  ctx.textBaseline='middle';ctx.textAlign=align;ctx.fillStyle=color;
  list.forEach((s,i)=>ctx.fillText(s,x,y+(i-(list.length-1)*.5)*fs*1.22,maxW));
}
function character(x,y,z,t,pose){
  ctx.save();ctx.translate(x,y);ctx.scale(z,z);ctx.translate(-200,-406);
  const ink='#162034',shift=Math.sin(3*t)*5;
  ctx.translate(0,shift);
  stroke([[90,726],[193,568],[315,726]],ink,14);stroke([[200,348],[196,575]],ink,14);
  for(let i=0;i<2;i++){
    let points=poses[pose][i].map(([a,b],j)=>[a,b+j*Math.sin(t*4+i)*7]);
    stroke(points,ink,13);
    dot(...points.at(-1),11,ink);
  }
  ctx.translate(200,248);ctx.rotate(.06*Math.sin(t*2));
  dot(0,0,148,ink);dot(0,0,137,'#fffdf4');
  for(let x of [-37,65]){
    if(t%3.2<.135)stroke([[x-9,-4],[x+9,-4]],ink,7);
    else dot(x,-5,10,ink);
    stroke([[x-19,-44],[x+11,-49+4*Math.sin(3*t)]],ink,7)
  }
  ctx.beginPath();ctx.ellipse(15,41,37,11+Math.abs(Math.sin(t*10))*22,0,0,Math.PI);ctx.fillStyle=ink;ctx.fill();
  ctx.restore();
}
function paintGraphic(s,t,img,idx){
  const h=screenCanvas.height,w=screenCanvas.width,p=h>w,unit=Math.min(w,h)/1080;
  const W=w/unit,H=h/unit,T=Reel.clamp(t/s.duration),accent=['#90f4c1','#ffcb8f','#8ce5ff','#e1b8ff'][idx%4];
  const lesson=s.kind==='lesson',stick=s.kind==='stick',science=s.kind==='science';
  let g=ctx.createLinearGradient(0,0,W,H);
  g.addColorStop(0,stick?'#fff6dd':lesson?'#0b433f':'#091937');
  g.addColorStop(1,stick?'#f1c9a8':lesson?'#071d28':'#362867');
  ctx.save();ctx.scale(unit,unit);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  if(img){
    let k=Math.min(W/img.width,H/img.height);
    ctx.save();ctx.translate(W/2,H/2);
    if(s.kind==='photo')k*=1+.075*T;
    ctx.drawImage(img,-img.width*k/2,-img.height*k/2,img.width*k,img.height*k);
    ctx.restore();
    if(s.kind==='photo'&&s.title){box(60,65,W-120,126,24,'#101627d0');typeBlock(s.title,W/2,128,W-174,104,54,'white')}
    if(s.kind==='template'){
      box(42,H-18,(W-84)*T,8,4,accent);
      if(p)typeBlock(s.title,W/2,H*.195,W-135,280,78,'white');
    }
    ctx.restore();return;
  }
  let delay=cue([{start:0,dur:s.duration,cues:[0,s.duration*.5]}],'1+0.06');
  const pop=spring({t:t-delay,config:{damping:16,stiffness:130}});
  const ease=Reel.ease.out(Reel.clamp(t/.7));
  const rng=Reel.rng(1024+idx);
  for(let i=0;i<64;i++){
    let x=(rng()*W+t*11)%W,y=(rng()*H+t*2)%H;
    dot(x,y,1+rng()*3,stick?'#a44a2d26':'#dce6fc42');
  }
  let col=stick?'#162034':'#f4f2ff';
  if(stick){
    character(p?W*.38:W*.22,p?H*.57:H*.47,p?1.45:1.25,t,['point','raise','think','cheer'][idx%4]);
    const a=p?92:W*.42,b=p?H*.11:190,bw=p?W-184:W*.5,bh=p?395:466;
    box(a,b+15,bw,bh,52,'#172536');box(a,b+40*(1-ease),bw,bh,52,'#fffdf4');
    typeBlock(s.title,a+bw/2,b+bh/2,bw-85,bh-65,74,col);
    dot(a+52,b+bh+68,30,'#172536');dot(a+12,b+bh+120,19,'#172536');
  }else if(science){
    const x=p?W/2:W*.68,y=p?H*.56:H*.45;
    const r0=ctx.createRadialGradient(x,y,16,x,y,360);
    r0.addColorStop(0,'#ffc45f88');r0.addColorStop(1,'#ffd05300');dot(x,y,360,r0);
    for(let i=0;i<3;i++){
      const r=(180+110*i)*(.85+.15*pop),b=r*.42;
      ctx.save();ctx.translate(x,y);ctx.rotate(-.35+i*.14);
      ctx.beginPath();ctx.ellipse(0,0,r,b,0,0,Math.PI*2);ctx.strokeStyle='#bbccee70';ctx.lineWidth=3;ctx.stroke();
      const a=i*2+t*(1.55-i*.37);let px=Math.cos(a)*r,py=Math.sin(a)*b;
      const shade=ctx.createRadialGradient(px-12,py-10,2,px,py,34);
      shade.addColorStop(0,'white');shade.addColorStop(.42,['#71e4ff','#ffb078','#a992ff'][i]);shade.addColorStop(1,'#18152f');
      dot(px,py,27+i*4,shade);ctx.restore();
    }
    dot(x,y,65+4*Math.sin(t*3),'#ffdb77');dot(x-12,y-12,40,'#ffe9ac');
    typeBlock(s.title,p?W/2:W*.24,p?H*.21:H*.42,p?W*.83:W*.38,p?410:500,83,col);
  }else if(lesson){
    for(let i=0;i<W;i+=72)stroke([[i,0],[i,H]],'#ffffff0b',2);
    for(let i=0;i<H;i+=72)stroke([[0,i],[W,i]],'#ffffff0b',2);
    typeBlock(s.title,W/2,H*.19,W*.84,H*.24,77,col);
    let keys=terms(s.text).slice(0,3);
    if(!keys.length)keys=[s.title];
    keys.forEach((k,i)=>{
      let x=p?W/2:W/2+(i-(keys.length-1)/2)*530,y=p?H*.37+i*291:H*.55;
      let a=Reel.clamp((t-i*.23)*2.5);
      ctx.save();ctx.globalAlpha=a;ctx.translate(0,60*(1-Reel.ease.out(a)));
      if(i){if(p)stroke([[x,y-190],[x,y-110]],accent,5);else stroke([[x-316,y],[x-215,y]],accent,5)}
      box(x-214,y-93,428,186,31,accent);typeBlock(k,x,y,382,115,51,'#092436');
      ctx.restore();
    });
  }else if(s.kind==='chart'){
    const nums=s.text.match(/\d+(?:[.,]\d+)?\s*(?:%|₮|сая|мянга|тэрбум|хувь)?/g)||[];
    const values=nums.slice(0,5).map(k=>parseFloat(k.replace(',','.')));
    typeBlock(s.title,W/2,H*.185,W*.83,H*.24,72,col);
    if(!values.length)typeBlock(s.text,W/2,H*.5,W*.76,H*.38,64,accent);
    values.forEach((v,i)=>{
      let gap=W*.78/values.length,x=W*.11+gap*(i+.5);
      let ht=(H*.32)*v/Math.max(1,...values)*Reel.ease.out(Reel.clamp((t-i*.15)*1.25));
      box(x-gap*.32,H*.74-ht,gap*.64,ht+5,12,i%2?accent:'#a699ff');
      typeBlock(nums[i],x,H*.74-ht-53,gap*.93,94,64,col);
    })
  }else{
    let x=p?W/2:W*.74,y=p?H*.56:H*.455;
    for(let i=0;i<6;i++){
      ctx.save();ctx.translate(x,y);ctx.rotate(.18*t+.35*i);let a=(346-i*48)*(.74+.26*pop);
      ctx.beginPath();ctx.roundRect(-a,-a,a*2,a*2,a*.45);ctx.lineWidth=13;
      ctx.strokeStyle=i%2?accent:'#948bff';ctx.stroke();ctx.restore()
    }
    dot(x,y,62+8*Math.sin(t*4),accent);
    typeBlock(s.title,p?W/2:W*.28,(p?H*.185:H*.44)+100*(1-ease),p?W*.86:W*.44,p?400:610,96,col);
  }
  ctx.restore();
}
function subtitle(line){
  if(!line||!$('captions').checked)return;
  const w=screenCanvas.width,h=screenCanvas.height,p=h>w;
  const unit=Math.min(w,h)/1080,W=w/unit,H=h/unit;
  ctx.save();ctx.scale(unit,unit);
  let fs=+$('capSize').value||49,stack=[];
  do{
    ctx.font='600 '+fs+'px "Segoe UI",Arial,sans-serif';
    stack=[];let line1='';
    for(const k of line.split(/\s+/)){
      if(line1&&ctx.measureText(line1+' '+k).width>W*.83){stack.push(line1);line1=''}
      line1=(line1+' '+k).trim();
    }
    if(line1)stack.push(line1);if(stack.length<=(p?3:2))break;fs-=2;
  }while(fs>26);
  const lh=fs*1.27,hb=lh*stack.length+27,above=active.id===119&&sceneTime>=4&&sceneTime<8.5;
  let y=above?30:H-(p?210:active.id===41?132:70)-hb;
  if($('capAt').value==='top')y=38;
  if($('capAt').value==='center')y=(H-hb)/2;
  if($('capAt').value==='bottom')y=H-hb-50;
  let width=Math.min(W*.94,Math.max(0,...stack.map(x=>ctx.measureText(x).width))+76);
  box((W-width)/2,y,width,hb,18,'rgba(7,10,20,.86)');
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=$('capColor').value;
  stack.forEach((s,i)=>ctx.fillText(s,W/2,y+14+lh*(i+.5),W*.87));ctx.restore();
}
