// Declarative scene generation. The model can choose a layout, never execute arbitrary script.
const artNames={map:'Монголын газрын зураг',network:'Сүлжээ',cart:'Цахим худалдаа',chip:'Чип',book:'Ном',planet:'Гариг',growth:'Өсөлт',decline:'Бууралт',play:'Видео',building:'Барилга',ring:'Хувийн жин'};
const themes=[['#101839','#2bd6cd','#a29bff'],['#1c1034','#c3a3ff','#ff947d'],['#0b2431','#6df1ba','#66b5ff'],['#221934','#ffc572','#ff8889']];
function artPick(t){
 const a=normalized(t);
 return [[/худалдаа|дэлгүүр|бараа|захиал|борлуул|худалдан ав|хямдрал/,'cart'],[/хиймэл оюун|\bai\b|процессор|чип|машин сургалт/,'chip'],[/монгол|аймаг|газрын зураг|улаанбаатар/,'map'],[/унши|боловсрол|хичээл|сургал|сургууль|оюут|номын/,'book'],[/сүлжээ|интернэт|дата|холбоо/,'network'],[/гараг|сансар|одон орон|дэлхий/,'planet'],[/бичлэг|видео|монтаж|кино|кадр/,'play'],[/барилга|хот|орон сууц|байшин/,'building']].find(([r])=>r.test(a))?.[1];
}
function measureFact(t){
 const percent=t.match(/([+−-]?\d+(?:[.,]\d+)?)\s*(%|хув(?:ь|иар|ийн|ьд|ийг|иа|ьд нь)?)/i);
 if(percent)return percent[1]+'%';
 const number=t.match(/([+−-]?\d+(?:[.,]\d+)?)\s*(тэрбум|сая|мянга|төгрөг|₮|км|кг|дахин|ширхэг|хүн|өдөр|сар|минут|секунд|цаг|компани|гаруй|загвар)/i);
 if(number)return number[1]+' '+number[2];
 return '';
}
function directorBG(s,t,w,h){
 const color=s.baseBG||'#101839',a=s.layers?.find(l=>l.type==='art')?.layerColor||'#9084ff';
 const g=ctx.createLinearGradient(0,0,w*.8,h);g.addColorStop(0,color);g.addColorStop(1,'#080d1e');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
 const u=Math.min(w,h),x=w*(.5+.22*Math.sin(t*.25)),y=h*.32;
 const p=ctx.createRadialGradient(x,y,0,x,y,u*.96);p.addColorStop(0,a+'30');p.addColorStop(1,a+'00');ctx.fillStyle=p;ctx.fillRect(0,0,w,h);
 for(let i=0;i<68;i++){let x=w*((Math.sin(i*466.88)*.5+.5+t*.003)%1),y=h*((i*.6180339+t*.008)%1);dot(x,y,(i%3+1)*u/1270,a+'54')}
}
function paintSymbol(l,bw,bh,t){
 const col=l.layerColor,white='#f4f7ff',u=Math.min(bw,bh)/340,e=curves.out(bound(t/1.05,0,1));
 ctx.save();ctx.scale(u,u);ctx.translate(0,Math.cos(t*2)*3);
 const line=(pts,c=col,size=7)=>{ctx.lineJoin='round';stroke(pts,c,size)};
 const circ=(x,y,r,c=col,s=3,start=0,end=2*Math.PI)=>{ctx.strokeStyle=c;ctx.lineWidth=s;ctx.beginPath();ctx.arc(x,y,r,start,end);ctx.stroke()};
 const poly=(pts,c)=>{ctx.beginPath();for(let [x,y] of pts)ctx.lineTo(x,y);ctx.closePath();ctx.fillStyle=c;ctx.fill()};
 const art=l.art;
 if(art==='map'){
  const pts=outlineMN.map(([x,y])=>[(x-103.42)*8.65,(46.7-y)*12.7]);
  const z=Math.min(1.64,bw/(u*350));ctx.scale(z,z);
  poly(pts,col+'36');line(pts.slice(0,Math.max(2,Math.ceil(pts.length*e))),col,2);
  ctx.save();poly(pts,'#00000000');ctx.clip();
  for(let y=-86;y<=86;y+=8)for(let x=-180;x<=180;x+=8)dot(x,y,.88,col+'9c');
  ctx.restore();
  let x=(106.92-103.42)*8.65,y=(46.7-47.92)*12.7;dot(x,y,4,white);circ(x,y,6+12*(t%1),col,1.8);
 }else if(art==='chip'){
  for(let j=0;j<4;j++){
   ctx.rotate(Math.PI/2);
   for(let i=-2;i<=2;i++){const q=i*28,y=104+24*Math.sin(i*7+j);line([[q,71],[q,90],[q+8,y+29]],col+'98',3);dot(q+8,y+29,4+(Math.sin(t*4+j+i)+1)*1.7,col)}
  }
  box(-81,-81,162,162,27,col);box(-74,-74,148,148,22,'#121c3c');
  for(let i=0;i<6;i++){let a=t*.55+i*Math.PI/3;line([[0,0],[40*Math.cos(a),40*Math.sin(a)]],col,4);dot(40*Math.cos(a),40*Math.sin(a),9,white)}
  dot(0,0,17,col);
 }else if(art==='cart'){
  line([[-141,-99],[-104,-99],[-61,69],[100,69]],white,10);
  poly([[-93,-68],[132,-68],[102,35],[-68,35]],col+'80');
  line([[-93,-68],[132,-68],[102,35],[-68,35]],col,8);
  for(let i=0;i<4;i++)line([[-49+45*i,-50],[-42+43*i,16]],col,4);
  for(let x of [-39,73]){circ(x,109,17,white,8);dot(x+6*Math.cos(t*5),109+6*Math.sin(t*5),3,col)}
  const y=-150+52*e;line([[20,y-25],[20,y+25]],white);line([[-5,y],[45,y]],white);
 }else if(art==='book'){
  for(let a of [-1,1]){ctx.save();ctx.scale(a,1);poly([[0,-72],[65,-102],[135,-86],[135,95],[66,78],[0,105]],col+'70');line([[0,105],[66,78],[135,95],[135,-86],[65,-102],[0,-72],[0,105]],col,5);for(let j=0;j<4;j++)line([[23,-46+j*28],[23+86*e,-53+j*28]],white,4);ctx.restore()}
 }else if(art==='growth'||art==='decline'){
  const dir=art==='growth'?1:-1;
  for(let i=0;i<5;i++){let h=(110+dir*(i-2)*32)*curves.out(bound(t*.98-i*.065,0,1));box(-144+i*60,118-h,45,h,7,col+(i===4?'ff':'66'))}
  ctx.save();ctx.translate(0,-44);ctx.scale(1,dir);line([[-147,49],[-70,-9],[-20,12],[130,-94]],white,8);line([[84,-94],[130,-94],[124,-50]],white,8);ctx.restore();
 }else if(art==='planet'){
  const g=ctx.createRadialGradient(-44,-62,7,0,0,114);g.addColorStop(0,white);g.addColorStop(.4,col);g.addColorStop(1,'#131739');dot(0,0,112,g);ctx.rotate(-.35);ctx.beginPath();ctx.ellipse(0,0,162,36,0,-.6,Math.PI+.6);ctx.lineWidth=8;ctx.strokeStyle=col;ctx.stroke();dot(162*Math.cos(t),36*Math.sin(t),11,white);
 }else if(art==='building'){
  for(let j=0;j<3;j++){let x=-140+99*j,y=-[65,138,90][j];box(x,y,85,122-y,6,col+'77');for(let i=0;i<3;i++)for(let a=y+16;a<102;a+=26)box(x+13+i*22,a,13,13,2,Math.cos(t+a+i)>.28?white:col)}
 }else if(art==='play'){
  for(let i=2;i>=0;i--){ctx.save();ctx.rotate(i*(.12+.042*Math.sin(t)));box(-139,-94,278,188,23,i?col+'44':col);ctx.restore()}poly([[-27,-48],[55,0],[-27,48]],'#0b1730');
 }else if(art==='ring'){
  const v=bound(parseFloat(l.layerText.replace(',','.'))||0,0,100);
  circ(0,0,131,col+'26',26);ctx.lineCap='round';circ(0,0,131,col,26,-Math.PI/2,2*Math.PI*e*v/100-Math.PI/2);
 }else{
  const pts=Array.from({length:8},(_,i)=>[Math.cos(i*2.4+t*.28)*(72+11*i),Math.sin(i*2.4+t*.28)*(72+11*i)]);
  for(let i=0;i<8;i++){line([pts[i],[0,0],pts[(i+1)%8]],col+'9c',3);line([pts[i],pts[(i+3)%8]],col+'61',2);dot(...pts[i],9+4*Math.sin(i+t*2),white)}
  dot(0,0,29,col);circ(0,0,40+Math.sin(t*4)*5,col,3)
 }
 ctx.restore();
}
function headline(t){
 const words=t.replace(/[.!?…]+$/,'').trim().split(/\s+/);
 let s='';for(let w of words){if(s&&(s+' '+w).length>43)break;s+=(s?' ':'')+w}
 return s.slice(0,63)
}
function designScene(text,i,mode='auto'){
 const fact=measureFact(text),topic=artPick(text),s=item(text,'designed',shortTitle(text),Math.max(3.6,Math.ceil(text.length/12)));
 const [base,col,secondary]=themes[i%themes.length],d=s.duration;
 Object.assign(s,{baseBG:base,autoTitle:true,custom:true,layers:[],transition:i?['trans.iris-circle-wipe','trans.color-bands-wipe','trans.mosaic-flip','trans.zoom-through'][i%4]:'cut'});
 const add=(type,more)=>s.layers.push(createLayer(type,d,more));
 const numeric=mode==='number'||(mode==='auto'||mode==='info')&&fact;
 const title=mode==='title'||!numeric&&!topic&&mode==='auto';
 const art=numeric?(/буур|багас|унасан|доош|хямдар/i.test(text)?'decline':/өс|нэмэгд|дээш/i.test(text)?'growth':fact.endsWith('%')&&parseFloat(fact)<=100?'ring':topic||'network'):Object.hasOwn(artNames,mode)?mode:topic||'network';
 if(title){
  const short=headline(text);
  s.layers.push(fxLayer('motion.floating-dust-field',d,{color:col},{alpha:61}));
  if(short.length<=20&&aspect==='16:9'){
   s.layers.push(fxLayer('typo.kinetic-slam',d,{text:short,subtext:'',accent:col},{linked:true,ly:47,lw:90,lh:90}));
  }else add('text',{layerText:short,linked:true,ly:44,lw:79,lh:30,fontSize:103,anim:'rise'});
  add('rect',{ly:65,lw:12,lh:1,anim:'slide',layerColor:col});
 }else{
  const ring=art==='ring',value=fact||text.match(/\d+(?:[.,]\d+)?/)?.[0]||'';
  add('art',{art,layerText:value,linked:true,lw:art==='map'?84:72,lh:42,ly:34,layerColor:col,anim:'pop',curve:'ease'});
  if(numeric&&value){
   add('text',{layerText:value,linked:true,fontSize:ring?82:112,ly:ring?34:64,lw:ring?42:85,lh:14,anim:'rise',layerColor:'#f9faff',lin:.22});
   const label=text.replace(fact?/[+−-]?\d+(?:[.,]\d+)?\s*(%|хувиар|хувийн|хувь)/i:/$^/,'').trim().replace(/\s+/g,' ');
   if(label&&headline(label)!==value)add('text',{layerText:headline(label),linked:true,fontSize:48,lw:83,lh:8,ly:ring?64:10,anim:'slide',layerColor:secondary});
  }else add('text',{layerText:headline(text),linked:true,fontSize:75,lw:84,lh:17,ly:65,anim:'rise'});
 }
 return s;
}

