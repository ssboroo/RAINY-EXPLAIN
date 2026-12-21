import {journey} from './game.js'
const $=s=>document.querySelector(s), root=$('#root'), notice=$('#notice')
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let paymentTimer
let key='',user,d,timer,url,still
const homeworkDrafts=new Map()
const btn=(id,text)=>'<button id="'+id+'">'+text+'</button>'
const list=items=>'<ol>'+items.map(x=>'<li>'+x+'</li>').join('')+'</ol>'
function show(html){
 clearTimeout(timer)
 clearTimeout(paymentTimer)
 if(still)URL.revokeObjectURL(still)
 if(url)URL.revokeObjectURL(url)
 notice.textContent=''
 root.innerHTML=html
 scrollTo(0,0)
}
async function api(path='',body,type='application/json'){
 const res=await fetch('/api'+path,{method:body===undefined?'GET':'POST',headers:{'X-Key':key,'Content-Type':type},body})
 if(!res.ok){
   const info=await res.json().catch(()=>({}))
   throw Error(typeof info.detail==='string'?info.detail:'Хүсэлт амжилтгүй боллоо.')
 }
 return /^(audio|video|image)\//.test(res.headers.get('content-type'))||path.endsWith('/subtitles')?res.blob():res.json()
}
window.onunhandledrejection=e=>{notice.textContent=e.reason.message}
$('#logout').onclick=()=>location.reload()
show(`<section class="hero welcome">
<div><small>RAINY EXPLAIN　 /　 ЦАХИМ СУРГАЛТ</small><h1>Тоглож суръя.<br><em>Мэдсэнээ сориё.</em></h1>
<p>Видео хичээлээ үзэж, тоглоомоор бататгаад ахицаа нэг дороос хянаарай.</p><div class="sky" aria-hidden="true"><i></i><b></b></div></div>
<form><h2>Нэвтрэх</h2><label>Таны хувийн түлхүүр<input type="password" required aria-label="Түлхүүр" placeholder="Түлхүүрээ оруулна уу"></label><button>Миний самбар →</button>
<p>Багш, сурагч, эцэг эх өөрийн түлхүүрээр нэвтэрнэ.</p>
<button type="button" id="signup">Багшаар бүртгүүлэх</button>
<div hidden id="signupBox"><label>Багшийн нэр<input id="alias" maxlength="25"></label>
<p>Бүртгэлийн дугаараа админд өгч эрхээ нээлгэнэ. Нууц түлхүүрээ хэнд ч бүү дамжуулаарай.</p>
<button type="button" id="request">Хүсэлт илгээх</button></div></form></section>
<div class="features"><section><small>01　 /　 БАГШ</small><h2>Хичээл бэлтгэх</h2>PDF болон бичвэрээс видео, тоглоом, шалгалт үүсгэнэ.</section>
<section><small>02　 /　 СУРАГЧ</small><h2>Дасгал хийх</h2>Хичээлээ сонгож, мэдлэгээ сорьж, багшийн зөвлөгөөг авна.</section>
<section><small>03　 /　 ЭЦЭГ ЭХ</small><h2>Ахиц харах</h2>Хүүхдийнхээ хичээл бүрийн дүн, үнэлгээг харна.</section></div>`)
$('form').onsubmit=e=>{e.preventDefault();key=$('input').value.trim();home()}
$('#signup').onclick=()=>{$('#signupBox').hidden=!$('#signupBox').hidden}
$('#request').onclick=async e=>{
 const button=e.currentTarget
 button.disabled=true
 try{
   const result=await api('/register',JSON.stringify({alias:$('#alias').value.trim()}))
   $('#signup').hidden=true
   $('#signupBox').innerHTML='<p>Бүртгэлийн дугаар <strong>'+esc(result.code)+'</strong></p><p>Нууц түлхүүрийг нэг удаа харуулна. Хуулж хадгалаарай.</p><code>'+esc(result.key)+'</code><p>Админ зөвшөөрсний дараа нэвтэрнэ. Хүсэлт 7 хоног хүчинтэй.</p>'
   $('[type=password]').value=result.key
   notice.textContent=''
 }finally{button.disabled=false}
}
async function home(){
 user=await api()
 $('#logout').hidden=false
 if(user.role!=='teacher')return user.lessons.length===1?openLesson(user.lessons[0].id):overview()
 show(`<div class="workspace"><section class="composer"><small>БАГШИЙН ӨРӨӨ</small><h1>Хичээл бүтээх</h1><button id="demo">Жишээ · Усны эргэлт</button><button id="seeds">Жишээ · Үрийн соёололт</button>
 <p>${user.ai?'Хэлний загвар':'Дотоод дасгал үүсгэгч'} · ${user.voice?'Монгол дуу тохируулсан':'Дуугүй дүрслэл'}</p>
 <form><label>Хичээлийн нэр<input required maxlength="70" placeholder="Хичээлийн нэр" id="title"></label>
 <label>Хичээлийн төрөл<select id="mode">${user.modes.map((m,i)=>'<option value="'+i+'">'+m+'</option>').join('')}</select></label>
 <label>PDF • 10 МБ хүртэл, эхний 40 хуудас • скан 12 хүртэл<input type="file" accept=".pdf"></label>
 <textarea placeholder="Эхээ бичнэ үү. Жишээ: 4+5, 7×3, 9−2 эсвэл мөр бүрд apple — алим"></textarea>${user.ai?'<label><input type="checkbox" id="topic"> Гарчгаар ноорог гаргаж хянах</label>':''}<button>Хичээл үүсгэх →</button><button id="readPDF" type="button" hidden>PDF бичвэрийг хянах</button></form></section>
 <section id="library"><small>МИНИЙ САН　 /　 ${user.lessons.length}</small><h2>Хичээлүүд</h2>
 <input type="search" id="filter" aria-label="Хичээл хайх" placeholder="Нэрээр хайх…">
 <p id="empty" ${user.lessons.length?'hidden':''}>Хичээл олдсонгүй.</p>
 ${user.lessons.map(l=>`<button data-id="${l.id}"><strong>${esc(l.title)}</strong><span>${esc(user.modes[l.mode])}</span><small>${l.state==='ready'?'Үзэх →':l.state==='failed'?'Алдаатай':'Бэлтгэж байна…'}</small></button>`).join('')}</section></div>`)
 management()
 if(user.voice)voicePanel()
 const topic=$('#topic')
 const pdf=$('[type=file]'),readPDF=$('#readPDF')
 pdf.onchange=()=>{readPDF.hidden=!pdf.files.length}
 readPDF.onclick=async()=>{
   const file=pdf.files[0],field=$('.composer textarea')
   if(!file||field.value.trim()&&!confirm('Эхийг PDF-ийн бичвэрээр солих уу?'))return
   readPDF.disabled=true
   const submit=$('form button')
   submit.disabled=true
   readPDF.textContent='Бичвэр таньж байна…'
   try{
     const result=await api('/extract',file,'application/pdf')
     if(!pdf.isConnected||file!==pdf.files[0])return
     if(!result.text.trim())throw Error('Унших бичвэр олдсонгүй.')
     field.value=result.text
     field.rows=12
     pdf.value=''
     readPDF.hidden=true
     field.focus()
     notice.textContent='Танигдсан бичвэрийг засаж шалгаад хичээлээ үүсгэнэ үү.'
   }finally{
     readPDF.disabled=false
     submit.disabled=false
     readPDF.textContent='PDF бичвэрийг хянах'
   }
 }
 $('#demo').onclick=$('#seeds').onclick=async e=>{
   const title=e.currentTarget.id==='seeds'?'Үрийн соёололт':'Усны эргэлт'
   const button=e.currentTarget
   if(($('#title').value||$('textarea').value||$('[type=file]').files.length)&&!confirm('Одоогийн нооргийг жишээгээр солих уу?'))return
   const result=await api('/draft?'+new URLSearchParams({title,mode:5}),'{}')
   if(!button.isConnected)return
   if(topic){topic.checked=false;topic.onchange()}
   $('#title').value=title
   $('#mode').value='5'
   $('[type=file]').value=''
   readPDF.hidden=true
   $('textarea').value=result.lines.join('\n')
   $('textarea').rows=8
 }
 const library=$('#library')
 $('#filter').oninput=e=>{
   const q=e.target.value.trim().toLowerCase()
   for(const b of library.querySelectorAll('[data-id]'))b.hidden=!b.textContent.toLowerCase().includes(q)
   $('#empty').hidden=!!library.querySelector('[data-id]:not([hidden])')
 }
 if(topic)topic.onchange=()=>{
   $('form button').textContent=topic.checked?'Ноорог гаргах':'Хичээл үүсгэх →'
   $('[type=file]').disabled=topic.checked
   readPDF.hidden=topic.checked||!pdf.files.length
   $('textarea').disabled=topic.checked
 }
 root.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>openLesson(b.dataset.id))
 $('form').onsubmit=async e=>{
   e.preventDefault()
   const f=$('[type=file]').files[0],b=$('form button')
   b.disabled=true;b.textContent='Бэлтгэж байна…'
   try{
     const query=new URLSearchParams({title:$('#title').value,mode:$('#mode').value})
     if(topic?.checked){
       if((f||$('textarea').value.trim())&&!confirm('Одоогийн эхийг шинэ нооргоор солих уу?'))return
       const result=await api('/draft?'+query,'{}')
       topic.checked=false
       topic.onchange()
       $('[type=file]').value=''
       readPDF.hidden=true
       $('textarea').value=result.lines.join('\n')
       $('textarea').rows=10
       $('textarea').focus()
       notice.textContent=(result.source==='library'?'Бэлтгэсэн хичээл. ':'AI ноорог. ')+(result.warning?'Давхардсан эсвэл дутуу өгүүлбэр байж болзошгүй. ':'')+'Баримт, найруулгыг засаж шалгаад хичээлээ үүсгэнэ үү.'
       b.dataset.review='true'
       return
     }
     if($('#speed')){
       query.set('speed',$('#speed').value)
       query.set('speaker',$('#speaker').value)
     }
     await openLesson(await api('?'+query,f||$('textarea').value,f?'application/pdf':'text/plain'))
   }finally{b.disabled=false;b.textContent=topic?.checked?'Ноорог гаргах':b.dataset.review?'Эхийг баталж хичээл үүсгэх':'Хичээл үүсгэх →'}
 }
}
async function openLesson(id){
 d=await api('/'+id)
 const teacher=user.role==='teacher',parent=user.role==='parent',n=d.cards.length
 const mark=k=>k in d.marks?d.marks[k]+' / '+n+' • '+Math.round(100*d.marks[k]/n)+'%':'Илгээгээгүй'
 const review=k=>!(k in d.marks)?'':list(d.cards.map(c=>{
   const [q,a,b]=c[k]
   return esc(q)+'<br>'+esc(a)+(a===b?' ✓':' → Зөв хариу <strong>'+esc(b)+'</strong>')
 }))
 show(((teacher||user.lessons.length>1)?btn('back','← Хичээлүүд'):'')+`<section class="hero"><small>${user.modes[d.mode]}</small><h1>${esc(d.title)}</h1>
 ${teacher?'Сурагч урихаас өмнө асуулт, хариултаа шалгаарай.':esc(d.alias)+' · '+(parent?'Эцэг эхийн тайлан':'Миний үнэлгээ')+'<p>Тоглоом '+mark('game')+'　 Шалгалт '+mark('test')+'</p>'}</section>`+
 (parent?'':`<section id="video"></section>`)+
 (teacher?`<section><details><summary>Хичээлийн агуулга, хариултын түлхүүр</summary>${list(d.cards.map(c=>[c.line,c.game[0]+' → '+c.game[1],c.test[0]+' → '+c.test[1],c.task,c.example].map(esc).join('<br>')))}</details>
 <h2>Сурагч нэмэх</h2><form><input required maxlength="25" placeholder="Сурагчийн хоч"><button>Түлхүүр үүсгэх</button></form>
 ${d.people.map(p=>`<details><summary>${esc(p.alias)} · Тоглоом ${p.marks.game??'–'}/${n} · Тест ${p.marks.test??'–'}/${n}</summary>Сурагч <code>${p.token}</code><br>Эцэг эх <code>${p.parent}</code></details>`).join('')}</section>`:
 `<section><h2>Тоглоом</h2>${review('game')||(parent?'Хүлээгдэж байна':btn('play','Аяллаа эхлэх'))}
 <h2>Шалгалт</h2>${review('test')||(parent?'Хүлээгдэж байна':btn('test','Тест эхлэх'))}
 ${parent?'<p>'+('test' in d.marks?(d.marks.test===n?'Бүх асуултад зөв хариуллаа. Сэдвийг жишээгээр тайлбарлуулж бататгаарай.':'Алдсан асуултын зөв хариуг хамтдаа уншиж, шалтгааныг тайлбарлуулаарай.'):'Шалгалтын дүн хүлээгдэж байна.')+'</p>'+btn('print','Тайлан хэвлэх'):'<h2>Дасгал ажил</h2>'+list(d.cards.map(c=>esc(c.task)+'<textarea maxlength="1200" placeholder="Дасгалын хариулт"></textarea><details><summary>Өөрийгөө шалгах</summary>'+esc(c.example)+'</details>'))}</section>`)+
 (parent?'':'<section><h2>Ангийн онооны самбар</h2>'+list(d.people.filter(p=>'game' in p.marks).sort((a,b)=>b.marks.game-a.marks.game).map(p=>esc(p.alias)+' · '+p.marks.game+' / '+n))+'</section>')+btn('refresh','Шинэчлэх'))
 if($('#back'))$('#back').onclick=home
 classroom(id,teacher,parent)
 $('#refresh').onclick=()=>openLesson(id)
 if(parent){$('#print').onclick=()=>print();return}
 if(teacher){
   $('#back').onclick=home
   $('form').onsubmit=async e=>{e.preventDefault();await api('/'+id+'/invite',JSON.stringify({alias:$('input').value}));await openLesson(id)}
 }else{
   if($('#play'))$('#play').onclick=play
   if($('#test'))$('#test').onclick=exam
 }
 const target=$('#video')
 async function poll(state){
   if(!target.isConnected)return
   if(state==='rendering'||state==='revoicing'){
     target.innerHTML='<strong>Видео бэлтгэж байна…</strong><progress aria-label="Видео боловсруулж байна"></progress><small>Бэлэн болмогц энд гарч ирнэ.</small>'
     timer=setTimeout(async()=>{const data=await api('/'+id);if(target.isConnected){d.studio=data.studio;d.voice_failed=data.voice_failed;d.speaker=data.speaker;d.speed=data.speed;d.cues=data.cues;d.subtitles=data.subtitles;poll(data.state)}},5000)
   }else if(state==='ready'){
     target.innerHTML=btn('watch','Видео үзэх')
     if(teacher){
       if(d.voice_failed)notice.textContent='Шинэ дуу үүссэнгүй. Өмнөх бичлэгийг хэвээр үлдээлээ.'
       target.insertAdjacentHTML('beforeend',btn('changeVoice','Видео студи'))
       $('#changeVoice').onclick=()=>voicePanel(id)
     }
     $('#watch').onclick=async()=>{
       const blob=await api('/'+id+'/movie')
       if(!target.isConnected)return
       url=URL.createObjectURL(blob)
       target.innerHTML='<video controls autoplay src="'+url+'"></video><a download="lesson.mp4" href="'+url+'">MP4 татах</a>'
       if(d.subtitles){
         target.insertAdjacentHTML('beforeend',btn('subtitles','Хадмал татах'))
         $('#subtitles').onclick=async()=>{
           const link=document.createElement('a')
           link.href=URL.createObjectURL(await api('/'+id+'/subtitles'))
           link.download='lesson.srt'
           link.click()
           setTimeout(()=>URL.revokeObjectURL(link.href),5000)
         }
       }
       interactive(target)
       chapters(target)
       if(teacher){target.insertAdjacentHTML('beforeend',btn('changeVoice','Видео студи'));$('#changeVoice').onclick=()=>voicePanel(id)}
     }
   }else{
     target.textContent='Видео үүссэнгүй. '
     if(teacher){
       target.insertAdjacentHTML('beforeend',btn('retry','Дахин боловсруулах'))
       $('#retry').onclick=async()=>{await api('/'+id+'/retry','{}');await openLesson(id)}
     }
   }
 }
 poll(d.state)
}
async function send(kind,answers){
 await api('/'+d.id+'/submit/'+kind,JSON.stringify({answers}))
 await openLesson(d.id)
}
function exam(){
 show('<section><h2>Шалгалт</h2><form>'+list(d.cards.map(({test:[q,...options]},i)=>esc(q)+options.map((v,j)=>'<label><input required type="radio" name="q'+i+'" value="'+j+'">'+esc(v)+'</label>').join('')))+'<button>Дүнгээ авах</button></form></section>')
 $('form').onsubmit=e=>{
   e.preventDefault()
   const data=new FormData(e.target)
   send('test',d.cards.map((c,i)=>c.test[1+Number(data.get('q'+i))]))
 }
}
function play(){
 const n=d.cards.length
 const game=window.__GA__=journey(d.mode,d.cards)
 game.reset(1)
 function step(){
   const {route,answers,selected}=game.state(), turn=route.length
   if(turn===n){
     show('<section><h2>Барианд хүрлээ</h2>'+btn('submit','Оноогоо бүртгэх')+'</section>')
     $('#submit').onclick=()=>send('game',answers)
     return
   }
   if(selected===null){
     show('<section class="hero"><h2>Дараагийн өртөөгөө сонго</h2><p>Бүх өртөөгөөр аялж асуултад хариулаарай.</p>'+game.legalActions().map(a=>btn(a.id,'Өртөө '+(a.i+1))).join('')+'</section>')
     for(const a of game.legalActions())$('#'+a.id).onclick=()=>{game.step(a.id);step()}
     return
   }
   show(`<section class="hero"><small>${user.modes[d.mode]}　 ${turn+1} / ${n}</small><div class="track">${d.cards.map((_,i)=>i===selected?'♞':route.includes(i)?'●':'○').join('　')}</div><progress value="${game.progress()}" max="1"></progress>
   <h2>${esc(d.cards[selected].game[0])}</h2>${game.legalActions().map(a=>btn('a'+a.id,esc(a.v))).join('')}</section>`)
   if([1,3].includes(d.mode)){
     const actions=game.legalActions()
     const form=document.createElement('form')
     form.innerHTML='<input required autocomplete="off" placeholder="Хариултаа бичнэ үү"><button>Шалгах</button>'
     $('.hero').append(form)
     form.onsubmit=e=>{
       e.preventDefault()
       const a=actions.find(x=>x.v.trim()===form.querySelector('input').value.trim())
       if(!a){notice.textContent='Сонголтоос нэгийг яг адил бичнэ үү.';return}
       game.step(a.id);step()
     }
     for(const a of actions)$('#a'+a.id).disabled=true
     return
   }
   for(const a of game.legalActions())$('#a'+a.id).onclick=()=>{game.step(a.id);step()}
 }
 step()
}

