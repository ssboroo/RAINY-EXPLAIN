import {play} from './native.js'

export async function creativePanel(root,id,teacher,api){
 const path='/'+id+'/creative'
 const panel=document.createElement('section')
 panel.hidden=true
 root.append(panel)
 let prompt=''
 async function refresh(){
  if(!panel.isConnected)return
  const result=await api(path)
  if(!panel.isConnected)return
  if(!teacher&&!result.game)return
  panel.hidden=false
  panel.innerHTML='<small>GAME-ANYTHING</small><h2>Хичээлийн тусгай тоглоом</h2>'
  function line(text){
   const p=document.createElement('p')
   p.textContent=text;panel.append(p)
  }
  function button(label,action){
   const b=document.createElement('button')
   b.textContent=label;panel.append(b)
   b.onclick=async()=>{b.disabled=true;try{await action()}finally{b.disabled=false}}
  }
  const {status,draft,published,enabled}=result
  if(teacher){
   line('Хичээлийн агуулгаар нөөц хувиргах тоглоом зохионо. Эхлээд өөрөө тоглож, дүрэм болон тайлбарыг шалгаарай.')
   if(status==='building'){
    line('Дүрэм зохиож, хожих зам болон дахин эхлүүлэх үйлдлийг шалгаж байна…')
    setTimeout(refresh,3500)
   }else if(enabled){
    const field=document.createElement('input')
    field.maxLength=400;field.value=prompt
    field.placeholder='Нэмэлт санаа, жишээ нь үүлнээс бороо оруулах'
    field.setAttribute('aria-label','Тоглоомын санаа')
    field.oninput=()=>{prompt=field.value}
    panel.append(field)
    button(draft?'Шинээр зохиох':'Тоглоом зохиох',async()=>{
     await api(path,JSON.stringify({prompt}));await refresh()
    })
   }else line('Шинэ тоглоом үүсгэхийн тулд AI горимоор асаана уу.')
   if(status==='failed')line('Тоглоомын шалгалт амжилтгүй боллоо. Өмнөх хувилбар хэвээр үлдлээ.')
   if(status==='model_error')line('Загвар тоглох боломжтой дүрэм гаргаж чадсангүй. Санаагаа өөрчилж дахин оролдоно уу.')
   if(published)line(published===draft?.revision?'Сурагчдад нээлттэй.':'Сурагчид өмнөх хувилбараар тоглож байна.')
   if(draft){
    line('Хожиж, дахин эхлүүлэх шалгалт давсан. Дасгалын оноо дүнд нөлөөлөхгүй.')
    const publish=async(visible,revision)=>{await api(path+'/publish',JSON.stringify({visible,revision}));await refresh()}
    if(published!==draft.revision)button('Сурагчдад нээх',()=>publish(true,draft.revision))
    if(published)button('Сурагчдаас нуух',()=>publish(false,published))
    button('HTML татах',async()=>{
     const html=await api(path+'/html?revision='+draft.revision)
     const a=document.createElement('a')
     a.href=URL.createObjectURL(new Blob([html],{type:'text/html;charset=utf-8'}))
     a.download='Rainy-'+id+'.html';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
    })
   }
  }
  const game=teacher?draft?.game:result.game
  if(game){
   const board=document.createElement('div')
   panel.append(board);play(board,game)
  }
 }
 await refresh()
}
