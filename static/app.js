import {journey} from './game.js'
const $=s=>document.querySelector(s), root=$('#root'), notice=$('#notice')
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let key='',user,d,timer,url
const btn=(id,text)=>'<button id="'+id+'">'+text+'</button>'
const list=items=>'<ol>'+items.map(x=>'<li>'+x+'</li>').join('')+'</ol>'
function show(html){
 clearTimeout(timer)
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
 return path.endsWith('/movie')?res.blob():res.json()
}
window.onunhandledrejection=e=>{notice.textContent=e.reason.message}
$('#logout').onclick=()=>location.reload()
show(`<section class="hero"><small>МОНГОЛ • ЦАХИМ АНГИ</small><h1>Тоглож суръя.<br>Мэдсэнээ сориё.</h1>
<p>Багш, сурагч, эцэг эх өөрийн түлхүүрээр нэвтэрнэ.</p>
<form><input type="password" required aria-label="Түлхүүр" placeholder="Нэвтрэх түлхүүр"><button>Нэвтрэх →</button></form></section>
<section><h2>Сарын багцын санал</h2><div class="row">Сурагч 9,900₮　 ·　 Багш 29,900₮　 ·　 Сургууль 299,900₮</div></section>`)
$('form').onsubmit=e=>{e.preventDefault();key=$('input').value.trim();home()}
async function home(){
 user=await api()
 $('#logout').hidden=false
 if(user.role!=='teacher')return openLesson(user.lessons[0].id)
 show(`<section class="hero"><small>БАГШИЙН ӨРӨӨ</small><h1>Шинэ хичээл</h1>
 <p>${user.ai?'Хэлний загвар':'Эхээс үг нөхөх горим'} · ${user.voice?'Монгол дуу тохируулсан':'Дуугүй дүрслэл'}</p>
 <form><input required maxlength="70" placeholder="Хичээлийн нэр" id="title">
 <select id="mode">${user.modes.map((m,i)=>'<option value="'+i+'">'+m+'</option>').join('')}</select>
 <label>PDF • 10 МБ хүртэл, эхний 40 хуудас<input type="file" accept=".pdf"></label>
 <textarea placeholder="Эсвэл хичээлийн эхээ бичнэ үү"></textarea><button>Хичээл үүсгэх →</button></form></section>
 <h2>Миний хичээлүүд</h2>${user.lessons.map(l=>'<button data-id="'+l.id+'">'+esc(l.title)+'</button>').join('')||'Хичээл алга.'}`)
 root.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>openLesson(b.dataset.id))
 $('form').onsubmit=async e=>{
   e.preventDefault()
   const f=$('[type=file]').files[0],b=$('form button')
   b.disabled=true;b.textContent='Бэлтгэж байна…'
   try{
     await openLesson(await api('?'+new URLSearchParams({title:$('#title').value,mode:$('#mode').value}),f||$('textarea').value,f?'application/pdf':'text/plain'))
   }finally{b.disabled=false;b.textContent='Хичээл үүсгэх →'}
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
 show((teacher?btn('back','← Хичээлүүд'):'')+`<section class="hero"><small>${user.modes[d.mode]}</small><h1>${esc(d.title)}</h1>
 ${teacher?'Сурагч урихаас өмнө асуулт, хариултаа шалгаарай.':esc(d.alias)+' · '+(parent?'Эцэг эхийн тайлан':'Миний үнэлгээ')+'<p>Тоглоом '+mark('game')+'　 Шалгалт '+mark('test')+'</p>'}</section>`+
 (parent?'':`<section id="video"></section>`)+
 (teacher?`<section><details><summary>Хичээлийн агуулга, хариултын түлхүүр</summary>${list(d.cards.map(c=>[c.line,c.game[0]+' → '+c.game[1],c.test[0]+' → '+c.test[1],c.task,c.example].map(esc).join('<br>')))}</details>
 <h2>Сурагч нэмэх</h2><form><input required maxlength="25" placeholder="Сурагчийн хоч"><button>Түлхүүр үүсгэх</button></form>
 ${d.people.map(p=>`<details><summary>${esc(p.alias)} · Тоглоом ${p.marks.game??'–'}/${n} · Тест ${p.marks.test??'–'}/${n}</summary>Сурагч <code>${p.token}</code><br>Эцэг эх <code>${p.parent}</code></details>`).join('')}</section>`:
 `<section><h2>Тоглоом</h2>${review('game')||(parent?'Хүлээгдэж байна':btn('play','Аяллаа эхлэх'))}
 <h2>Шалгалт</h2>${review('test')||(parent?'Хүлээгдэж байна':btn('test','Тест эхлэх'))}
 ${parent?'<p>'+('test' in d.marks?(d.marks.test===n?'Бүх асуултад зөв хариуллаа. Сэдвийг жишээгээр тайлбарлуулж бататгаарай.':'Алдсан асуултын зөв хариуг хамтдаа уншиж, шалтгааныг тайлбарлуулаарай.'):'Шалгалтын дүн хүлээгдэж байна.')+'</p>'+btn('print','Тайлан хэвлэх'):'<h2>Дасгал ажил</h2>'+list(d.cards.map(c=>esc(c.task)+'<textarea placeholder="Ноорог • хадгалагдахгүй"></textarea><details><summary>Өөрийгөө шалгах</summary>'+esc(c.example)+'</details>'))}</section>`)+
 (parent?'':'<section><h2>Ангийн онооны самбар</h2>'+list(d.people.filter(p=>'game' in p.marks).sort((a,b)=>b.marks.game-a.marks.game).map(p=>esc(p.alias)+' · '+p.marks.game+' / '+n))+'</section>')+btn('refresh','Шинэчлэх'))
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
   if(state==='rendering'){
     target.textContent='Видео бэлтгэж байна…'
     timer=setTimeout(async()=>poll((await api('/'+id)).state),5000)
   }else if(state==='ready'){
     target.innerHTML=btn('watch','Видео үзэх')
     $('#watch').onclick=async()=>{
       const blob=await api('/'+id+'/movie')
       if(!target.isConnected)return
       url=URL.createObjectURL(blob)
       target.innerHTML='<video controls autoplay src="'+url+'"></video><a download="lesson.mp4" href="'+url+'">MP4 татах</a>'
     }
   }else target.textContent='Видео үүссэнгүй. Серверийн тохиргоог шалгана уу.'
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