function management(){
 if(user.admin){
   root.insertAdjacentHTML('beforeend',`<section><h2>Багшийн эрх</h2>
    <input id="staffName" placeholder="Сургууль · Багшийн нэр" maxlength="25">${btn('issue','Эрх үүсгэх')}<p id="issued"></p>
    ${user.staff.map((s,i)=>'<p>'+esc(s.label)+' '+(s.pending?'<code>'+s.id.slice(0,8)+'</code> ':'')+btn('staff'+i,s.pending?'Зөвшөөрөх':s.active?'Хаах':'Нээх')+(s.pending?btn('reject'+i,'Татгалзах'):'')+'</p>').join('')}</section>
    <section><h2>Системийн хяналт</h2><p id="health" role="status">Шалгаж байна…</p>${btn('backup','Одоо нөөцлөх')}${btn('reloadStats','Шинэчлэх')}</section>`)
   const health=$('#health'),save=$('#backup')
   async function stats(){
     const s=await api('/admin/status')
     if(!health.isConnected)return
     const last=s.backup?new Date(s.backup*1000).toLocaleString('mn-MN'):'Нөөц үүсээгүй'
     health.textContent='Бэлэн '+(s.counts.ready||0)+' · Бэлтгэж байгаа '+((s.counts.rendering||0)+(s.counts.revoicing||0))+' · Алдаатай '+(s.counts.failed||0)+' · Сул зай '+(s.free/1073741824).toFixed(1)+' ГБ · '+(s.billing?'Хүлээгдэж буй нэхэмжлэх '+s.pending:'Төлбөр идэвхгүй')+' · Нөөц '+s.backups+' · '+last
     save.disabled=s.busy
   }
   $('#reloadStats').onclick=stats
   save.onclick=async()=>{
     save.disabled=true
     health.textContent='Нөөц үүсгэж, файлуудыг шалгаж байна…'
     try{await api('/admin/backup','{}')}finally{save.disabled=false;await stats()}
   }
   stats()
   user.staff.forEach((s,i)=>{
     if(s.pending)$('#reject'+i).onclick=async()=>{
       if(confirm('Хүсэлтээс татгалзах уу?')){await api('/admin/reject/'+s.id,'{}');await home()}
     }
   })
   $('#issue').onclick=async()=>{
     const token=await api('/staff',JSON.stringify({alias:$('#staffName').value.trim()}))
     await home()
     $('#issued').textContent='Нэг удаа харуулах түлхүүр • '+token
     $('#issued').scrollIntoView()
   }
   user.staff.forEach((s,i)=>$('#staff'+i).onclick=async()=>{await api('/staff/'+s.id,'{}');await home()})
 }
 if(user.billing){
   root.insertAdjacentHTML('afterbegin',`<section><h2>Багш • 29,900₮ / 30 хоног</h2>
     <span id="plan">${user.expires?'Эрх дуусах өдөр '+new Date(user.expires*1000).toLocaleDateString('mn-MN'):'Идэвхтэй эрх алга'}</span>
     ${btn('pay','QPay нэхэмжлэх авах')}<div id="invoice"></div></section>`)
   $('#pay').onclick=async e=>{
     const button=e.currentTarget,box=$('#invoice')
     button.disabled=true
     let qr
     try{qr=await api('/billing/start','{}')}catch(error){button.disabled=false;throw error}
     if(!box.isConnected)return
     box.innerHTML='<img width="240" alt="Төлбөрийн код"><p role="status">Төлбөрийг автоматаар шалгаж байна…</p>'+btn('verify','Төлбөр шалгах')
     box.querySelector('img').src='data:image/png;base64,'+qr
     const check=box.querySelector('button'),message=box.querySelector('p')
     const until=Date.now()+600000
     async function verify(){
       if(!box.isConnected||check.disabled)return
       clearTimeout(paymentTimer)
       check.disabled=true
       try{
         if(await api('/billing/check','{}')){
           if(box.isConnected)$('#plan').hidden=true
           if(box.isConnected)box.textContent='Төлбөр баталгаажлаа. Хичээл үүсгэх эрх 30 хоногоор сунгагдлаа.'
           return
         }
         message.textContent=Date.now()<until?'Төлбөр хүлээж байна…':'Автомат шалгалт дууслаа. Товч дарж дахин шалгана уу.'
       }catch(error){message.textContent=error.message}
       finally{check.disabled=false}
       if(box.isConnected&&Date.now()<until)paymentTimer=setTimeout(verify,8000)
     }
     check.onclick=verify
     paymentTimer=setTimeout(verify,5000)
   }
 }
}
function classroom(id,teacher,parent){
 const post=(action,data)=>api('/'+id+'/'+action,JSON.stringify(data))
 if(teacher){
   if(!d.people.length){
     $('section details').insertAdjacentHTML('afterend',btn('edit','Асуулт, хариулт засах'))
     $('#edit').onclick=()=>editAssessment(id,d)
   }
   const sources=user.lessons.filter(item=>item.id!==id)
   if(sources.length){
     $('form').insertAdjacentHTML('beforebegin',`<div class="roster"><label>Өмнөх ангийн сурагчдыг ижил түлхүүрээр нэмэх<select id="source">${sources.map(item=>'<option value="'+item.id+'">'+esc(item.title)+'</option>').join('')}</select></label>${btn('enroll','Ангийг холбох')}</div>`)
     $('#enroll').onclick=async()=>{
       const added=await post('enroll',{source:$('#source').value})
       await openLesson(id)
       notice.textContent=added?added+' сурагч нэмэгдлээ.':'Нэмэх шинэ сурагч алга.'
     }
   }
   const slots=root.querySelectorAll('section details')
   d.people.forEach((p,i)=>{
     const slot=slots[i+1]
     slot.insertAdjacentHTML('beforeend','<p>'+btn('rotate'+i,'Түлхүүрүүдийг солих')+'</p>')
     $('#rotate'+i).onclick=async()=>{
       if(!confirm('Энэ сурагчийн холбогдсон бүх хичээлд хуучин хоёр түлхүүр хүчингүй болно. Үргэлжлүүлэх үү?'))return
       await post('rotate',{alias:p.alias});await openLesson(id)
     }
     if(!p.work)return
     slot.insertAdjacentHTML('beforeend',list(p.work.body.map((a,j)=>esc(d.cards[j].task)+'<br>'+esc(a)))+
       '<textarea maxlength="1200" placeholder="Багшийн үнэлгээ">'+esc(p.work.feedback||'')+'</textarea>'+btn('review'+i,'Үнэлгээ хадгалах'))
     $('#review'+i).onclick=async()=>{
       await post('review',{alias:p.alias,feedback:slot.querySelector('textarea').value})
       await openLesson(id)
     }
   })
   root.insertAdjacentHTML('beforeend',btn('csv','Дүн татах')+btn('delete','Хичээл устгах'))
   $('#delete').onclick=async()=>{
     if(!confirm('Хичээл, видео, бүх дүнг бүрмөсөн устгах уу?'))return
     await post('remove',{});await home()
   }
   $('#csv').onclick=()=>{
     const rows=[['Сурагч','Тоглоом','Шалгалт','Нийт асуулт','Дасгал'],...d.people.map(p=>[p.alias,p.marks.game??'',p.marks.test??'',d.cards.length,p.work?'Илгээсэн':'Хүлээгдэж байна'])]
     const csv=rows.map(row=>row.map(x=>'"'+String(x).replace(/^(?=\s*[=+@-])/,"'").replaceAll('"','""')+'"').join(',')).join('\r\n')
     const a=document.createElement('a')
     a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv'}))
     a.download='grades.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
   }
 }else{
   const fields=[...root.querySelectorAll('textarea')]
   if(d.work){
     homeworkDrafts.delete(id)
     fields.forEach((f,i)=>{f.value=d.work.body[i];f.readOnly=true})
     root.insertAdjacentHTML('beforeend','<section><h2>Дасгалын үнэлгээ</h2>'+esc(d.work.feedback||'Багшийн үнэлгээ хүлээгдэж байна.')+(parent?list(d.work.body.map(esc)):'')+'</section>')
   }else if(!parent){
     const draft=homeworkDrafts.get(id)
     fields.forEach((field,i)=>{
       field.value=draft?.[i]??''
       field.oninput=()=>homeworkDrafts.set(id,fields.map(f=>f.value))
     })
     fields[fields.length-1].closest('section').insertAdjacentHTML('beforeend',btn('handin','Дасгалаа илгээх'))
     $('#handin').onclick=async()=>{await post('work',{answers:fields.map(f=>f.value)});await openLesson(id)}
   }
 }
}
function interactive(target){
 const video=target.querySelector('video')
 if(!d.cues?.length)return
 const panel=document.createElement('article')
 panel.hidden=true
 target.append(panel)
 const seen=new Set()
 video.ontimeupdate=()=>{
    const i=d.cues.findIndex(t=>video.currentTime>=t-.25 && video.currentTime<t+.75)
    if(i<0||seen.has(i))return
    seen.add(i)
    video.pause()
    const c=d.cards[i]
    panel.hidden=false
    panel.innerHTML='<small>БАТАТГАЛ • '+(i+1)+'</small><h2>'+esc(c.task)+'</h2><details><summary>Жишиг хариулт</summary>'+esc(c.example)+'</details>'+btn('resume','Үргэлжлүүлэх')
    $('#resume').onclick=()=>{panel.hidden=true;if(!video.ended)video.play()}
 }
}

