import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
const colors={mint:0x56e7c3,gold:0xffb853,pearl:0xe8ecfa,navy:0x182344,coral:0xff634c,steel:0x8997b1,blue:0x318aff,glass:0x7ceaff}
export function assembly(key,parts){
 const root=new T.Group(),materials={},geoms={}
 function part(type,col,x,y,z,w,h,d,rx=0,ry=0,rz=0,parent=root){
  const geo=geoms[type]??=({
   box:()=>new RoundedBoxGeometry(1,1,1,2,.045),sphere:()=>new T.SphereGeometry(.5,48,28),
   cone:()=>new T.ConeGeometry(.5,1,40),cylinder:()=>new T.CylinderGeometry(.5,.5,1,40),
   torus:()=>new T.TorusGeometry(.445,.055,12,64),diamond:()=>new T.OctahedronGeometry(.5),
   capsule:()=>new T.CapsuleGeometry(.32,.36,10,28),tube:()=>new T.CylinderGeometry(.5,.5,1,42,1,true)
  })[type]()
  const mat=materials[col]??=new T.MeshStandardMaterial({color:colors[col]??col,roughness:.34,metalness:['gold','steel'].includes(col)?.45:.1,side:T.DoubleSide,transparent:col==='glass',opacity:col==='glass'?.52:1})
  const m=new T.Mesh(geo,mat);m.position.set(x,y,z);m.scale.set(w,h,d)
  m.rotation.set(...[rx,ry,rz].map(v=>v*Math.PI/180));parent.add(m);return m
 }
 const box=(...a)=>part('box',...a),ball=(c,x,y,z,r)=>part('sphere',c,x,y,z,r,r,r)
 if(key==='custom')parts.forEach(p=>part(...p))
 if(key==='saturn'){
  const map=document.createElement('canvas');map.width=64;map.height=512
  const ctx=map.getContext('2d')
  for(let i=0;i<512;i++){
   ctx.fillStyle='hsl('+(31+7*Math.cos(i*.13))+',56%,'+(67+8*Math.sin(i*.085)+4*Math.cos(i*.51)+2*Math.sin(i*1.86))+'%)'
   ctx.fillRect(0,i,64,1)
  }
  const tex=new T.CanvasTexture(map);tex.colorSpace=T.SRGBColorSpace
  const planet=ball('pearl',0,0,0,2.35);planet.material.map=tex;planet.rotation.z=-.26
  for(let i=0;i<42;i++){
   if(i===24||i===25||i===35)continue
   const r=1.38+i*.027
   const ring=new T.Mesh(new T.RingGeometry(r,r+.024,128),new T.MeshStandardMaterial({color:i%3?0xffdbad:0xaf857a,side:T.DoubleSide,transparent:true,opacity:.54+.35*Math.sin(i*.4)}))
   ring.rotation.set(1.24,-.25,0);root.add(ring)
  }
 }
 if(key==='satellite'){
  part('cylinder','gold',0,0,0,1.4,1.65,1.4)
  box('steel',0,0,0,5,.1,.1)
  for(const sign of [-1,1]){
   box('pearl',sign*2.05,0,0,2.15,1.38,.12)
   for(let j=0;j<6;j++)for(let k=0;k<4;k++)box('blue',sign*(1.17+j*.35),-.495+k*.33,.08,.325,.306,.055)
  }
  part('cylinder','pearl',0,1,0,.18,.6,.18)
  part('cone','steel',0,1.38,0,1.58,.55,1.58,180)
  ball('coral',0,1.76,0,.2)
 }
 if(key==='city'){
  box('navy',0,-.14,0,7,.27,6)
  for(let i=0;i<5;i++)for(let j=0;j<4;j++){
   const x=(i-2)*1.34,z=(j-1.5)*1.46,h=.7+(i*11+j*7)%13*.27
   box((i+j)%2?'steel':'navy',x,h/2,z,1,h,1.04)
   for(let y=.28;y<h-.1;y+=.34)box((i+j)%3?'gold':'mint',x,y,z+.53,.76,.09,.03)
   box('glass',x,h+.05,z,.8,.1,.8)
  }
 }
 if(key==='castle'){
  box('pearl',0,0,0,4,1.6,3);box('navy',0,-.22,1.51,.88,1.16,.15)
  for(const x of [-2,2])for(const z of [-1.5,1.5]){
   part('cylinder','steel',x,.45,z,1,2.5,1)
   part('cone','coral',x,2.3,z,1.33,1.55,1.33)
   box('gold',x,1,z+.5,.15,.34,.04)
  }
  box('pearl',0,1,0,1.7,2.2,1.7);part('cone','navy',0,2.9,0,2.5,1.8,2.5)
  for(let j=-3;j<=3;j++)box('pearl',j*.46,.9,1.37,.29,.36,.26)
 }
 if(key==='wind'){
  part('cylinder','mint',0,-2,0,2.5,.28,2.5)
  part('cylinder','pearl',0,-.72,0,.18,2.65,.18)
  const hub=new T.Group();hub.position.set(0,.62,.16);root.add(hub);hub.name='rotor'
  ball('gold',0,.62,.31,.4)
  for(let j=0;j<3;j++){
   const a=j*Math.PI*2/3
   box('pearl',-Math.sin(a)*.91,Math.cos(a)*.91,0,.18,1.72,.12,0,0,120*j,hub)
  }
 }
 if(key==='molecule'){
  ball('navy',0,0,0,1.12)
  for(const v of [[1,1,1],[-1,-1,1],[1,-1,-1],[-1,1,-1]]){
   ball('coral',...v,.82)
   const m=part('cylinder','pearl',...v.map(n=>n/2),.16,1.72,.16)
   m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),new T.Vector3(...v).normalize())
  }
 }
 return root
}
