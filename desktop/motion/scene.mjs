import '../web/weather.js'
import {sky} from './scenery.mjs'
let plate
import {assembly} from './solids.mjs'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const canvas=document.querySelector('#art'),c=canvas.getContext('2d',{alpha:false})
const W=canvas.width,H=canvas.height,land=W/H>1.24,U=Math.min(W,H),D=Math.round(U*(land?.87:W===H?.545:.74))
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
    renderer.setSize(Math.min(2304,Math.round(D*1.22)),Math.min(2304,Math.round(D*1.22)))
    renderer.toneMapping=T.ACESFilmicToneMapping
    renderer.toneMappingExposure=1.14
    camera=new T.PerspectiveCamera(34,1,.05,40)
    camera.position.set(0,.28,4.45);camera.lookAt(0,0,0)
  }
  world=new T.Scene()
  world.add(new T.HemisphereLight(0xf5f8ff,0x8194c1,1.44))
  for(const [x,y,z,color,power] of [[-3,5,4,0xffebcb,3.25],[4,2,-3,0x94dbff,4.9],[2,-1,3,0xa0caff,.63]]){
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
  group.scale.setScalar(2.28/Math.max(.001,box.getSize(new T.Vector3()).length()*.84,...box.getSize(new T.Vector3()).toArray()))
  world.add(group)
}
window.loadShot=async(shot,i)=>{
 if(i){
   prev.getContext('2d').drawImage(canvas,0,0);start+=s.frames
   if(s.three)world.traverse(m=>{m.geometry?.dispose();m.material?.map?.dispose();m.material?.dispose()})
 }
 s=shot;index=shot.filmIndex??i;count=shot.filmCount??count;accent=s.accent||['#6aefd4','#ffb85e','#a7afff','#fe9387'][i%4]
 const backdrop=s.model==='custom'&&s.environment?{...s,model:s.environment}:s
 plate=sky(W,H,land?W*.72:W*.5,land?H*.5:H*.34,backdrop,accent)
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
 const glide=.5-.5*Math.cos(t*Math.PI)
 if(s.fullArt){
      const view=rainyCamera(s.camera,t)
      if(view){
        const [,cx,cy,z]=view
        const factor=Math.max(W/img.width,H/img.height)*z/100
        const w=img.width*factor,h=img.height*factor
        c.drawImage(img,(W-w)*(.5+cx/200),(H-h)*(.5+cy/200),w,h)
      }else{
   const travel=s.travel<0?1-glide:glide
   const scale=Math.max(W/img.naturalWidth,H/img.naturalHeight)*(1.04+.1*travel)
   const w=img.naturalWidth*scale,h=img.naturalHeight*scale
   c.drawImage(img,(W-w)*(.5+s.pan*(glide-.5)*.9),(H-h)*.5,w,h)
      }
      window.rainyWeather(c,W,H,s.brief||'',f/30)
      for(const item of s.vectors||[]){
        c.save()
        c.translate(item.dx*glide*W/1000,item.dy*glide*H/1000)
        c.fillStyle=item.color
        c.beginPath()
        for(const [px,py] of item.points)c.lineTo(px*W/1000,py*H/1000)
        c.closePath()
        c.fill()
        c.restore()
      }
   if(s.caption){
     const grad=c.createLinearGradient(0,H*.58,0,H)
     grad.addColorStop(0,'#070b1400');grad.addColorStop(1,'#070b14e6')
     c.fillStyle=grad;c.fillRect(0,H*.58,W,H*.42)
     const [rows,px]=lines(s.caption,W*.82,H*.22,U*.05)
     c.save();type(px,650);c.textAlign='center';c.textBaseline='middle';c.fillStyle='#fff'
     c.shadowColor='#000';c.shadowBlur=6
     rows.forEach((line,j)=>c.fillText(line.trim(),W*.5,H*.91-(rows.length-1-j)*px*1.19,W*.84))
     c.restore()
   }
   if(start>0&&f<fade){c.globalAlpha=1-(f+1)/fade;c.drawImage(prev,0,0);c.globalAlpha=1}
   return canvas.toDataURL('image/png').split(',')[1]
 }
 c.drawImage(plate,-U*.016*glide,0,W+U*.016,H)
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high'
 const shotCam=rainyCamera(s.camera,t)
 c.save();c.translate(x,y)
 if(shotCam){
   c.translate(-shotCam[1]*D*.001,-shotCam[2]*D*.001)
   c.scale(shotCam[3]/110,shotCam[3]/110)
 }
 for(let j=0;j<(s.model?0:3);j++){
   c.strokeStyle=accent+'30';c.lineWidth=U*.001
   c.beginPath();c.arc(0,0,D*(.46+j*.048),0,tau);c.stroke()
   const angle=j*2.7+t*(j+1)*.64
   c.fillStyle=accent;c.beginPath();c.arc(D*(.46+j*.048)*Math.cos(angle),D*(.46+j*.048)*Math.sin(angle),U*.004,0,tau);c.fill()
 }
 if(s.three&&!['saturn','satellite','molecule'].includes(s.model)){
   c.save();c.translate(0,D*.38);c.scale(1,.14)
   const sh=c.createRadialGradient(0,0,0,0,0,D*.385)
   sh.addColorStop(0,'#010714aa');sh.addColorStop(1,'#01071400')
   c.fillStyle=sh;c.fillRect(-D*.4,-D*.4,D*.8,D*.8);c.restore()
 }
 c.globalAlpha=b
 const act=s.three?s.action58:'auto'
 const path58=act==='fly'?[.42*(glide-.5),.08*Math.cos(Math.PI*t)]:act==='drive'?[.35*(glide-.5),0]:act==='rise'?[0,.32*(.5-glide)]:act==='fall'?[0,.3*(t*t-.5)]:act==='still'||act==='spin'?[0,0]:null
 const lift=['wind','solar','city','forest','castle'].includes(s.model)?0:s.move==='rise'?.062*(.5-t):.014*Math.sin(t*tau)
 if(path58)c.translate(path58[0]*D,path58[1]*D)
 else c.translate(s.move==='drive'?(t-.5)*D*.24:s.move==='orbit'?D*.064*Math.cos(t*tau):0,D*(lift+.15*(1-b)))
 const k=.76+b*.21+.04*t
 c.scale(k,k)
 if(s.three){
   group.rotation.y=(s.move==='turn'?2.8:1.1)*(t-.5)+.55*(1-a)
   if(s.model)group.rotation.y=.87*(glide-.5)
   if(s.model==='custom'){
     const side=index%2?-1:1
     group.rotation.y=side*(glide-.5)*(s.move==='turn'?1.68:.78)
   }
   if(['city','castle','solar','forest','wind'].includes(s.model)){group.rotation.x=s.model==='wind'?.23:.39;group.rotation.y=.21+.51*glide}
   else group.rotation.x=.13*Math.sin(t*tau)
   group.children[0].children.forEach((m,j)=>{if(!s.image&&!s.model)m.rotation.z=t*(1+j*.33)})
   const rotor=group.getObjectByName('rotor')
   if(s.model==='custom'&&s.move==='drive'){
     group.rotation.x=.21
     group.rotation.y=-.68+.49*glide
   }
   if(rotor)rotor.rotation.z=.18+f/30*1.46
   camera.position.set(.26*Math.sin(t*3),.3-.22*t,4.65-.35*t)
   if(s.environment==='forest'&&s.model==='custom'){
     group.rotation.x=.24
     group.rotation.y=.45*(glide-.5)
   }
   if(act==='spin')group.rotation.set(.15,t*tau,0)
   if(act==='fly')group.rotation.z=.09*Math.cos(t*Math.PI)
   if(act==='drive'){
     group.rotation.set(.18,-.41,0)
     const dist=(glide-.5)*.35*D
     for(const m of group.children[0].children){
       if(m.geometry?.type==='CylinderGeometry'&&Math.abs(m.rotation.x-Math.PI/2)<.001){
         const radius=m.scale.x*.5*group.scale.x*D/(2*4.45*Math.tan(17*Math.PI/180))
         m.rotation.y=-dist/Math.max(1,radius)
       }
     }
   }
   if(act==='still'){group.rotation.set(.15,0,0);camera.position.set(0,.28,4.45)}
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
 const left=W*.062,tw=land?W*.398:W*.87
 const heading=s.heading||title
 const showHeading=s.text!==heading&&heading.length<=50&&s.text.length<126&&(land||W<H)
 const label=showHeading||s.text===heading?title:heading
 c.fillStyle=accent;c.globalAlpha=a
 c.fillRect(left,.073*H,U*.043,U*.005)
 type(.026*U,600);c.textBaseline='middle'
 c.fillText(label,left+U*.063,.075*H,.62*W)
 c.textAlign='right';c.fillStyle='#d8e9f8'
 c.fillText(String(index+1).padStart(2,'0')+'   /   '+String(count).padStart(2,'0'),W-left,.075*H,.14*W)
 const [rows,h]=lines(s.text,tw,land?(showHeading?.36:.58)*H:(showHeading?.155:.245)*H,U*(showHeading?(land?.044:.052):land?.069:.061))
 c.textAlign=land?'left':'center'
 const [head,hh]=showHeading?lines(heading,tw,H*(land?.215:.105),U*.083):[[],0]
 const block=head.length*hh*1.09+(showHeading?U*.037:0)+rows.length*h*1.22
 let cy=H*(land?.5:showHeading?.72:.763)-block/2
 if(showHeading){
   type(hh,750);c.fillStyle='#f9fbff'
   head.forEach((line,j)=>c.fillText(line.trim(),land?left:W/2,cy+(j+.5)*hh*1.09,tw))
   cy+=head.length*hh*1.09+U*.037
 }
 type(h,showHeading?500:700)
 c.fillStyle=showHeading?'#d2e3f3':'#f6f8ff'
 rows.forEach((row,j)=>{
   const v=Math.min(1,Math.max(0,d*1.22-.22*j/Math.max(1,rows.length-1)))
   c.globalAlpha=v
   c.fillText(row.trim(),land?left:W/2,cy+(j+.5)*h*1.22+(1-v)*U*.029,tw)
 })
 c.restore()
 const segment=(W-2*left)/count
 for(let i=0;i<count;i++){
   const gap=Math.min(segment*.12,U*.008),l=left+i*segment
   c.fillStyle='#ffffff28';c.fillRect(l,.932*H,segment-gap,U*.004)
   c.fillStyle=accent;c.fillRect(l,.932*H,(segment-gap)*(i<index?1:i===index?(f+1)/s.frames:0),U*.004)
 }
 if(start>0&&f<fade){const blend=(f+1)/fade;c.globalAlpha=1-blend*blend*(3-2*blend);c.drawImage(prev,0,0);c.globalAlpha=1}
 return canvas.toDataURL('image/png').split(',')[1]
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

function rainyCamera(keys,t){
 if(!keys?.length)return null
 const p=Math.min(100,Math.max(0,t*100))
 const n=keys.findIndex(k=>k[0]>=p)
 if(n<1)return keys[n===0?0:keys.length-1]
 const a=keys[n-1],b=keys[n],f=(p-a[0])/(b[0]-a[0]),v=f*f*(3-2*f)
 return a.map((x,i)=>x+(b[i]-x)*v)
}
