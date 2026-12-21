import {journey} from './game.js'
import {activity,routeMap,pairs} from './activities.js'

const titles=['Тооны арлууд','Үсгийн эвлүүлэг','Цаг хугацааны аялал','Үгийн хос','Сорилын цаг','Туршилтын өрөө']
const $=s=>document.querySelector(s)
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let audio,muted=false
function chime(finish=false){
 if(muted||!window.AudioContext)return
 try{
   audio??=new AudioContext()
   if(audio.state==='suspended')audio.resume().catch(()=>{})
   const notes=finish?[392,494,587,784]:[440,554]
   notes.forEach((freq,i)=>{
     const osc=audio.createOscillator(),gain=audio.createGain(),t=audio.currentTime+i*.09
     osc.frequency.value=freq
     gain.gain.setValueAtTime(.0001,t)
     gain.gain.exponentialRampToValueAtTime(.055,t+.012)
     gain.gain.exponentialRampToValueAtTime(.0001,t+.22)
     osc.connect(gain).connect(audio.destination)
     osc.start(t);osc.stop(t+.23)
   })
 }catch{muted=true}
}
export function award(points,n){
 if(!n||points===undefined)return ''
 const stars=points===n?3:points/n>=.65?2:points>0?1:0
 return '<span class="medal">'+('★'.repeat(stars)+'☆'.repeat(3-stars))+' · '+['Давтан дасгал','Судлаач','Манлайлагч','Мастер'][stars]+' · '+points*10+' оноо</span>'
}
function board(el,race,n){
 el.innerHTML=race.ranking.length?'<ol>'+race.ranking.map(p=>'<li>'+escape(p.alias)+' · '+p.points+' / '+n+' зөв · '+p.count+' хариулсан</li>').join('')+'</ol>':'Одоогоор хариулт ирээгүй байна.'
}

