import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
const colors={soil:0x845238,green:0x237457,meadow:0x8cbf45,slate:0x50678a,ochre:0xc98034,rose:0xff8da6,mint:0x56e7c3,gold:0xffb853,pearl:0xe8ecfa,navy:0x182344,coral:0xff634c,steel:0x8997b1,blue:0x318aff,glass:0x7ceaff}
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
 if(key==='custom')parts.forEach(p=>{
   if(p[0]==='loft'){
     const sections=p.slice(11),verts=[],faces=[],N=48,steps=32
     function value(i,k){return sections[4*Math.min(4,Math.max(0,i))+k]}
     function spline(t,k){
       const i=Math.min(3,Math.floor(t)),u=t-i
       const a=value(i-1,k),b=value(i,k),c=value(i+1,k),d=value(i+2,k)
       return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*b-3*c+d-a)))
     }
     for(let j=0;j<=steps;j++){
       const t=4*j/steps,x=spline(t,0)-.5,z=spline(t,1)-.5
       const rx=Math.max(.0005,.5*spline(t,2)),rz=Math.max(.0005,.5*spline(t,3))
       for(let i=0;i<N;i++){
         const angle=2*Math.PI*i/N
         verts.push(x+rx*Math.cos(angle),j/steps-.5,z+rz*Math.sin(angle))
         if(j){
           const a=(j-1)*N+i,b=(j-1)*N+(i+1)%N
           faces.push(a,a+N,b,b,a+N,b+N)
         }
       }
     }
     for(let i=1;i<N-1;i++){
       const h=steps*N
       faces.push(0,i,i+1,h,h+i+1,h+i)
     }
     const geo=new T.BufferGeometry()
     geo.setAttribute('position',new T.Float32BufferAttribute(verts,3))
     geo.setIndex(faces);geo.computeVertexNormals()
     const mesh=part('box',...p.slice(1,11))
     mesh.geometry=geo
     return
   }
   if(p[0]!=='profile'){part(...p);return}
   // Revolve an editable silhouette with a thin inner wall and an open mouth.
   const radii=p.slice(11),points=[new T.Vector2(0,-.5)]
   radii.forEach((r,i)=>points.push(new T.Vector2(.5*r,i/7-.5)))
   for(let i=7;i>=0;i--)points.push(new T.Vector2(Math.max(.002,radii[i]*.5-.022),i/7*.96-.46))
   points.push(new T.Vector2(0,-.46))
   const mesh=part('cylinder',...p.slice(1,11))
   mesh.geometry=new T.LatheGeometry(points,80)
 })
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
  for(const y of [-.76,-.4,.4,.76])part('cylinder','steel',0,y,0,1.44,.058,1.44)
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6
    box('navy',.7*Math.sin(a),0,.7*Math.cos(a),.125,.48,.04,0,i*30)
  }
  part('cylinder','steel',0,-.96,0,.85,.28,.85)
  part('cylinder','navy',0,-1.13,0,.61,.09,.61)
  ball('glass',0,-1.16,0,.41)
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
  for(let j=0;j<4;j++)for(let k=0;k<12;k++)
    box('pearl',(j-1.5)*1.34,.012,(k-5.5)*.48,.028,.02,.23)
  for(let j=0;j<3;j++)for(let k=0;k<13;k++)
    box('gold',(k-6)*.5,.012,(j-1)*1.46,.23,.02,.028)
  for(let i=0;i<5;i++)for(let j=0;j<4;j++){
   const x=(i-2)*1.34,z=(j-1.5)*1.46,h=.7+(i*11+j*7)%13*.27
   box((i+j)%2?'steel':'navy',x,h/2,z,1,h,1.04)
   for(let y=.28;y<h-.1;y+=.34)box((i+j)%3?'gold':'mint',x,y,z+.53,.76,.09,.03)
   for(let y=.28;y<h-.1;y+=.34)box('glass',x+.505,y,z,.03,.09,.76)
   box('glass',x,h+.05,z,.8,.1,.8)
   if((i+j)%3===1){box('steel',x,h+.18,z,.35,.21,.42);box('pearl',x,h+.37,z,.035,.41,.035);ball('coral',x,h+.6,z,.083)}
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
 // Low-poly miniature landscape. Each tree and panel is an independent solid.
 function pine(x,y,z,h){
   part('cylinder','steel',x,y+.13*h,z,.075*h,.3*h,.075*h)
   for(let j=0;j<3;j++)part('cone',[0x116056,0x158879,0x58c495][j],x,y+h*(.4+.17*j),z,h*(.54-j*.095),h*.54,h*(.54-j*.095))
 }
 if(['wind','solar','forest'].includes(key)){
   part('cylinder',0x233950,0,-2.27,0,4.45,.35,4.45)
   part('cylinder',0x5abd92,0,-2.04,0,4.47,.15,4.47)
   part('cylinder',0x9cddb2,0,-1.96,0,4.28,.045,4.28)
   for(let j=0;j<14;j++){
     const a=2*Math.PI*j/14
     if(j<6||j>8)pine(Math.cos(a)*1.83,-1.94,Math.sin(a)*1.83,.42+(j*13%7)*.081)
   }
   for(let j=0;j<9;j++){
     const a=j*2.399
     ball(0x619f88,Math.cos(a)*2,-1.94,Math.sin(a)*2,.1+(j%4)*.04)
   }
   if(key==='forest'){
     for(let j=0;j<14;j++){
       const r=.38*Math.sqrt(j),a=j*2.399
       pine(r*Math.cos(a),-1.94,r*Math.sin(a),3.32-1.5*r+.21*(j%3))
     }
   }
   if(key==='solar'){
     for(let j=0;j<2;j++){
       const panel=new T.Group()
       panel.rotation.x=-.8;panel.position.set(0,-1.26,1.24*j-.65);root.add(panel)
       box('steel',0,0,0,2.52,1.29,.08,0,0,0,panel)
       for(let u=0;u<8;u++)for(let v=0;v<4;v++)
         box((u+v)%3?0x245ac4:0x367ad1,(u-3.5)*.31,(v-1.5)*.31,.052,.294,.294,.026,0,0,0,panel)
       for(const x of [-.88,.88])part('cylinder','pearl',x,-1.62,panel.position.z,.11,.67,.11)
     }
     ball(0xffbf3e,.55,.38,-.85,.88)
     for(let i=0;i<12;i++){
       const a=Math.PI*i/6
       box('gold',.55-.67*Math.sin(a),.38+.67*Math.cos(a),-.85,.065,.22,.065,0,0,i*30)
     }
   }
 }
 if(key==='wind'){
   part('cylinder','pearl',0,-.624,0,.17,2.74,.17)
   part('cylinder','steel',0,-1.85,0,.43,.21,.43)
   box('pearl',0,.7,-.04,.36,.31,.72)
   box('navy',0,.7,-.38,.3,.2,.08)
   const hub=new T.Group();hub.position.set(0,.7,.35);root.add(hub);hub.name='rotor'
   ball('gold',0,.7,.45,.38)
   for(let j=0;j<3;j++){
     const blade=new T.Shape()
     blade.moveTo(-.042,.12);blade.lineTo(-.11,.45);blade.lineTo(.055,1.68)
     blade.lineTo(.10,1.68);blade.lineTo(.088,.38);blade.lineTo(.042,.12);blade.closePath()
     const wing=new T.Mesh(new T.ExtrudeGeometry(blade,{depth:.048,bevelThickness:.012,bevelSize:.01,bevelSegments:2}),materials.pearl)
     wing.rotation.z=j*Math.PI*2/3;hub.add(wing)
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
