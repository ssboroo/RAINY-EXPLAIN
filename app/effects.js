// The registry is built from pinned, offline Canvas modules. No code is evaluated from project files.
const fxNames=[
 'Цохилттой гарчиг|Тодруулагч|Алтан гарчиг|Үсрэх наалт|Неон гэрэл|Сэтгүүлийн нүүр|Командын мөр|Тамганы дардас|Тоолуур|Хос хадмал|Долгионт бичвэр|Нэрийн тууз|Анхаарал татах үг|Бүжиглэх үсэг|Гар бичмэл|Чимээгүй кино|Нууц баримт',
 'Уян карт|Хайчилбар|Шилэн карт|Тайлбар заагч|Цацрах зураас|Дугуй үзүүлэлт|Гэрлэн мөр|Баганан график|Анхааруулга|Дэгдсэн тоос|Фокусын хүрээ|Тойрч зурах|Чичирхийлсэн зураас|Харандааны мөр|Сараачиж будах|Шингэн бөмбөлөг|Дүрс хувирах|Геометр дүрс|Биет угсрах',
 'Огцом эргэлт|Дундуур нэвтрэх|Гэрлээр солих|Цацрагт уусалт|Бэх тархах|Хуудас эргэх|Шоо эргэх|Мозайк эргэх|Өнгөт зурвас|Бүдгэрч гулсах|Суваг сарних|Өрц нээгдэх|Далайн давалгаа|Хальс шатах|Үгээр солих|Цаас урах|Цэгээр уусах|Пикселээр уусах|Шингэн долгион',
 'Аажим ойртох|Огцом ойртох|Холдон нээх|Хөндлөн гулсах|Хурдан эргэлт|Доргилт|Орон зайн шилжилт|Гарын камер|Хазайж ойртох|Хэмнэлээр томрох|Бичил ертөнц|Зурагт аялал',
 'Цаасны ширхэг|Давхар хэвлэл|Цэгэн хэвлэл|Хар цагаан тор|Хуучин дэлгэц|Харандааны штрих|Цэгэн зураг|Усан будаг',
 'Нарны цацраг|Тайзны гэрэл|Линзний гялбаа|Хоёр өнгийн хүрээ|Алтан гэрэл|Хөшигний сүүдэр|Жаргах нар|Кино хальс|Хуурцагны туяа|Зөөлөн манан|Цахилгаан цахих|Гэрлээр шинжих|Неон нар|Туйлын туяа|Неон хоолой'
].flatMap(x=>x.split('|'));
const groupsFX={typo:'Бичвэр',motion:'Хөдөлгөөнт дүрс',trans:'Шилжилт',cam:'Камер',tex:'Гадаргуу',light:'Гэрэлтүүлэг'};
const fxMap=new Map(Craft.map((x,i)=>[x.id,Object.assign(x,{mn:fxNames[i],group:x.id.split('.')[0]})]));
const curves={ease:rainBezier(.42,0,.58,1),out:rainBezier(.15,.72,.28,1),in:rainBezier(.64,0,.88,.4),hold:x=>x>=1?1:0};
function curved(k,u){return Object.hasOwn(curves,k)?curves[k](u):u}
const fxDefault={text:'Шинэ санаа',title:'Миний түүх',subtext:'Таны бичвэр',subtitle:'Таны бичвэр',prefix:'',keyword:'Гол санаа',chapter:'Нэгдүгээр бүлэг',tag:'Онцлох',kicker:'Танилцуулга',prompt:'> Эхлэх',note:'Бэлэн',label:'Үр дүн',suffix:'',trend:'',zh:'Монгол хэл',en:'Таны бичвэр',name:'Таны нэр',role:'Таны албан тушаал',badge:'Онцлох',act:'Эхлэл',body:'Дэлгэрэнгүй тайлбар',heading:'Гарчиг',caption:'Тайлбар',detail:'Тайлбар',values:'10,20,30',labels:'А,Б,В',words:'Нэг/Хоёр/Гурав'};
const fxLabels={
 text:'Бичвэр',subtext:'Дэд гарчиг',color:'Өнгө',accent:'Онцлох өнгө',size:'Хэмжээ',shockwave:'Долгион',prefix:'Өмнөх үг',keyword:'Гол үг',markerColor:'Тодруулагч',textColor:'Бичвэрийн өнгө',inkColor:'Бэх',skew:'Налалт',title:'Гарчиг',subtitle:'Дэд гарчиг',chapter:'Бүлэг',goldHi:'Цайвар алт',goldLo:'Бараан алт',tag:'Шошго',fillColor:'Дүүргэх өнгө',strokeOuter:'Хүрээний өнгө',badgeColor:'Шошгын өнгө',tilt:'Налалт',tubeColor:'Гэрлийн өнгө',accentColor:'Онцлох өнгө',showFrame:'Хүрээ',kicker:'Дээд мөр',prompt:'Команд',note:'Тайлбар',speed:'Хурд',panelAlpha:'Самбарын тодрол',layout:'Байрлал',angle:'Өнцөг',wear:'Элэгдэл',label:'Шошго',from:'Эхлэх тоо',to:'Эцсийн тоо',suffix:'Нэгж',trend:'Хандлага',zh:'Дээд мөр',en:'Доод мөр',goldColor:'Алтан өнгө',redColor:'Улаан өнгө',position:'Байрлал',backdropBar:'Суурь',intensity:'Эрчим',colorA:'Өнгө 1',colorB:'Өнгө 2',name:'Нэр',role:'Албан тушаал',panelColor:'Самбарын өнгө',align:'Зэрэгцүүлэлт',badge:'Шошго',burstColor:'Туяа',strokeColor:'Хүрээний өнгө',spikes:'Үзүүрийн тоо',deco:'Чимэглэл',slant:'Налалт',act:'Бүлэг',fillCard:'Суурь',flicker:'Анивчилт',paperColor:'Цаасны өнгө',body:'Тайлбар',feel:'Хөдөлгөөн',heading:'Гарчиг',caption:'Тайлбар',tapeColor:'Туузны өнгө',fps:'Кадр/сек',detail:'Тайлбар',side:'Тал',rays:'Цацраг',radius:'Радиус',target:'Хувь',secondary:'Хоёр дахь өнгө',tailLength:'Мөрийн урт',arcHeight:'Нумын өндөр',values:'Утгууд · таслалаар',labels:'Нэрс · таслалаар',count:'Тоо',seekColor:'Хайлтын өнгө',lockColor:'Фокусын өнгө',boxSize:'Хүрээний хэмжээ',lineWidth:'Зураасны өргөн',scale:'Томрол',seed:'Хувилбар',shape:'Дүрс',boilAmp:'Далайц',guideColor:'Чиглүүлэгч',shadeColor:'Сүүдэр',outlineColor:'Хүрээ',density:'Нягт',strokeW:'Зураасны өргөн',blobCount:'Бөмбөлгийн тоо',red:'Улаан',yellow:'Шар',blue:'Цэнхэр',ink:'Бэх',topColor:'Дээд тал',leftColor:'Зүүн тал',rightColor:'Баруун тал',grid:'Тор',zoom:'Томрол',hitAt:'Эхлэх агшин',startZoom:'Эхлэх томрол',amp:'Далайц',slamFrom:'Эхлэх цэг',depth:'Гүн',overscan:'Илүү хүрээ',tiltDeg:'Хазайлт',bpm:'Хэмнэл',kick:'Цохилт',bandHeight:'Зурвасын өндөр',blurPx:'Бүдгэрэл',saturation:'Ханалт',punchAt:'Цохилтын агшин',shakeAmp:'Чичиргээ',punchZoom:'Томрол',opacity:'Тодрол',vignette:'Захын сүүдэр',inkA:'Бэх 1',inkB:'Бэх 2',offset:'Зөрөө',dotColor:'Цэгийн өнгө',pitch:'Алхам',contrast:'Ялгарал',lightColor:'Гэрлийн өнгө',pixelSize:'Пикселийн хэмжээ',bias:'Шилжилт',scanAlpha:'Мөрийн тодрол',grilleAlpha:'Торны тодрол',cornerDark:'Булангийн сүүдэр',spacing:'Зай',dotCount:'Цэгийн тоо',washA:'Өнгө 1',washB:'Өнгө 2',washC:'Өнгө 3',beams:'Цацраг',dust:'Тоосонцор',coneWidth:'Туяаны өргөн',darkness:'Харанхуй',swing:'Савлалт',coreColor:'Төв өнгө',streakWidth:'Туяаны өргөн',pulse:'Лугшилт',poolColor:'Туяаны өнгө',floorColor:'Суурийн өнгө',slats:'Зурвас',shadowAlpha:'Сүүдэр',warmColor:'Дулаан өнгө',primary:'Үндсэн өнгө',grain:'Ширхэг',scratches:'Зураас',warmth:'Дулаан',showOsd:'Дэлгэцийн тэмдэг',bloomAlpha:'Гэрэлтэлт',tintColor:'Туяаны өнгө',axis:'Чиглэл',sunTop:'Нарны дээд өнгө',sunBottom:'Нарны доод өнгө',gridColor:'Торны өнгө',colorC:'Өнгө 3',altColor:'Нэмэлт өнгө',rain:'Бороо',strength:'Хүч',focusX:'Фокус X',focusY:'Фокус Y',direction:'Чиглэл',blurSamples:'Сорьц',zoomPower:'Томрол',originX:'Эхлэл X',originY:'Эхлэл Y',drops:'Дусал',curlWidth:'Нугалаа',bgColor:'Суурь',perspective:'Хэтийн төлөв',cols:'Багана',backColor:'Ар тал',color1:'Өнгө 1',color2:'Өнгө 2',color3:'Өнгө 3',maxBlur:'Бүдгэрэл',mode:'Горим',ringColor:'Цагариг',waveColor:'Долгион',foamColor:'Хөөс',burnColor:'Туяа',peakBrightness:'Гэрэл',words:'Үгс · / тэмдгээр',darkColor:'Сүүдэр',fiberColor:'Ширхэг',roughness:'Барзгар байдал',cellSize:'Нүдний хэмжээ',blockSize:'Хэмжээ',rimColor:'Хүрээ',wobble:'Хэлбэлзэл'
};
const choicesFX={square:'Дөрвөлжин',bar:'Тууз',bottom:'Доод',center:'Төв',left:'Зүүн',sparkle:'Оч',question:'Асуулт',sweat:'Дусал',bouncy:'Үсрэх',snappy:'Огцом',smooth:'Зөөлөн',right:'Баруун',star:'Од',heart:'Зүрх',arrow:'Сум',circle:'Дугуй',up:'Дээш',down:'Доош',expand:'Тэлэх','close-open':'Аниад нээх',diag:'Ташуу',radial:'Тойрог',vertical:'Босоо',horizontal:'Хөндлөн'};
function fxParams(f,src={}){
 const out={};
 for(const p of f.params){
   let x=src?.[p.key]??(p.type==='text'?(fxDefault[p.key]??''):p.default);
   if(p.type==='text')x=String(x).slice(0,175);
   if(p.type==='number')x=Number.isFinite(+x)?bound(+x,p.min??-5000,p.max??1e7):p.default;
   if(p.type==='color'&&!/^#[a-f\d]{6}$/i.test(x))x=p.default;
   if(p.type==='boolean')x=!!x;
   if(p.type==='select'&&!p.options.some(o=>(o.value??o)===x))x=p.default;
   out[p.key]=x;
 }return out;
}
function fxLayer(id,duration,pr={},extra={}){
 const f=fxMap.get(id);
 return createLayer('fx',duration,{fx:id,params:fxParams(f,pr),anim:'hold',lx:50,ly:50,lw:100,lh:100,...extra});
}
function fxForm(l){
 const el=$('fxControls');el.replaceChildren();el.hidden=l?.type!=='fx';if(el.hidden)return;
 const f=fxMap.get(l.fx),title=document.createElement('h2');title.textContent=f.mn;el.append(title);
 for(const p of f.params){
   let box=document.createElement('label'),input=document.createElement(p.type==='select'?'select':'input');
   box.textContent=fxLabels[p.key]||'Тохиргоо';input.dataset.param=p.key;
   if(p.type==='select')for(let opt of p.options){let v=opt.value??opt;input.add(new Option(choicesFX[v]||v,v))}
   else input.type=p.type==='boolean'?'checkbox':p.type;
   if(p.type==='text'){input.maxLength=175;box.className='whole'}
   if(p.type==='number'){input.min=p.min;input.max=p.max;input.step=p.step||'any'}
   if(p.type==='boolean')input.checked=l.params[p.key];else input.value=l.params[p.key];
   let changed=false;input.onfocus=()=>changed=false;
   input.oninput=()=>{if(!changed){remember();changed=true}if(p.type==='number'&&!input.value)return;
     l.params=fxParams(f,{...l.params,[p.key]:p.type==='boolean'?input.checked:input.value});l.linked=false;update()};
   input.onchange=()=>{changed=false;if(p.type==='number')input.value=l.params[p.key]};
   box.append(input);el.append(box);
 }
}
const fxBuffers=new Map();
function frameBuffer(k,w,h,reset=true){
 let c=fxBuffers.get(k);if(!c){c=document.createElement('canvas');fxBuffers.set(k,c)}
 if(c.width!==w||c.height!==h){c.width=w;c.height=h}
 if(reset)c.getContext('2d').reset();return c;
}
function fxRender(f,canvas,t,duration,params,sceneA,sceneB){
 let c=canvas.getContext('2d');c.save();
 try{f.render({ctx:c,width:canvas.width,height:canvas.height,t,duration,p:bound(t/duration,0,1),params,sceneA,sceneB,showHud:false,transparent:['motion','typo','light'].includes(f.group)})}
 finally{c.restore()}
}
function drawEffect(l,t,w,h,bw,bh){
 const f=fxMap.get(l.fx);if(!f)return;
 let scale=['tex','light','cam'].includes(f.group)?Math.min(1,1920/Math.max(w,h)):1;
 const width=Math.round(w*scale),height=Math.round(h*scale),cv=frameBuffer('layer',width,height);
 fxRender(f,cv,t,Math.max(.04,l.lout-l.lin),l.params,screenCanvas,screenCanvas);
 ctx.drawImage(cv,-bw/2,-bh/2,bw,bh);
}
let transitionMemo=null,preparingFX=false;
const transitLength=(s,c)=>Math.min(c.dur*.48,fxMap.get(s.transition)?.defaultDuration||.6,1);
async function prepareTransition(k,t,p,token){
 if(k<=0||film.solo||!scenes[k].transition?.startsWith('trans.')||t-p.clips[k].start>transitLength(scenes[k],p.clips[k]))return;
 const key=[k,aspect,...dimensions(),p.duration,p.clips[k].start].join('/');
 if(transitionMemo?.key===key&&transitionMemo.scene===scenes[k])return;
 const prev=scenes[k-1],time=p.clips[k].start-1/30;
 const a=await visual(prev);if(!a||token!==paintToken)return;
 await Promise.all([prepareVisuals(prev,time-p.clips[k-1].start),seekFilm(time),Space.prepare(prev)]);
 if(token!==paintToken)return;
 const old=clock;preparingFX=true;
 try{
  drawAt(time,p);
  const [w,h]=dimensions(),cv=frameBuffer('previous',w,h);
  cv.getContext('2d').drawImage(screenCanvas,0,0);transitionMemo={key,scene:scenes[k],cv};
 }finally{clock=old;preparingFX=false}
}
function transitionFrame(s,t,clip,w,h){
 if(preparingFX||t>=transitLength(s,clip))return;
 const prev=transitionMemo?.scene===s?transitionMemo.cv:frameBuffer('blank',w,h);
 if(prev===fxBuffers.get('blank')){let c=prev.getContext('2d');c.fillStyle='#0b1022';c.fillRect(0,0,w,h)}
 const f=fxMap.get(s.transition);if(!f)return;
 let cv=frameBuffer('fade',w,h);
 fxRender(f,cv,t,transitLength(s,clip),fxParams(f,{words:(s.title||'').split(/\s+/).slice(0,3).join('/')||'Эхлэл'}),prev,screenCanvas);
 ctx.drawImage(cv,0,0);
}
function closeFX(){$('fxPane').hidden=true;$('fxTab').setAttribute('aria-pressed',false);fxObserver?.disconnect()}
let fxObserver;
function renderGrid(){
 let list=$('fxGrid');list.replaceChildren();fxObserver?.disconnect();
 const q=$('fxFind').value.toLowerCase().trim(),g=$('fxFilter').value;
 fxObserver=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){
   let el=e.target;fxObserver.unobserve(el);paintDemo(el,fxMap.get(el.dataset.id),.44)
 }},{root:list,rootMargin:'80px'});
 for(let f of Craft){
  if(g&&g!==f.group||!(f.mn+' '+f.id+' '+groupsFX[f.group]).toLowerCase().includes(q))continue;
  const b=button('',()=>applyFX(f),'fxCard'),can=document.createElement('canvas'),lab=document.createElement('strong');
  b.dataset.effect=f.id;can.dataset.id=f.id;can.width=272;can.height=153;lab.textContent=f.mn;
  b.append(can,lab);list.append(b);fxObserver.observe(can);
  b.onpointerenter=()=>{let start=performance.now();function animate(){if(!b.isConnected||$('fxPane').hidden||!b.matches(':hover'))return;paintDemo(can,f,((performance.now()-start)/(f.group==='trans'?1350:2800))%1);requestAnimationFrame(animate)}animate()};
 }
 if(!list.children.length)list.textContent='Эффект олдсонгүй.';
}
function paintDemo(cv,f,u){
 const w=cv.width,h=cv.height,c=cv.getContext('2d');c.reset();
 function sample(key,a,b,num){
   let v=frameBuffer(key,w,h),g=v.getContext('2d'),grad=g.createLinearGradient(0,0,w,h);grad.addColorStop(0,a);grad.addColorStop(1,b);
   g.fillStyle=grad;g.fillRect(0,0,w,h);
   if(!['motion','typo'].includes(f.group)){
    g.beginPath();g.arc(.32*w,.5*h,h*.32,0,Math.PI*2);g.fillStyle='#ffffff35';g.fill();
    g.fillStyle='white';g.font='bold '+Math.round(h*.45)+'px Arial';g.fillText(num,.47*w,.67*h);
   }return v;
 }
 let x=sample('demoA','#343681','#15122c','A'),y=sample('demoB','#008789','#102845','Б');
 c.drawImage(x,0,0);
 fxRender(f,cv,u*f.defaultDuration,f.defaultDuration,fxParams(f,{text:'Санаа',name:'Нэр',title:'Миний түүх',subtext:'Тайлбар',heading:'Түүх',words:'Эх/Видео/Кадр'}),x,y);
}
function applyFX(f){
 if(busy)return;
 const s=scenes[pos];
 if(f.group==='trans'){
   if(film.solo)return notice('Шилжилтийг зохиолын үзэгдэлд хэрэглэнэ.');
   remember();s.transition=f.id;pane('scene');syncPanel();persist();const clip=timing().clips[pos];jump(clip.start+transitLength(s,clip)*.47);notice('Орох шилжилт · '+f.mn);return;
 }
 const words=(s.title||s.text||'Миний түүх').split(/\s+/).slice(0,3).join(' ').slice(0,22);
 const props={title:words,text:words,heading:words,zh:words,name:words,keyword:words};
 const l=fxLayer(f.id,film.solo?timing().duration:s.duration,props);
 insertLayer('fx',l);$('layerPane').scrollTop=0;notice('Нэмлээ · '+f.mn);
}
function bindFX(){
 $('fxFilter').add(new Option('Бүх эффект',''));
 for(let [v,t] of Object.entries(groupsFX))$('fxFilter').add(new Option(t+' · '+Craft.filter(f=>f.group===v).length,v));
 for(const f of Craft)if(f.group==='trans')$('transition').add(new Option(f.mn,f.id));
 $('fxFind').oninput=$('fxFilter').onchange=renderGrid;
 $('fxTab').onclick=()=>{
   $('storyPane').hidden=$('binPane').hidden=true;$('fxPane').hidden=false;
   for(let id of ['storyBtn','libTab','binBtn','fxTab'])$(id).setAttribute('aria-pressed',id==='fxTab');
   renderGrid()
 };
}