function overview(){
 const parent=user.role==='parent'
 const all=user.lessons
 const done=all.filter(l=>'test' in l.marks)
 const pct=done.length?Math.round(100*done.reduce((sum,l)=>sum+l.marks.test,0)/done.reduce((sum,l)=>sum+l.total,0))+'%':'—'
 const grade=(l,k)=>k in l.marks?l.marks[k]+' / '+l.total:'Хүлээгдэж байна'
 show(`<section class="hero"><small>${parent?'ЭЦЭГ ЭХИЙН ТАЙЛАН':'СУРАГЧИЙН САМБАР'}</small>
 <h1>${esc(all[0].alias)}</h1><p>${all.length} хичээл　 ·　 ${done.length} шалгалт өгсөн　 ·　 Нийт гүйцэтгэл ${pct}</p></section>
 <div class="row"><h2>Бүх хичээл</h2>${btn('reload','Шинэчлэх')}${parent?btn('print','Тайлан хэвлэх'):''}</div>
 <div class="features">${all.map(l=>`<section><small>${user.modes[l.mode]}</small><h2>${esc(l.title)}</h2>
 <p>Тоглоом　${grade(l,'game')}<br>Шалгалт　${grade(l,'test')}<br>Дасгал　${l.reviewed?'Үнэлсэн':l.done?'Илгээсэн':'Хүлээгдэж байна'}</p>
 <button data-id="${l.id}">${parent?'Тайлан харах':'Хичээл нээх'} →</button></section>`).join('')}</div>`)
 $('#reload').onclick=home
 if(parent)$('#print').onclick=()=>print()
 root.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>openLesson(b.dataset.id))
}

