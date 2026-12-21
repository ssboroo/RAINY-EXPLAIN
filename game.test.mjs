import assert from 'node:assert/strict'
import {journey} from './static/game.js'
globalThis.window=globalThis
await import('./static/ga-kernel.js')
const cards=[1,2,3].map(i=>({game:['Q','a'+i,'b','c']}))
for(let mode=0;mode<6;mode++){
 const game=journey(mode,cards)
 game.reset(1)
 assert.equal(game.step('bad'),false)
 for(let i=2;i>=0;i--){
   if(mode===2||mode===3)assert.ok(game.step('map'+i))
   assert.ok(game.step('0'))
 }
 assert.equal(game.progress(),1)
 assert.deepEqual(game.state().answers,['a1','a2','a3'])
 assert.equal(game.status(),'done')
}
const {phase,letters}=await import('./static/activities.js')
assert.deepEqual([-5,0,30,100,101].map(phase),['Мөс','Хайлах цэг','Шингэн ус','Буцлах цэг','Усны уур'])
const tiles=letters(['уул','ус','дулаан'])
assert.equal(tiles.filter(c=>c==='у').length,2)
assert.equal(tiles.filter(c=>c==='а').length,2)
assert.equal(tiles.length,8)
