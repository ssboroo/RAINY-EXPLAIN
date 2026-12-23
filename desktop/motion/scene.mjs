import {assembly} from './solids.mjs'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const canvas=document.querySelector('#art'),c=canvas.getContext('2d',{alpha:false})
const W=canvas.width,H=canvas.height,land=W/H>1.24,U=Math.min(W,H),D=Math.round(U*(land?.8:W===H?.56:.68))
const prev=document.createElement('canvas');prev.width=W;prev.height=H
const tau=2*Math.PI
let title,count,fade,s,index,start=0,renderer,world,camera,group,img,accent
window.setup=(name,n,blend)=>{title=name;count=n;fade=blend}
function svgGraphic(){
  const pct=s.metric.endsWith('%')?Math.min(100,parseFloat(s.metric.replace(',','.'))):null
  const curves=Array.from({length:24},(_,i)=>
    `<ellipse cx="250" cy="250" rx="210" ry="92" transform="rotate(${7.5*i} 250 250)" opacity=".68"/>`).join('')
  return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 500 500">
    <g stroke="${accent}" fill="none" stroke-width="2">${pct===null?curves:
    `<g stroke-width="18"><circle cx="250" cy="250" r="196" opacity=".18"/><circle cx="250" cy="250" r="196" transform="rotate(-90 250 250)" pathLength="100" stroke-dasharray="${pct} 100" stroke-linecap="round"/></g>`}</g></svg>`)
}
function geometry(){
  const shape=new T.Group()
  for(let j=0;j<6;j++){
    const ring=new T.Mesh(new T.TorusGeometry(1-j*.12,.048,16,96),
     new T.MeshStandardMaterial({color:j%2?accent:0xe5ebff,metalness:.42,roughness:.24}))
    ring.rotation.set(j*.37,j*.57,0);shape.add(ring)
  }
  shape.add(new T.Mesh(new T.IcosahedronGeometry(.23,1),new T.MeshStandardMaterial({color:accent})))
  return shape
}
async function build(){
  if(!renderer){
    renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
    renderer.setSize(D,D)
    camera=new T.PerspectiveCamera(34,1,.05,40)
    camera.position.set(0,.28,4.45);camera.lookAt(0,0,0)
  }
  world=new T.Scene()
  world.add(new T.HemisphereLight(0xf5f8ff,0xb3b8ea,1.7))
  for(const [x,y,z,color,power] of [[3,5,4,0xffefd4,2.2],[-4,1,-3,0x7fdfff,3.5]]){
    const light=new T.DirectionalLight(color,power);light.position.set(x,y,z);world.add(light)
  }
  // Place the subject inside an actual depth field with deterministic parallax.
  const positions=[]
  for(let j=0;j<220;j++){
    const a=j*2.39996,r=1.28+(j%13)*.14
    positions.push(Math.sin(a)*r,Math.cos(a)*r,-(j%17)*.22)
  }
  const field=new T.BufferGeometry()
  field.setAttribute('position',new T.Float32BufferAttribute(positions,3))
  const dust=new T.Points(field,new T.PointsMaterial({color:accent,size:.012,opacity:.64,transparent:true}))
  world.add(dust)
  const model=s.model?assembly(s.model,s.parts):s.image?(await new GLTFLoader().loadAsync(s.image)).scene:geometry()
  const box=new T.Box3().setFromObject(model)
  model.position.sub(box.getCenter(new T.Vector3()))
  group=new T.Group();group.add(model)
  group.scale.setScalar(2.05/Math.max(...box.getSize(new T.Vector3()).toArray()))
  world.add(group)
}
window.loadShot=async(shot,i)=>{
 if(i){
   prev.getContext('2d').drawImage(canvas,0,0);start+=s.frames
   if(s.three)world.traverse(m=>{m.geometry?.dispose();m.material?.map?.dispose();m.material?.dispose()})
 }
 s=shot;index=i;accent=s.accent||['#6aefd4','#ffb85e','#a7afff','#fe9387'][i%4]
 if(s.three)await build()
 else{img=new Image();img.src=s.image||svgGraphic();await img.decode()}
}
function type(size,weight=700){c.font=weight+' '+size+'px "Segoe UI",Arial,sans-serif'}
function lines(text,width,maxHeight,px){
 for(;;px-=1){
   type(px)
   let row='',out=[]
   for(const word of text.split(/\s+/)){
     if(row&&c.measureText(row+' '+word).width>width){out.push(row);row=''}
     for(const ch of word){
       if(c.measureText(row+ch).width>width){out.push(row);row=''}
       row+=ch
     }
     row+=' '
   }
   out.push(row)
   if(out.length*px*1.2<=maxHeight||px<9)return [out,px]
 }
}
window.paint=frame=>{
 const f=Math.min(s.frames-1,Math.max(0,frame-start)),t=f/s.frames
 const [a,b,d]=s.phases[f]||[1,1,1]
 const x=land?W*.72:W*.5,y=land?H*.5:H*.34
 const bg=c.createRadialGradient(x,y,0,x,y,W*.78)
 bg.addColorStop(0,['#174956','#573849','#30396e','#5c3444'][index%4]);bg.addColorStop(1,'#070f22')
 c.fillStyle=bg;c.fillRect(0,0,W,H)
 c.save()
 if(s.model==='saturn'||s.model==='satellite'){
   for(let i=1;i<190;i++){
     c.fillStyle='rgba(210,235,255,'+(.33+.25*Math.sin(i+t*5))+')'
     c.fillRect(((i*377.91+t*14)%W),((i*i*63.7)%H),1+i%3,1+i%3)
   }
 }
 c.restore()
 c.save();c.translate(x,y)
 for(let j=0;j<(s.model?0:3);j++){
   c.strokeStyle=accent+'30';c.lineWidth=U*.001
   c.beginPath();c.arc(0,0,D*(.46+j*.048),0,tau);c.stroke()
   const angle=j*2.7+t*(j+1)*.64
   c.fillStyle=accent;c.beginPath();c.arc(D*(.46+j*.048)*Math.cos(angle),D*(.46+j*.048)*Math.sin(angle),U*.004,0,tau);c.fill()
 }
 if(s.three&&[2,4,5,7,8,9,10,11,12,13,14,15].includes(s.obj)){
   c.save();c.scale(1,.12)
   let sh=c.createRadialGradient(0,D*3,0,0,D*3,D*.34)
   sh.addColorStop(0,'#030814aa');sh.addColorStop(1,'#03081400')
   c.fillStyle=sh;c.fillRect(-D*.5,D*2.5,D,D);c.restore()
 }
 c.globalAlpha=b
 const lift=s.move==='rise'?.1*(.5-t):.022*Math.sin(t*tau)
 c.translate(s.move==='drive'?(t-.5)*D*.24:s.move==='orbit'?D*.064*Math.cos(t*tau):0,D*(lift+.15*(1-b)))
 const k=.76+b*.21+.04*t
 c.scale(k,k)
 if(s.three){
   group.rotation.y=(s.move==='turn'?2.8:1.1)*(t-.5)+.55*(1-a)
   if(s.model)group.rotation.y=.72*(t-.5)
   if(s.model==='city'||s.model==='castle')group.rotation.x=.32
   else group.rotation.x=.13*Math.sin(t*tau)
   group.children[0].children.forEach((m,j)=>{if(!s.image&&!s.model)m.rotation.z=t*(1+j*.33)})
   const rotor=group.getObjectByName('rotor')
   if(rotor)rotor.rotation.z=t*2*tau
   camera.position.set(.26*Math.sin(t*3),.3-.22*t,4.65-.35*t)
   camera.lookAt(0,0,0)
   renderer.render(world,camera)
   c.drawImage(renderer.domElement,-D/2,-D/2,D,D)
 }else{
   c.save()
   c.rotate(s.image?Math.sin(t*tau)*.05:s.metric.endsWith('%')?0:t*.6)
   const scale=.85*D/Math.max(img.naturalWidth,img.naturalHeight)
   const w=img.naturalWidth*scale,h=img.naturalHeight*scale
   c.drawImage(img,-w/2,-h/2,w,h);c.restore()
   if(s.metric&&!s.image){
     c.fillStyle='#071729';c.beginPath();c.arc(0,0,D*.23,0,tau);c.fill()
     c.fillStyle='#ffffff';type(D*.14);c.textAlign='center';c.textBaseline='middle'
     c.fillText(s.metric,0,0,D*.42)
   }
 }
 c.restore()
 c.save()
 const left=W*.067,tw=land?W*.39:W*.866
 c.fillStyle=accent;c.globalAlpha=a;type(.029*U,600)
 c.fillText(s.heading||title,left,.08*H,.72*W)
 c.textAlign='right';c.fillText(String(index+1).padStart(2,'0')+' / '+String(count).padStart(2,'0'),W-left,.08*H,.13*W)
 const [rows,h]=lines(s.text,tw,land?.60*H:.25*H,U*(land?.072:.066))
 c.textAlign=land?'left':'center'
 c.fillStyle='#f6f8ff';c.textBaseline='middle';c.globalAlpha=d
 const cy=H*(land?.5:.766)+(1-d)*U*.05
 rows.forEach((row,j)=>c.fillText(row.trim(),land?left:W/2,cy+(j-(rows.length-1)/2)*h*1.2,tw))
 c.restore()
 c.fillStyle='#ffffff26';c.fillRect(left,.93*H,W-2*left,U*.005)
 c.fillStyle=accent;c.fillRect(left,.93*H,(W-2*left)*(index+t)/count,U*.005)
 if(index&&f<fade){c.globalAlpha=1-(f+1)/fade;c.drawImage(prev,0,0);c.globalAlpha=1}
 return canvas.toDataURL('image/jpeg',.965).split(',')[1]
}

import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
window.exportSolid=async([key,parts])=>{
  const model=assembly(key,parts)
  const data=await new GLTFExporter().parseAsync(model,{binary:true})
  const bytes=new Uint8Array(data)
  let result=''
  for(let i=0;i<bytes.length;i+=24576)result+=btoa(String.fromCharCode(...bytes.subarray(i,i+24576)))
  return result
}