function editAssessment(id,lesson){
 const field=(name,label,value)=>`<label>${label}<textarea name="${name}" required maxlength="1200" rows="2">${esc(value)}</textarea></label>`
 const group=(card,k,label)=>'<div class="questions"><h3>'+label+'</h3>'+card[k].map((v,j)=>
   field(k,j===0?'Асуулт':j===1?'Зөв хариулт':'Буруу хариулт '+(j-1),v)).join('')+'</div>'
 show(`<section class="hero"><small>ДААЛГАВАР ЗАСАХ</small><h1>${esc(lesson.title)}</h1>
 <p>Видео болон эх бичвэр хэвээр үлдэнэ. Эхний сурагчийг нэмсний дараа даалгавар түгжигдэнэ.</p></section>
 <form id="editor">${lesson.cards.map((c,i)=>`<section><h2>${i+1}. ${esc(c.line)}</h2>
 ${group(c,'game','Тоглоом')}${group(c,'test','Шалгалт')}
 <h3>Дасгал</h3>${field('task','Даалгавар',c.task)}${field('example','Жишиг хариулт',c.example)}</section>`).join('')}
 <div class="savebar"><p role="alert"></p><button>Өөрчлөлт хадгалах</button> <button type="button" id="cancel">Буцах</button></div></form>`)
 const form=$('#editor')
 let dirty=false
 form.oninput=()=>{dirty=true}
 $('#cancel').onclick=()=>{if(!dirty||confirm('Засвараа хадгалахгүй гарах уу?'))openLesson(id)}
 form.onsubmit=async e=>{
   e.preventDefault()
   const cards=Array.from(form.querySelectorAll('section'),section=>{
     const values=k=>Array.from(section.querySelectorAll('[name='+k+']'),f=>f.value)
     return {game:values('game'),test:values('test'),task:values('task')[0],example:values('example')[0]}
   })
   const buttons=form.querySelectorAll('button')
   buttons.forEach(b=>b.disabled=true)
   try{
     await api('/'+id+'/assessment',JSON.stringify({revision:lesson.revision,cards}))
     await openLesson(id)
     notice.textContent='Даалгаврыг хадгаллаа.'
   }catch(error){form.querySelector('[role=alert]').textContent=error.message}
   finally{buttons.forEach(b=>b.disabled=false)}
 }
}

