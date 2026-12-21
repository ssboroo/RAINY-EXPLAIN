// UI mechanics consume shuffled options only. They never grade the official attempt.
const esc=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const landscape=`<path fill="#35627c" d="M0 185L170 62 300 166 470 35 660 170 780 76 960 193V290H0Z"/>
 <path fill="#eefbff" d="M386 100L470 35 559 97 502 76 481 94 463 70 434 93 419 80Z"/>
 <path fill="#207378" d="M0 161Q210 75 445 192T960 134V300H0Z"/>
 <path fill="#104955" d="M0 208Q170 128 460 209T960 170V300H0Z"/>`
const player=`<g class="traveller"><ellipse cy="7" rx="35" ry="8" fill="#142639"/>
 <path d="M-17 -42L-31 1H31L16 -42Z" fill="#f09458"/>
 <path d="M-24 -17H23" stroke="#ffda79" stroke-width="8"/>
 <circle cy="-52" r="23" fill="#ffdeb7"/>
 <path d="M-27 -55Q0 -106 27 -55Z" fill="#e45448"/><circle cy="-79" r="6" fill="#ffda79"/>
 <circle cx="-9" cy="-50" r="3" fill="#183348"/><circle cx="9" cy="-50" r="3" fill="#183348"/></g>`
const choiceButtons=actions=>actions.map(a=>`<button class="option" data-answer="${a.id}">${esc(a.v)}</button>`).join('')
function choices(el,actions,pick){
 el.innerHTML=choiceButtons(actions)
 el.querySelectorAll('button').forEach(b=>b.onclick=()=>pick(b.dataset.answer))
}
function bridge(el,actions,pick){
 el.innerHTML=`<p>Зөв хариутай арал руу үсэр. Сумтай товчоор чиглүүлээд Enter дарж болно.</p>
 <svg class="land" viewBox="0 0 960 300" aria-hidden="true"><circle cx="799" cy="64" r="38" fill="#ffda89"/>${landscape}
 <path d="M0 237 Q170 211 415 240 T960 227V300H0Z" fill="#1991a8"/>
 ${actions.map((a,i)=>`<ellipse cx="${960*(i+.5)/actions.length}" cy="240" rx="${Math.min(93,350/actions.length)}" ry="17" fill="#abdfac"/>`).join('')}
 <g id="rider">${player}</g></svg><div class="lanes"></div>`
 const lanes=el.querySelector('.lanes')
 lanes.classList.add('n'+actions.length)
 lanes.innerHTML=choiceButtons(actions)
 const buttons=[...lanes.children]
 let lane=0
 function move(i){
   lane=(i+buttons.length)%buttons.length
   el.querySelector('#rider').setAttribute('transform','translate('+960*(lane+.5)/buttons.length+' 229)')
   buttons.forEach((b,j)=>b.classList.toggle('aim',j===lane))
 }
 buttons.forEach((b,i)=>{
   b.onfocus=()=>move(i)
   b.onclick=()=>{move(i);pick(b.dataset.answer)}
 })
 el.onkeydown=e=>{
   if(['ArrowLeft','ArrowRight'].includes(e.key)){
     e.preventDefault()
     move(lane+(e.key==='ArrowLeft'?-1:1))
     buttons[lane].focus()
   }
 }
 move(0)
 buttons[0].focus({preventScroll:true})
}

export function letters(options){
 const pool=new Map()
 for(const value of options){
   const counts=new Map()
   for(const c of value)counts.set(c,(counts.get(c)||0)+1)
   for(const [c,n] of counts)pool.set(c,Math.max(n,pool.get(c)||0))
 }
 return Array.from(pool).sort(([a],[b])=>a.localeCompare(b,'mn')).flatMap(([c,n])=>Array(n).fill(c))
}