export function mountGames({lesson,teacher,api,show,back,send,offline=false}){
 const id=lesson.id,mode=lesson.mode,n=lesson.cards.length
 const path='/'+id
 const cards=lesson.cards.map(c=>{
   if(teacher){
     const options=c.game.slice(1)
     for(let i=options.length-1;i>0;i--){
       const j=Math.floor(Math.random()*(i+1))
       ;[options[i],options[j]]=[options[j],options[i]]
     }
     return {game:[c.game[0],...options]}
   }
   return {game:c.practice||c.game}
 })
 const post=(action,body)=>api(path+'/'+action,JSON.stringify(body))
 const played=!teacher&&'game' in lesson.marks
 const section=document.createElement('section')
 section.className='race-panel'
 section.innerHTML=`<small>АНГИЙН УРАЛДААН</small><h2>${titles[mode]}</h2>
 <p>Уралдааны дүн хичээлийн үнэлгээнд нөлөөлөхгүй. Тэнцвэл олон асуултад хариулсан, дараа нь түрүүлж дууссан сурагч тэргүүлнэ.</p>
 ${teacher?'<button id="simulate">Багшийн туршилт</button><select aria-label="Уралдааны хугацаа" id="duration"><option value="60">1 минут</option><option value="120" selected>2 минут</option><option value="300">5 минут</option></select>':''}
 <button id="raceAction" disabled>Шалгаж байна…</button><p class="raceTime"></p><div class="standings"></div>`
 $('#video').insertAdjacentElement('afterend',section)
 if(teacher)$('#simulate').onclick=()=>run('practice')
 else if(played){
   const extra=document.createElement('div')
   extra.innerHTML=(offline?'':award(lesson.marks.game,n))+'<button id="again">'+(offline?'Тоглох':'Давтаж тоглох')+'</button> <button id="puzzle">Зураг эвлүүлэх</button> <button id="memory">Ижил зураг олох</button>'
   section.before(extra)
   $('#again').onclick=()=>run('practice')
   $('#puzzle').onclick=()=>puzzle(0)
   $('#memory').onclick=()=>memory(0)
 }else{
   if(lesson.checkpoint?.length)$('#play').textContent='Үргэлжлүүлэх · '+lesson.checkpoint.length+'/'+n
   $('#play').onclick=()=>run('solo')
 }
 const action=$('#raceAction'),clock=section.querySelector('.raceTime')
 let busy=false
 async function refresh(){
   if(!section.isConnected)return
   try{
     const race=await api(path+'/race')
     if(!section.isConnected||busy)return
     const live=race?.remaining>0
     clock.textContent=live?'Үлдсэн хугацаа · '+Math.ceil(race.remaining)+' с':race?'Уралдаан дууслаа.':'Багш уралдаан эхлүүлэхэд энд харагдана.'
     if(race)board(section.querySelector('.standings'),race,n)
     action.disabled=!teacher&&(!live||race.moves.length>=n)
     action.textContent=teacher?(live?'Уралдаан зогсоох':'Уралдаан эхлүүлэх'):live?(race.moves.length>=n?'Барианд орлоо':'Уралдах'):'Уралдаан хүлээж байна'
     action.onclick=async()=>{
       if(!teacher)return run('race',race)
       busy=true
       action.disabled=true
       try{
         await post(live?'race/'+race.id+'/close':'race',live?{}:{seconds:Number($('#duration').value)})
       }finally{busy=false;refresh()}
     }
   }catch(e){if(section.isConnected)clock.textContent=e.message}
   finally{
     clearTimeout(section.poll)
     if(section.isConnected)section.poll=setTimeout(refresh,3500)
   }
 }
 if(offline){
   section.remove()
   return
 }
 refresh()

 function run(kind,race){
   const game=journey(mode,cards)
   game.reset(1)
   const resume=kind==='solo'?[...(lesson.checkpoint||[])]:[...(race?.moves||[])]
   if(![2,3].includes(mode))resume.sort((a,b)=>a.idx-b.idx)
   function commit(i,value){
     if(game.state().selected===null)game.step('map'+i)
     const choice=game.legalActions().find(a=>a.v===value)
     if(!choice||game.state().selected!==i||!game.step(choice.id))throw Error('Хариулт зөрсөн тул хичээлээ дахин нээнэ үү.')
   }
   for(const m of resume)commit(m.idx,m.answer)
   const end=performance.now()+(race?.remaining||0)*1000
   function step(){
     const {route,selected,remaining,answers}=game.state(),turn=route.length
     const label=kind==='race'?'УРАЛДААН':kind==='practice'?'ДАВТЛАГА':'ОНООТОЙ АЯЛАЛ'
     show(`<section class="arena mode${mode}"><div class="bar"><button id="leave">← Хичээл</button><small>${label}</small><button id="sound">${muted?'Дуу нээх':'Дуу хаах'}</button></div>
       <h1>${titles[mode]}</h1><p>${escape(lesson.title)}</p>
       <div class="bar"><strong>Шат ${Math.min(turn+1,n)} / ${n}</strong><span id="countdown"></span><span>${turn} дууссан</span></div>
       <progress max="${n}" value="${turn}"></progress><div id="challenge"></div><div id="liveRanks"></div></section>`)
     const el=$('#challenge'),arena=$('.arena'),rank=$('#liveRanks'),counter=$('#countdown')
     let locked=false
     $('#leave').onclick=()=>back()
     $('#sound').onclick=e=>{muted=!muted;e.target.textContent=muted?'Дуу нээх':'Дуу хаах';if(!muted)chime()}
     if(race){
       const tick=()=>{
         if(!arena.isConnected)return
         const left=Math.max(0,Math.ceil((end-performance.now())/1000))
         counter.textContent=left+' с'
         if(!left){el.textContent='Хугацаа дууслаа.';locked=true;return}
         setTimeout(tick,450)
       }
       tick()
       const poll=async()=>{
         if(!arena.isConnected)return
         try{
           const latest=await api(path+'/race')
           if(!arena.isConnected)return
           if(latest?.id!==race.id||!latest?.remaining){
             locked=true
             el.textContent='Уралдаан өндөрлөлөө. Хичээл рүү буцаж дүнгээ хараарай.'
             if(latest?.id===race.id)board(rank,latest,n)
             return
           }
           board(rank,latest,n)
         }catch{rank.textContent='Дүнг шинэчилж байна…'}
         setTimeout(poll,2500)
       }
       poll()
     }
     if(turn===n){
       chime(true)
       el.innerHTML='<h2>Барианд хүрлээ</h2>'
       if(kind==='solo'){
         el.insertAdjacentHTML('beforeend','<p>Нэг удаа үнэлнэ. Бүртгэсний дараа зөв хариултаа харна.</p><button id="submit">Оноогоо бүртгэх</button>')
         $('#submit').onclick=async e=>{
           const b=e.currentTarget
           b.disabled=true
           try{await send('game',answers)}finally{b.disabled=false}
         }
       }else if(kind==='practice'){
         const correct=lesson.cards.map(c=>teacher?c.game[1]:c.game[2])
         const score=answers.filter((v,i)=>v===correct[i]).length
         el.insertAdjacentHTML('beforeend',award(score,n)+'<ol>'+answers.map((v,i)=>'<li>'+escape(cards[i].game[0])+' · '+escape(v)+(v===correct[i]?' ✓':' → '+escape(correct[i]))+'</li>').join('')+'</ol><button id="repeat">Дахин тоглох</button>')
         $('#repeat').onclick=()=>run('practice')
       }else el.insertAdjacentHTML('beforeend','<p>Хариулт бүртгэгдлээ. Ангийн дүн автоматаар шинэчлэгдэнэ.</p>')
       return
     }
     async function pick(i,choice){
       if(locked||!arena.isConnected)return
       const value=cards[i].game[Number(choice)+1]
       if(value===undefined)return
       locked=true
       arena.classList.add('saving')
       $('#leave').disabled=true
       chime()
       try{
         const body={round_id:race?.id||'solo',idx:i,answer:value}
         await Promise.all([kind==='practice'?Promise.resolve():post('move',body),new Promise(r=>setTimeout(r,220))])
         if(!arena.isConnected)return
         commit(i,value)
         step()
       }catch(e){
         locked=false
         arena.classList.remove('saving')
         if(arena.isConnected){$('#leave').disabled=false;$('#notice').textContent=e.message}
       }
     }
     if(mode===3)return pairs(el,cards,remaining,pick)
     if(selected===null)return routeMap(el,cards,route,i=>{game.step('map'+i);chime();step()})
     el.innerHTML='<h2>'+escape(cards[selected].game[0])+'</h2><div class="task"></div>'
     activity(el.querySelector('.task'),mode,game.legalActions(),v=>pick(selected,v),lesson.title)
   }
   step()
 }

 async function memory(index){
   show(`<section class="arena"><button id="leave">← Хичээл</button><h1>Ижил зураг олох</h1>
   <p>Хоёр картыг эргүүлж ижил хэсгүүдийг хослуулаарай.</p>
   <div class="memory"></div><p role="status">Зураг бэлтгэж байна…</p><button id="next" hidden>Дараагийн багц</button></section>`)
   $('#leave').onclick=()=>back()
   const grid=$('.memory'),status=$('.arena [role=status]')
   const size=Math.min(6,n)
   const imgs=[]
   for(let i=0;i<size;i++){
     if(!grid.isConnected)return
     const blob=await api(path+'/puzzle/'+((i+index)%n))
     const source=await createImageBitmap(blob)
     const card=document.createElement('canvas')
     card.width=480;card.height=270
     card.getContext('2d').drawImage(source,0,0,480,270)
     source.close()
     imgs.push(card)
   }
   const order=Array.from({length:size*2},(_,i)=>i%size)
   for(let i=order.length-1;i>0;i--){
     const j=Math.floor(Math.random()*(i+1))
     ;[order[i],order[j]]=[order[j],order[i]]
   }
   let prev=null,count=0,moves=0,waiting=false
   const update=()=>{status.textContent='Хос '+count+' / '+size+' · Оролдлого '+moves}
   update()
   order.forEach((v,i)=>{
     const b=document.createElement('button')
     const canvas=document.createElement('canvas')
     canvas.width=480;canvas.height=270
     canvas.getContext('2d').drawImage(imgs[v],0,0)
     function flip(open){
       if(open)b.replaceChildren(canvas)
       else b.textContent=String(i+1).padStart(2,'0')
       b.setAttribute('aria-label',open?'Хичээлийн зураг '+((v+index)%n+1):'Карт '+(i+1))
       b.classList.toggle('turned',open)
     }
     flip(false)
     b.onclick=()=>{
       if(waiting||prev?.i===i)return
       flip(true)
       if(!prev){prev={i,b,flip};return}
       moves++
       if(order[prev.i]===v){
         count++
         b.disabled=prev.b.disabled=true
         prev=null
         chime(count===size)
         if(count===size){
           const next=$('#next')
           next.hidden=false
           next.textContent=n>size?'Дараагийн багц':'Дахин тоглох'
           next.onclick=()=>memory((index+size)%n)
         }
       }else{
         waiting=true
         setTimeout(()=>{prev.flip(false);flip(false);prev=null;waiting=false},1050)
       }
       update()
     }
     grid.append(b)
   })
 }

 async function puzzle(index){
   show(`<section class="arena"><button id="leave">← Хичээл</button><h1>Зураг эвлүүлэх</h1>
    <p>Хоёр хэсэг дээр дарахад байр нь солигдоно. Хэсэг ${index+1} / ${n}</p>
    <div class="mosaic"></div><p role="status">Зураг бэлтгэж байна…</p>
    <button id="next" hidden>Дараагийн зураг</button></section>`)
   $('#leave').onclick=()=>back()
   const grid=$('.mosaic'),status=$('.arena [role=status]')
   const blob=await api(path+'/puzzle/'+index)
   const image=await createImageBitmap(blob)
   if(!grid.isConnected){image.close();return}
   const order=[0,1,2,3,4,5,6,7,8]
   for(let i=8;i>0;i--){
     const j=Math.floor(Math.random()*i)
     ;[order[i],order[j]]=[order[j],order[i]]
   }
   let selected=null,moves=0
   const pieces=order.map((_,i)=>{
     const b=document.createElement('button')
     b.setAttribute('aria-label','Байр '+(i+1))
     const canvas=document.createElement('canvas')
     canvas.width=320;canvas.height=180
     b.append(canvas);grid.append(b)
     b.onclick=()=>{
       if(selected===null){selected=i;b.classList.add('aim');return}
       if(i!==selected){[order[i],order[selected]]=[order[selected],order[i]];moves++;chime()}
       selected=null
       draw()
     }
     return b
   })
   function draw(){
     let count=0
     pieces.forEach((b,i)=>{
       b.classList.remove('aim')
       const a=order[i]
       b.firstChild.getContext('2d').drawImage(image,(a%3)*320,Math.floor(a/3)*180,320,180,0,0,320,180)
       count+=Number(a===i)
     })
     status.textContent='Зөв байрлал '+count+' / 9 · Нүүдэл '+moves
     if(count===9){
       pieces.forEach(b=>b.disabled=true)
       image.close();chime(true)
       status.textContent='Эвлүүллээ! Нүүдэл '+moves
       $('#next').hidden=false
       $('#next').onclick=()=>puzzle((index+1)%n)
     }
   }
   draw()
 }
}