function chapters(target){
 if(!d.cues?.length)return
 const movie=target.querySelector('video')
 const starts=[0,...d.cues.slice(0,-1)]
 const format=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')
 const bar=document.createElement('nav')
 bar.className='chapters'
 bar.setAttribute('aria-label','Видео хэсгүүд')
 starts.forEach((time,i)=>{
   const button=document.createElement('button')
   button.textContent=(i+1)+' · '+format(time)
   button.onclick=()=>{
     movie.currentTime=time
     const task=target.querySelector('article')
     if(task)task.hidden=true
     movie.play().catch(()=>{})
   }
   bar.append(button)
 })
 movie.addEventListener('timeupdate',()=>{
   const active=starts.filter(t=>t<=movie.currentTime).length-1
   Array.from(bar.children).forEach((b,i)=>b.classList.toggle('current',active===i))
 })
 target.append(bar)
}

function studioEditor(id,lesson){
 const scenes=lesson.cards.map((c,i)=>({style:'auto',speech:'',...lesson.studio?.[i]}))
 const original=JSON.stringify(scenes)
 const frame=$('#still'),style=$('#style'),speech=$('#speechText'),steps=$('#steps')
 let index=0,request=0
 function stop(){
   const audio=$('.speech audio')
   if(audio){audio.pause();audio.hidden=true}
 }
 async function draw(){
   const seq=++request
   frame.hidden=true
   $('#frameStatus').textContent='Дүрс бэлтгэж байна…'
   try{
     const blob=await api('/'+id+'/frame/'+index+'?style='+style.value)
     if(seq!==request||!frame.isConnected)return
     if(still)URL.revokeObjectURL(still)
     frame.src=still=URL.createObjectURL(blob)
     frame.hidden=false
     $('#frameStatus').textContent=''
   }catch(e){if(seq===request&&frame.isConnected)$('#frameStatus').textContent='Дүрсийг ачаалж чадсангүй.'}
 }
 function select(i){
   stop()
   index=i
   Array.from(steps.children).forEach((b,j)=>b.classList.toggle('current',i===j))
   style.value=scenes[i].style
   speech.value=scenes[i].speech
   speech.placeholder=lesson.cards[i].line
   $('#script').textContent=lesson.cards[i].line
   $('#sceneNum').textContent='ХЭСЭГ '+(i+1)+' / '+scenes.length
   draw()
 }
 lesson.cards.forEach((card,i)=>{
   const button=document.createElement('button')
   button.textContent=String(i+1).padStart(2,'0')
   button.title=card.line
   button.onclick=()=>select(i)
   steps.append(button)
 })
 style.onchange=()=>{scenes[index].style=style.value;draw()}
 speech.oninput=()=>{stop();scenes[index].speech=speech.value}
 select(0)
 return {scenes,dirty:()=>JSON.stringify(scenes)!==original,current:()=>speech.value.trim()||lesson.cards[index].line}
}