function spelling(el,actions,pick){
 const bank=letters(actions.map(a=>a.v))
 el.innerHTML=`<p>Орхисон үгийг үсгээр эвлүүлж эсвэл гараас бичээрэй.</p>
 <form><input id="word" autocomplete="off" spellcheck="false" required maxlength="1200" aria-label="Үг">
 <div class="tiles"></div><button type="button" id="erase">Буцаах</button><button>Хариулах</button></form>
 <p role="status"></p><details><summary>Сонголтуудыг харах</summary><div class="choices"></div></details>`
 const input=el.querySelector('input'),tiles=el.querySelector('.tiles')
 if(bank.length<=48){
   for(const c of bank){
     const b=document.createElement('button')
     b.type='button'
     b.textContent=c===' '?'␣':c
     b.onclick=()=>{input.value+=c;update()}
     tiles.append(b)
   }
 }
 function update(){
   const used=Array.from(input.value)
   Array.from(tiles.children).forEach((b,i)=>{
     const k=used.indexOf(bank[i])
     b.disabled=k>=0
     if(k>=0)used.splice(k,1)
   })
 }
 input.oninput=update
 el.querySelector('#erase').onclick=()=>{input.value=Array.from(input.value).slice(0,-1).join('');update()}
 el.querySelector('form').onsubmit=e=>{
   e.preventDefault()
   const option=actions.find(a=>a.v===input.value.trim())
   if(option)pick(option.id)
   else el.querySelector('[role=status]').textContent='Сонголттой таарахгүй байна. Том, жижиг үсгээ шалгаарай.'
 }
 choices(el.querySelector('.choices'),actions,pick)
}

export function routeMap(el,cards,route,choose){
 const coords=cards.map((_,i)=>i<5?[92+i*193,156]:[864-(i-5)*193,332])
 const last=coords[route.length?route[route.length-1]:0]
 el.innerHTML=`<p>Аялагчаа дараагийн өртөө рүү чиглүүл. Бүх өртөөгөөр нэг удаа аялна.</p>
 <svg viewBox="0 0 960 415" class="land" aria-label="Аяллын зам"><g transform="scale(1 1.4)">${landscape}</g>
 <polyline points="${coords.join(' ')}" fill="none" stroke="#ffe193" stroke-dasharray="11 10" stroke-width="8"/>
 ${coords.map(([x,y],i)=>`<g transform="translate(${x} ${y})" data-stop="${i}"><circle r="50" fill="${route.includes(i)?'#70dcb9':'#fef1c1'}"/>
 <text y="16" text-anchor="middle" font-size="47" fill="#0c3548">${route.includes(i)?'✓':i+1}</text></g>`).join('')}
 <g transform="translate(${last[0]} ${last[1]-53})">${player}</g></svg>
 <div class="choices">${cards.map((c,i)=>route.includes(i)?'':`<button data-stop="${i}">Өртөө ${i+1}</button>`).join('')}</div>`
 el.querySelectorAll('[data-stop]').forEach(b=>{
   const i=Number(b.dataset.stop)
   if(!route.includes(i))b.onclick=()=>choose(i)
 })
}

export function pairs(el,cards,remaining,choose){
 const words=[...new Set(remaining.flatMap(i=>cards[i].game.slice(1)))].sort((a,b)=>a.localeCompare(b))
 el.innerHTML=`<p>Зүүн талаас утгыг сонгоод баруун талын тохирох үгтэй холбоорой.</p>
 <div class="pairs"><div>${remaining.map(i=>`<button data-clue="${i}">${esc(cards[i].game[0])}</button>`).join('')}</div>
 <div>${words.map((w,i)=>`<button data-word="${i}">${esc(w)}</button>`).join('')}</div></div>`
 const left=[...el.querySelectorAll('[data-clue]')]
 left.forEach(b=>b.onclick=()=>{
   const index=Number(b.dataset.clue)
   left.forEach(l=>l.classList.toggle('aim',l===b))
   el.querySelectorAll('[data-word]').forEach(w=>{
     const slot=cards[index].game.slice(1).indexOf(words[w.dataset.word])
     w.disabled=slot<0
     w.onclick=()=>choose(index,String(slot))
   })
 })
 left[0].click()
}

