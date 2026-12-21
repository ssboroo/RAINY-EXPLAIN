export function play(board,p){
 // Older offline Chromium builds lack the CSS visibility API.
 if(!Element.prototype.checkVisibility)Element.prototype.checkVisibility=function(){
  return this.getClientRects().length>0 && getComputedStyle(this).visibility==="visible"
 }
 board.className='native'
 let stock,turn,history
 function reset(){stock=[9,0,0,0];turn=0;history=[];draw()}
 function draw(){
  board.replaceChildren()
  function add(parent,tag,value,cls=''){
   const el=document.createElement(tag)
   el.textContent=value;el.className=cls;parent.append(el);return el
  }
  const won=stock[3]>=p.goal
  const enabled=a=>stock[a.source]>=a.cost
  const lost=!won&&(turn>=p.limit||!p.actions.some(enabled))
  add(board,'small','RAINY  /  ТУРШИЛТЫН ТАЛБАР')
  add(board,'h2',p.title)
  add(board,'div',p.mission)
  const line=add(board,'div','','nline')
  add(line,'b',won?'Яллаа!':lost?'Дахин туршаарай':turn?'Алхам '+turn:'Эхлэхэд бэлэн').setAttribute('role','status')
  add(line,'span','Үлдсэн нүүдэл '+(p.limit-turn))
  const stocks=add(board,'div','','nstocks')
  p.resources.forEach((name,i)=>{
   const card=add(stocks,'div','')
   add(card,'strong',stock[i])
   add(card,'div',name)
   add(card,'div','●'.repeat(stock[i]),'ndots')
  })
  add(board,'p','Зорилго · '+p.resources[3]+' × '+p.goal+'　 /　Багтаамж тус бүр 9')
  const choices=add(board,'div','','nchoices')
  p.actions.forEach((a,i)=>{
   const b=add(choices,'button',a.name)
   b.id='action'+i
   add(b,'span',a.cost+' '+p.resources[a.source]+' → '+a.gain+' '+p.resources[a.target])
   b.disabled=won||lost||!enabled(a)
   b.onclick=()=>{
    history.push(stock.slice())
    stock[a.source]-=a.cost
    stock[a.target]=Math.min(9,stock[a.target]+a.gain)
    turn++;draw()
   }
  })
  const controls=add(board,'div','','nline')
  const undo=add(controls,'button','Буцаах')
  undo.disabled=!turn
  undo.onclick=()=>{stock=history.pop();turn--;draw()}
  const retry=add(controls,'button','Дахих')
  retry.id='retry';retry.onclick=reset
 }
 reset()
}
