// The kernel holds the student's moves only. Grading is server-side.
export function journey(mode,cards){
 const n=cards.length
 return window.GAKernel({
   init:()=>({answers:[],route:[],remaining:cards.map((_,i)=>i),selected:[2,3].includes(mode)?null:0}),
   status:s=>s.remaining.length?'playing':'done',
   progress:s=>s.route.length/n,
   actions:s=>s.selected===null?s.remaining.map(i=>({id:'map'+i,i})):
     cards[s.selected].game.slice(1).map((v,i)=>({id:String(i),v})),
   apply(s,a){
     if(s.selected===null){s.selected=a.i;return}
     s.answers[s.selected]=a.v
     s.route.push(s.selected)
     s.remaining=s.remaining.filter(i=>i!==s.selected)
     s.selected=[2,3].includes(mode)?null:s.remaining[0]
   }
 }).api
}