function sprint(el,actions,pick){
 el.innerHTML=`<p>Эргэлзээтэй хариултаа хасаж, үлдсэнээс сонго. Зорилтот хугацаа 30 секунд.</p>
 <progress max="30" value="30"></progress><output>30 с</output><div class="eliminate"></div>`
 const start=performance.now()
 const tick=()=>{
   if(!el.isConnected)return
   const left=Math.max(0,30-Math.floor((performance.now()-start)/1000))
   el.querySelector('progress').value=left
   el.querySelector('output').textContent=left?left+' с':'Хугацаа өнгөрлөө. Бодож дуусаад хариулаарай.'
   if(left)setTimeout(tick,500)
 }
 tick()
 for(const a of actions){
   const row=document.createElement('div')
   row.innerHTML=choiceButtons([a])+'<button class="cut">Хасах</button>'
   const opt=row.firstChild,cut=row.lastChild
   cut.onclick=()=>{opt.disabled=!opt.disabled;cut.textContent=opt.disabled?'Сэргээх':'Хасах'}
   opt.onclick=()=>pick(a.id)
   el.querySelector('.eliminate').append(row)
 }
}

export function phase(temp){
 return temp<0?'Мөс':temp===0?'Хайлах цэг':temp<100?'Шингэн ус':temp===100?'Буцлах цэг':'Усны уур'
}
function lab(el,actions,pick,title){
 const water=/усны эргэлт|усны төлөв|ууршилт/.test(title.toLowerCase())
 el.innerHTML=`<p>${water?'Ердийн атмосферийн даралттай үед усны температурыг өөрчилж, төлөвийг ажигла.':'20 сорьцоос хэд нь амжилттай болсныг тохируулж, эзлэх хувийг ажигла.'}</p>
 <div class="bench"><svg viewBox="0 0 300 155" aria-hidden="true"><rect x="5" y="5" width="290" height="145" rx="18" fill="#0a243b"/>
 ${Array.from({length:20},()=>'<circle r="10"/>').join('')}</svg>
 <label>${water?'Температур':'Амжилттай сорьц'}<input type="range" min="${water?-20:0}" max="${water?120:20}" value="${water?20:8}"><output></output></label></div>
 <button id="observe">Ажиглалтаа тэмдэглэх</button><p role="status"></p><div class="choices"></div>`
 const slider=el.querySelector('input'),out=el.querySelector('output')
 const notes=[]
 slider.oninput=()=>{
   const n=Number(slider.value)
   out.textContent=water?n+' °C · '+phase(n):n+' / 20 = '+(5*n)+'%'
   el.querySelectorAll('circle').forEach((dot,i)=>{
     const gas=water&&n>=100,liquid=water&&n>0&&n<100
     const x=gas?20+(i*107)%260:46+i%5*52+(liquid?Math.sin(i+n/20)*8:0)
     const y=gas?19+(i*51)%120:(liquid?58:28)+Math.floor(i/5)*(liquid?25:33)
     dot.setAttribute('cx',x)
     dot.setAttribute('cy',y)
     dot.setAttribute('fill',water?(gas?'#ffcf84':liquid?'#54cadb':'#dbf4ff'):i<n?'#77edbf':'#365468')
   })
 }
 slider.oninput()
 el.querySelector('#observe').onclick=()=>{
   if(!notes.includes(out.textContent))notes.push(out.textContent)
   el.querySelector('[role=status]').textContent=notes.slice(-3).join('  /  ')
   choices(el.querySelector('.choices'),actions,pick)
 }
}

export function activity(el,mode,actions,pick,title){
 if(mode===0&&actions.length<=5)bridge(el,actions,pick)
 else if(mode===1)spelling(el,actions,pick)
 else if(mode===4)sprint(el,actions,pick)
 else if(mode===5)lab(el,actions,pick,title)
 else choices(el,actions,pick)
}