function refreshLinked(s){
 if(s.kind!=='designed')return;
 const next=designScene(s.text,pos,s.layers.some(l=>l.type==='fx')?'title':'auto');
 for(let l of s.layers)if(l.linked){
  if(l.type==='art'){l.layerText=measureFact(s.text);continue}
  if(l.type==='fx'){l.params.text=headline(s.text);continue}
  if(l.type==='text'){let other=next.layers.find(x=>x.type==='text'&&x.ly===l.ly);l.layerText=other?.layerText||headline(s.text)}
 }
}
function directPlan(t){
 const p=planText(t),mode=$('direction').value;
 if(manual||mode==='clean')return p;
 p.rows=p.rows.map((s,i)=>{
  const fact=measureFact(s.text),topic=artPick(s.text);
  if(mode!=='auto'||fact||topic&&['cart','map','building','book'].includes(topic)||!rankParts(s.text).some(x=>x.ok))return designScene(s.text,i,mode);
  return s;
 });
 p.desc='Дотоод AI · '+p.rows.filter(s=>s.kind==='designed').length+' зураглал';
 return p;
}
function exportKyne(){
 const [w,h]=dimensions(),p=timing(),out=['canvas '+w+'x'+h+' @30 dur='+p.duration.toFixed(3)+' bg=#0F172A'];
 for(let [i,s] of scenes.entries()){
  const c=p.clips[i];if(!c)continue;
  const title=(s.title||s.text).replace(/["\\\r\n#]/g,' ').trim().slice(0,65);
  out.push('text title_'+i+' "'+title+'" x='+w/2+' y='+Math.round(h*.46)+' size='+Math.max(16,Math.floor(Math.min(h/12,w/(title.length*.66+1))))+' weight=700 fill=#FFFFFF t='+c.start.toFixed(3)+'..'+c.end.toFixed(3)+' enter=fade:0.28 exit=fade:0.16')
 }
 download(out.join('\n')+'\n','Rainy-Titles.kyne','text/plain');
}
function bindDirector(){
 $('closeOutline').onclick=()=>$('outline').close();
 $('outlineBtn').onclick=async()=>{
  let p;try{p=await aiPlan()}catch(e){return notice(e.message)}
  const box=$('storyRows');box.replaceChildren();let forms=[];
  for(let [i,s] of p.rows.entries()){
    let row=document.createElement('div'),no=document.createElement('b'),txt=document.createElement('textarea'),sel=document.createElement('select');
    no.textContent=pad(i+1);txt.value=s.text;txt.maxLength=650;txt.rows=2;
    for(let [v,t] of Object.entries({auto:'Автоматаар сонгох',title:'Хөдөлгөөнт гарчиг',number:'Тоон үзүүлэлт',...artNames}))sel.add(new Option(t,v));
    for(let r of data.catalog)sel.add(new Option('#'+r.i+' '+r.title,String(r.i)));
    sel.value=s.kind==='template'?String(s.id):measureFact(s.text)?'number':s.layers.find(l=>l.type==='art')?.art||'title';
    row.append(no,txt,sel);box.append(row);forms.push([txt,sel,s,sel.value]);
  }
  $('planSize').textContent=forms.length+' үзэгдэл · '+Math.round(p.rows.reduce((a,s)=>a+s.duration,0))+' сек орчим';
  $('applyPlan').onclick=async()=>{
    try{
     const rows=forms.map(([el,sel,s,start],i)=>{
       const text=el.value.trim(),v=sel.value;if(!text)throw Error((i+1)+'-р үзэгдэлд эх оруулна уу.');
       if(v===start&&text===s.text)return s;
       if(+v>0)return scripted(text,rankParts(text).find(h=>h.r.i===+v));
       const hit=v==='auto'?rankParts(text).find(h=>h.ok):null;
       return hit?scripted(text,hit):designScene(text,i,v);
     });
     $('prompt').value=rows.map(x=>x.text).join('\n');$('outline').close();await changeSet(rows);notice('Бэлэн боллоо · '+rows.length+' үзэгдэл');
    }catch(e){$('planSize').textContent=e.message}
  };$('outline').showModal();
 };
}
async function aiPlan(){
 const p=directPlan($('prompt').value),model=$('localAI').value;
 if(!native||manual||!model||$('direction').value!=='auto')return p;
 stop();$('generate').disabled=$('outlineBtn').disabled=true;
 const old=$('prompt').value;
 notice('Дотоод загвар найруулж байна…');
 try{
  const result=await api('storyboard',{model,lines:p.rows.map(x=>x.text)});
  p.rows=p.rows.map((s,i)=>{
   const a=result[i];if(a.art==='auto')return s;
   const choice=measureFact(s.text)?'number':a.art;
   const scene=designScene(s.text,i,choice);
   const theme=themes[['teal','violet','jade','gold'].indexOf(a.mood)]||themes[0];
   scene.baseBG=theme[0];
   for(const layer of scene.layers)if(layer.type==='art')layer.layerColor=theme[1];
   const fx={dust:'motion.floating-dust-field',rays:'light.tyndall-godrays',spark:'motion.spark-trail-comet',halo:'light.dreamy-bloom-mist'}[a.decor];
   if(fx&&!scene.layers.some(l=>l.fx===fx))scene.layers.unshift(fxLayer(fx,scene.duration,{color:theme[1]},{alpha:39}));
   return scene;
  });
  p.desc='Дотоод AI · '+model;
 }catch{p.desc='Ollama хариулаагүй тул суурилагдсан загвар ашиглав'}
 finally{$('generate').disabled=$('outlineBtn').disabled=false}
 if($('prompt').value!==old)throw Error('Эх өөрчлөгдлөө. Дахин үүсгэнэ үү.');
 return p;
}
async function checkModel(){
 if(!native)return;
 try{
  const found=await api('models');
  if(!Array.isArray(found)||!found.length)return;
  for(const model of found)$('localAI').add(new Option(model,model));
  $('localWrap').hidden=false;
 }catch{}
}
