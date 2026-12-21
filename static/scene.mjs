import {Easing,clamp,TAU} from './motion.js'
const frames=Number(process.argv[2])
console.log(JSON.stringify(Array.from({length:frames},(_,i)=>{
  const t=i/frames
  return [Easing.easeOutCubic(clamp(t*5)), ...[1,2,3,4].map(j=>{
    const a=t*TAU*.65+j*2
    return [1540+Math.sin(a)*j*90,590+Math.cos(a)*j*90]
  })]
})))