async function voicePanel(id){
 let studio
 if(id){
   show(btn('return','← Буцах')+`<div class="studioTitle"><small>ВИДЕО СТУДИ　 /　 1080p</small><h1>${esc(d.title)}</h1></div>
   <div class="studio"><section id="canvas"><div class="screen"><span id="frameStatus"></span><img hidden id="still" alt="Сонгосон хэсгийн дүрс"></div>
   <nav class="chapters" id="steps" aria-label="Засах хэсэг"></nav>
   <small id="sceneNum"></small><p id="script"></p>
   <label>Дүрслэл<select id="style"><option value="auto">Агуулгаар сонгох</option><option value="focus">Түлхүүр үг</option><option value="map">Түлхүүр үгсийн холбоо</option><option value="plant">Ургамлын өсөлт</option><option value="solar">Нарны аймаг</option><option value="cube">Эргэлдэх шоо</option></select></label>
   <label ${user.voice?'':'hidden'}>Унших бичвэр<textarea id="speechText" maxlength="240"></textarea>Хоосон үлдээвэл эхийг уншина. Хадмал өөрчлөгдөхгүй.</label></section></div>`)
   $('#return').onclick=()=>{
     if(!studio.dirty()||confirm('Өөрчлөлтийг хадгалахгүй гарах уу?'))openLesson(id)
   }
   studio=studioEditor(id,d)
 }
 const form=id?$('#canvas'):$('form')
 form.insertAdjacentHTML('afterend',`<section class="speech"><h2>Монгол дуу оруулга</h2>
 <label>Хоолой<select id="speaker"><option value="">Үндсэн хоолой</option></select></label>
 <label>Унших хурд<select id="speed">${[90,95,100,105,110].map(n=>'<option value="'+n+'" '+(n===100?'selected':'')+'>'+n+'%</option>').join('')}</select></label>
 ${btn('listen','Жишээ сонсох')}<audio controls hidden></audio><p role="status">Хоолойг шалгаж байна…</p></section>`)
 const panel=$('.speech'),select=$('#speaker'),speed=$('#speed'),audio=panel.querySelector('audio')
 const status=panel.querySelector('p'),listen=$('#listen')
 listen.disabled=true
 try{
   const result=await api('/voices')
   if(!panel.isConnected)return
   result.names.forEach((name,i)=>select.add(new Option('Хоолой '+(i+1)+' · '+name,name)))
   status.textContent=result.neural?'BoroDUB · Монгол нейрон хоолой':'Монгол нийлэг хоолой'
   if(id){
     if(!user.voice)panel.querySelectorAll('label,audio,#listen,p').forEach(el=>el.hidden=true)
     if(result.names.includes(d.speaker))select.value=d.speaker
     speed.value=String(d.speed)
     panel.insertAdjacentHTML('beforeend','<hr><p>Хэсэг бүрийн засварыг нэгтгэж шинэ видео үүсгэнэ. Сурагчдын дүн хэвээр үлдэнэ.</p>'+btn('applyVoice','Видео шинэчлэх'))
     listen.textContent='Энэ хэсгийг сонсох'
     $('#applyVoice').onclick=async e=>{
       const button=e.currentTarget
       button.disabled=true
       try{
         const query=new URLSearchParams({speaker:select.value,speed:speed.value})
         await api('/'+id+'/voice?'+query,JSON.stringify({scenes:studio.scenes}))
         if(panel.isConnected)await openLesson(id)
       }finally{button.disabled=false}
     }
   }
   select.disabled=!result.names.length
   listen.disabled=false
 }catch(error){status.textContent='Хоолойн жагсаалт ачаалагдсангүй.';return}
 speed.onchange=select.onchange=()=>{audio.pause();audio.hidden=true}
 listen.onclick=async()=>{
   const query=new URLSearchParams({speaker:select.value,speed:speed.value})
   listen.disabled=true
   listen.textContent='Дуу бэлтгэж байна…'
   audio.pause()
   audio.hidden=true
   try{
     const speech=studio?.current()||''
     const blob=await api('/preview?'+query,JSON.stringify({speech}))
     if(studio&&speech!==studio.current())return
     if(!panel.isConnected||query.get('speaker')!==select.value||query.get('speed')!==speed.value)return
     if(url)URL.revokeObjectURL(url)
     audio.src=url=URL.createObjectURL(blob)
     audio.hidden=false
     await audio.play().catch(()=>{})
   }catch(error){status.textContent='Жишээ дуу үүссэнгүй. Хоолойн тохиргоогоо шалгана уу.'}
   finally{listen.disabled=false;listen.textContent=id?'Энэ хэсгийг сонсох':'Жишээ сонсох'}
 }
}
