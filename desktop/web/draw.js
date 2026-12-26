/* All animation is a pure function of the integer frame on a 30 fps clock. */
window.Rainy = (() => {
  const tau = Math.PI * 2, clamp = t => Math.max(0, Math.min(1,t));
  const motion = window.Motion || {
    ease: t => 1-(1-t)**3,
    along: (a,b,t) => a.map((v,i) => v+(b[i]-v)*(t<.5 ? 4*t**3 : 1-(-2*t+2)**3/2))
  };
  const images = new Map();
  async function load(url,mask=false) {
    if (!url || images.has(url)) return;
    const im = new Image();
    im.src = url;
    await im.decode();
    if (!mask) { images.set(url,im); return; }
    const tile = document.createElement('canvas');
    tile.width=im.width; tile.height=im.height;
    const g = tile.getContext('2d');
    g.drawImage(im,0,0);
    const pix = g.getImageData(0,0,tile.width,tile.height);
    for(let i=0;i<pix.data.length;i+=4) {
      pix.data[i+3]=pix.data[i];
      pix.data[i]=pix.data[i+1]=pix.data[i+2]=255;
    }
    g.putImageData(pix,0,0); images.set(url,tile);
  }
  async function preload(m) {
    const used = new Set([...Object.values(m.icons), ...m.scenes.map(s=>s.photo)]);
    for (const key of images.keys()) if (!used.has(key)) images.delete(key);
    await Promise.all([...Object.values(m.icons).map(src=>load(src,true)), ...m.scenes.map(s=>load(s.photo))]);
  }
  function measure(m) {
    let frames=0;
    m.scenes.forEach(s => {s.start=frames; frames+=s.frames});
    return m.frames=frames;
  }
  function at(m,n) {
    const i=m.scenes.findIndex(s=>n<s.start+s.frames);
    return i<0 ? m.scenes.length-1 : i;
  }
  function paint(canvas,m,n) {
    const ctx=canvas.getContext('2d',{alpha:false});
    const i=at(m,n), s=m.scenes[i], f=Math.max(0,n-s.start);
    const fade=Math.min(m.fade,s.frames);
    if(i && f<fade) scene(ctx,m,i-1,1);
    if(i && f<fade) {
      const u=(f+1)/fade;
      // Blend completed layers rather than changing the opacity of each primitive.
      const tile=canvas.layer ||= document.createElement('canvas');
      if(tile.width!==canvas.width || tile.height!==canvas.height) {
        tile.width=canvas.width;tile.height=canvas.height;
      }
      scene(tile.getContext('2d'),m,i,f/s.frames);
      ctx.globalAlpha=u*u*(3-2*u);ctx.drawImage(tile,0,0);ctx.globalAlpha=1;
    } else scene(ctx,m,i,f/s.frames);
    return i;
  }
  function scene(g,m,i,t) {
    const s=m.scenes[i], a=s.accent, ratio=m.size[0]/m.size[1], wide=ratio>1.25;
    const W=wide?1600:900, H=W/ratio;
    const x=wide?W*.731:W*.5, y=wide?H*.46:H*.34;
    const scale=wide?1:ratio<.8?.99:.73;
    const u=motion.ease(clamp(t*5)), phase=t*tau;
    const fill=(color)=>g.fillStyle=color;
    const circle=(cx,cy,r,color)=>{
      g.beginPath();g.arc(cx,cy,r,0,tau);fill(color);g.fill();
    };
    const rect=(x,y,w,h,r,c)=>{
      g.beginPath();g.roundRect(x,y,w,h,r);fill(c);g.fill();
    };
    const path=(color,width=2)=>{g.strokeStyle=color;g.lineWidth=width;g.stroke()};
    const glow=(x,y,r,c)=>{
      const grad=g.createRadialGradient(x,y,0,x,y,r);
      grad.addColorStop(0,c);grad.addColorStop(1,c.slice(0,7)+'00');
      circle(x,y,r,grad);
    };
    const font=(px,weight=700)=>g.font=weight+' '+px+'px "Segoe UI",Arial,sans-serif';
    function words(txt,cx,cy,width,size,rows,align,col,weight=700) {
      let lines;
      for(;size>=10;size-=2) {
        lines=[''];font(size,weight);
        for (let word of txt.split(/\s+/)) {
          const next=(lines.at(-1)+' '+word).trim();
          if (g.measureText(next).width<=width) lines[lines.length-1]=next;
          else if (lines.at(-1)) lines.push(word); else lines[0]=word;
        }
        if(lines.length<=rows && lines.every(l=>g.measureText(l).width<=width))break;
      }
      g.textAlign=align;g.textBaseline='middle';fill(col);
      lines.forEach((l,j)=>g.fillText(l,cx,cy+(j-(lines.length-1)/2)*size*1.08,width));
    }
    g.save();g.scale(g.canvas.width/W,g.canvas.height/H);
    g.imageSmoothingQuality='high';
    g.lineCap='round';
    if(s.aiArt&&s.photo&&images.has(s.photo)){
      const im=images.get(s.photo),glide=.5-.5*Math.cos(t*Math.PI)
      const view=rainyCamera(s.camera,t)
      if(view){
        const [,cx,cy,z]=view
        const factor=Math.max(W/im.width,H/im.height)*z/100
        const w=im.width*factor,h=im.height*factor
        g.drawImage(im,(W-w)*(.5+cx/200),(H-h)*(.5+cy/200),w,h)
      }else{
      const prompt=s.visualPrompt||s.subtitle
      const pan=/баруун|давхи|нис|хурд/i.test(prompt)?1:/зүүн/i.test(prompt)?-1:0
      const k=Math.max(W/im.width,H/im.height)*(1.04+.1*(/холдо|ухар|цааш/i.test(prompt)?1-glide:glide))
      g.drawImage(im,(W-im.width*k)*(.5+pan*(glide-.5)*.9),(H-im.height*k)*.5,im.width*k,im.height*k)
      }
      for(const item of s.vectors||[]){
        g.save()
        g.translate(item.dx*glide*W/1000,item.dy*glide*H/1000)
        g.fillStyle=item.color
        g.beginPath()
        for(const [px,py] of item.points)g.lineTo(px*W/1000,py*H/1000)
        g.closePath()
        g.fill()
        g.restore()
      }
      if(m.captions){
        const grad=g.createLinearGradient(0,H*.6,0,H)
        grad.addColorStop(0,'#070b1400');grad.addColorStop(1,'#070b14e6')
        g.fillStyle=grad;g.fillRect(0,H*.6,W,H*.4)
        words(s.subtitle,W*.5,H*.84,W*.81,Math.min(W,H)*.05,4,'center','#ffffff',650)
      }
      g.restore();return
    }
    const space=s.effect==='orbit';
    fill(space?'#04081c':'#0d1122');g.fillRect(0,0,W,H);
    glow(x,y,W*.68,space?'#41478abc':a+'4a');
    glow(W*.2,H*1.2,W*.9,space?'#793f776c':'#45316d75');
    if (space || s.effect==='particles') {
      let seed=19;
      function random(){seed=(seed*16807)%2147483647;return seed/2147483647}
      g.save();g.translate(W*.5,H*.5);g.rotate(-.38);
      for(let k=0;k<(space?1350:210);k++) {
        const sx=(random()-.5)*W*1.65+20*t,sy=(random()-.5)*H*1.6;
        const r=random()**4*2.1+.35;
        g.globalAlpha=.48+.35*Math.sin(k+phase);
        circle(sx,sy,r,'#fff7db');
        if(r>2.32)glow(sx,sy,r*6,'#aecbffaa');
      }
      g.restore();
    }
    g.save();g.translate(x,y+12*Math.sin(phase));g.scale(scale*(.91+.09*u),scale*(.91+.09*u));
    const icon=(cx,cy,r)=>{
      const im=images.get(m.icons[s.icon]);
      if(im) g.drawImage(im,cx-r,cy-r,2*r,2*r);
    };
    const shotCam=rainyCamera(s.camera,t);
    if(shotCam){g.translate(-shotCam[1]*.78,-shotCam[2]*.78);g.scale(shotCam[3]/110,shotCam[3]/110)}
    if(s.model3d==='custom'&&s.parts?.length&&!s.photo){
      const palette={mint:'#56e7c3',pearl:'#e8ecfa',gold:'#ffb853',coral:'#ff634c',blue:'#318aff',navy:'#182344',glass:'#7ceaff',steel:'#8997b1',soil:'#845238',green:'#237457',meadow:'#8cbf45',slate:'#50678a',ochre:'#c98034',rose:'#ff8da6'};
      const act=s.action58;
      const f=.5-.5*Math.cos(t*Math.PI);
      if(act==='drive')g.translate(270*(f-.5),0);
      if(act==='fly')g.translate(325*(f-.5),60*Math.cos(t*Math.PI));
      if(act==='rise')g.translate(0,240*(.5-f));
      if(act==='fall')g.translate(0,230*(t*t-.5));
      const yaw=act==='spin'?t*tau:act==='still'?0:.42*(t-.5),sn=Math.sin(yaw),cs=Math.cos(yaw);
      const bounds=s.parts.map(p=>Math.max(Math.abs(p[2])+p[5]/2,Math.abs(p[3])+p[6]/2,Math.abs(p[4])+p[7]/2));
      const k=270/Math.max(.01,...bounds);
      const blocks=s.parts.map(p=>({p,z:p[4]*cs-p[2]*sn})).sort((a,b)=>(a.z+2*a.p[3])-(b.z+2*b.p[3]));
      for(const {p,z} of blocks){
        const [type,col,X,Y,Z,w,h,d]=p;
        g.save();g.translate(k*(X*cs+Z*sn),k*(z*.33-Y*.94));g.scale(k,k);g.rotate(-(p[10]||0)*Math.PI/180);
        const shade=g.createLinearGradient(-w/2,0,w/2,h*.4);
        shade.addColorStop(0,palette[col]||a);shade.addColorStop(1,'#24324b');
        fill(shade);g.beginPath();
        if(type==='cone'){g.moveTo(0,-h/2);g.lineTo(-w/2,h/2);g.lineTo(w/2,h/2);g.closePath()}
        else if(type==='box')g.rect(-w/2,-h/2,w,h);
        else g.ellipse(0,0,w/2,Math.max(h/2,d*.165),0,0,tau);
        g.fill();g.restore();
      }
    }else if(s.photo && images.get(s.photo)) {
      const im=images.get(s.photo), k=Math.min(600/im.width,560/im.height)*(.94+.06*t);
      g.drawImage(im,-im.width*k/2,-im.height*k/2,im.width*k,im.height*k);
    } else if(space) {
      g.rotate(-.35+.075*t);
      const r=218+9*t;
      glow(0,0,450,'#ffb78965');
      function rings(front){
        for(let j=0;j<98;j++){
          if((j>51&&j<57)||j===72)continue;
          const radius=r+48+j*1.58;
          g.beginPath();g.ellipse(0,0,radius,radius*.255,0,front?0:Math.PI,front?Math.PI:tau);
          const alpha=.30+.16*Math.sin(j*.48)+.12*Math.cos(j*1.42);
          path('rgba(255,217,173,'+alpha+')',j%11===0?3:1.7);
        }
      }
      rings(false);
      g.save();
      circle(0,0,r,'#e2ad80');g.clip();
      for(let j=-225;j<228;j+=2) {
        g.beginPath();g.ellipse(0,j-360,620,360,0,0,tau);
        path('rgba(124,56,69,'+(.24+.19*Math.cos(j*.08)+.13*Math.sin(j*.37))+')',3);
      }
      const shade=g.createRadialGradient(-150,-136,12,-84,-80,318);
      ['#fff4ccce','#ffd3ac38','#4e224749','#0a0d31d9','#090f28','#98798b'].forEach((c,j)=>
        shade.addColorStop([0,.43,.64,.82,.96,1][j],c));
      circle(0,0,r,shade);
      g.restore();rings(true);
      glow(-185,-144,94,'#ffdea490');
      const moonX=292-39*t;
      circle(moonX,-181,26,'#4e4b67');circle(moonX-5,-187,21,'#dcc6b9');
    } else if(s.effect==='chart'){
      const percent=s.subtitle.match(/(\d+(?:[.,]\d+)?)\s*%/);
      const f=percent?clamp(Number(percent[1].replace(',','.'))/100):1;
      g.beginPath();g.arc(0,0,206,0,tau);path('#ffffff17',44);
      g.beginPath();g.arc(0,0,206,-tau/4,tau*(f*motion.ease(clamp(t*1.7))-.25));path(a,44);
      for(let j=0;j<60;j++){g.rotate(tau/60);rect(0,-264,3,j%5?8:20,1,a+'ac')}
      if(percent)words(percent[0],0,0,326,98,1,'center','#ffffff',800);
      else icon(0,0,94);
    } else if(s.effect==='route'||s.effect==='flow'){
      for(let j=-5;j<6;j++){
        g.beginPath();g.moveTo(-310,j*55);g.lineTo(310,j*55);
        g.moveTo(j*55,-275);g.lineTo(j*55,275);path('#ffffff0e');
      }
      const points=[[-240,148],[-85,-36],[78,58],[240,-164]];
      points.forEach((pt,j)=>{
        if(j) {
          const prev=points[j-1],end=motion.along(prev,pt,clamp(t*4-j+1));
          g.beginPath();g.moveTo(...prev);g.lineTo(...pt);path('#ffffff22',9);
          g.beginPath();g.moveTo(...prev);g.lineTo(...end);path(a,9);
        }
        circle(...pt,32,'#242c42');circle(...pt,17,t*4>=j?a:'#646b92');
      });
      icon(240,-241,47);
    } else if(s.effect==='waves'){
      for(let j=-25;j<=25;j++) {
        const h=(10+142*(.5+.5*Math.sin(j*.3+phase*2))*Math.cos(j*.06))*(.4+.6*Math.abs(Math.sin(j*13)));
        rect(j*12,-h,7,2*h,4,a);
      }
    } else if(s.effect==='coffee'){
      glow(0,48,338,'#ff9c5577');
      g.save();g.rotate(-.16);
      circle(0,0,256,'#46242a');circle(-4,-7,248,'#fff2d3');
      circle(-4,-7,221,'#d7b292');rect(113,-40,136,78,36,'#fcdec0');
      circle(0,0,178,'#fff5e6');circle(0,0,159,'#784123');circle(-4,-4,146,'#c48246');
      for(let j=0;j<8;j++){
        g.beginPath();g.ellipse(0,76-j*22,18+j*12,34,0,0,Math.PI);path('#fff3cf',10);
      }
      rect(-4,-110,8,226,4,'#fff4db');g.restore();
    } else {
      for(let j=0;j<3;j++){
        g.beginPath();g.arc(0,0,182+j*55+16*Math.cos(phase+j),0,tau);
        path(a+'42',2);
      }
      if(s.effect==='phone'){
        rect(-150,-268,300,536,48,a);rect(-144,-262,288,524,44,'#182136');
        rect(-55,-249,110,21,12,'#070f23');icon(0,-50,75);
        for(let j=0;j<3;j++)rect(-98,87+j*34,(j===2?95:190)*u,13,7,j?a+'66':a);
      }else{
        glow(0,0,278,a+'88');circle(0,0,152,a+'3b');icon(0,0,88);
        for(let j=0;j<10;j++) {
          g.rotate(tau/10);circle(0,220+35*Math.sin(phase+j*4),j%3?6:15,a);
        }
      }
    }
    g.restore();
    const left=wide?W*.067:W*.5, align=wide?'left':'center', limit=wide?W*.39:W*.86;
    const ty=wide?H*.464:H*.686;
    const settle=1-Math.exp(-6*t)*Math.cos(10*t);
    rect(W*.065,H*.97,W*.87,4,2,'#ffffff20');
    rect(W*.065,H*.97,W*.87*(i+Math.min(1,settle))/m.scenes.length,4,2,a);
    const title=s.title || s.subtitle;
    const k=String(i+1).padStart(2,'0');
    rect(W*.065,H*.077,40,6,3,a);
    words(k+'   /   '+String(m.scenes.length).padStart(2,'0'), W*.065+58,H*.077,180,22,1,'left','#f3f6ffbd');
    g.globalAlpha=.85+.15*u;
    words(title,left,ty+(1-Math.min(1,settle))*22,limit,wide?106:82,wide?3:2,align,'#fff8ef',800);
    g.globalAlpha=1;
    if(m.captions && s.subtitle){
      const cw=W*.89;
      rect((W-cw)/2,H*.823,cw,H*.119,19,'#060b1cb8');
      words(s.subtitle,W*.5,H*.883,cw-64,wide?35:30,ratio<.8?4:3,'center','#f5f8ff',500);
    }
    g.restore();
  }
  async function player(canvas,m) {
    [canvas.width,canvas.height]=m.size;
    measure(m);await preload(m);
    return n=>paint(canvas,m,Math.max(0,Math.min(n,m.frames-1)));
  }
  return {measure,at,paint,preload,player,mask:url=>images.get(url)};
})();

function rainyCamera(keys,t){
 if(!keys?.length)return null
 const p=Math.min(100,Math.max(0,t*100))
 const n=keys.findIndex(k=>k[0]>=p)
 if(n<1)return keys[n===0?0:keys.length-1]
 const a=keys[n-1],b=keys[n],f=(p-a[0])/(b[0]-a[0]),v=f*f*(3-2*f)
 return a.map((x,i)=>x+(b[i]-x)*v)
}
