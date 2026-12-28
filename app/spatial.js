// Non-destructive Three.js inspector. Only JSON offsets live in projects.
// The source scene is animated first. Restore every property after the render pass.
const Space=(()=>{
 let T,Loader,renderer,root,camera,scene,time,pass,selectedId='',entries=new Map(),views=[],mode='move',signature='';
 const custom=new Map(),materialCache=new WeakMap();
 const types={box:'Шоо',sphere:'Бөмбөрцөг',torus:'Цагираг',cylinder:'Цилиндр',cone:'Конус',diamond:'Талст',knot:'Зангилаа',light:'Гэрэл',glb:'GLB'};
 const names={Group:'Бүлэг',Object3D:'Биет',Mesh:'Биет',Line:'Шугам',Points:'Цэгүүд',PointLight:'Цэгэн гэрэл',DirectionalLight:'Чиглэлт гэрэл',AmbientLight:'Орчны гэрэл',HemisphereLight:'Тэнгэрийн гэрэл',Sprite:'Хавтгай',BoxGeometry:'Шоо',SphereGeometry:'Бөмбөрцөг',CylinderGeometry:'Цилиндр',PlaneGeometry:'Хавтгай',TorusGeometry:'Цагираг'};
 const spec={x:[0,-1e4,1e4,.05],y:[0,-1e4,1e4,.05],z:[0,-1e4,1e4,.05],rx:[0,-3600,3600,1],ry:[0,-3600,3600,1],rz:[0,-3600,3600,1],sx:[100,1,5000,1],sy:[100,1,5000,1],sz:[100,1,5000,1],opacity:[100,0,100,1],power:[100,0,1000,5],metal:[0,0,100,1],rough:[50,0,100,1]};
 const nums=Object.keys(spec);
 function value(k,v){const [d,a,b]=spec[k];return Number.isFinite(+v)?bound(+v,a,b):d}
 function pose(src){return Object.fromEntries(nums.map(k=>[k,value(k,src?.[k])]))}
 function read(v={}){
   return {...pose(v),name:String(v.name||'').slice(0,64),hidden:!!v.hidden,wire:!!v.wire,tint:!!v.tint,surface:!!v.surface,
    color:/^#[0-9a-f]{6}$/i.test(v.color)?v.color:'#8eafff',smooth:v.smooth!==false,
    keys:(Array.isArray(v.keys)?v.keys:[]).slice(0,450).filter(k=>Number.isFinite(k?.t)).map(k=>({...pose(k),t:bound(k.t,0,900)})).sort((a,b)=>a.t-b.t)};
 }
 const fail=()=>{throw Error('Зөвхөн гаднын файлгүй, шахаагүй GLB 2.0 загвар сонгоно уу. Хэмжээ 16 МБ хүртэл.')};
 function glb(src){
   if(typeof src!=='string'||src.length>22400000||!src.startsWith('data:model/gltf-binary;base64,'))fail();
   const bytes=Uint8Array.from(atob(src.split(',')[1]),c=>c.charCodeAt(0)),v=new DataView(bytes.buffer);
   if(v.byteLength<24||v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2||v.getUint32(8,true)!==v.byteLength||v.getUint32(16,true)!==0x4e4f534a)fail();
   const j=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+v.getUint32(12,true))));
   if(!j.meshes?.length||j.nodes?.length>4000||j.buffers?.length!==1||j.buffers[0].byteLength>bytes.length||
     (j.accessors||[]).some(a=>a.count>3000000||a.sparse)||JSON.stringify(j).match(/"uri"\s*:|KHR_draco|EXT_meshopt|KHR_texture_basisu/))fail();
   return bytes.buffer;
 }
 function parse(v){
   let edits={},adds=[];
   if(!Array.isArray(v.adds)||v.adds.length>48||Object.keys(v.edits||{}).length>4096)throw Error('3D төслийн хэмжээ хэтэрсэн.');
   for(let a of v.adds){
     if(!/^u[a-z0-9]{1,48}$/.test(a.id)||!Object.hasOwn(types,a.type)||adds.some(x=>x.id===a.id))throw Error('3D биет танигдсангүй.');
     let item={id:a.id,type:a.type};if(a.type==='glb'){glb(a.src);item.src=a.src}adds.push(item);
   }
   for(let [key,w] of Object.entries(v.edits||{}))if(/^(?:t\d+r\d+|u[a-z0-9]+|studio)(?:\.(?:\d+|cam))*$/.test(key)&&key.length<250)edits[key]=read(w);
   return {adds,edits};
 }
 function retarget(s,id){
   if(!s.spatial||s.id===id)return s.spatial;
   return {adds:s.spatial.adds,edits:Object.fromEntries(Object.entries(s.spatial.edits).filter(([k])=>!k.startsWith('t')))};
 }
 function model(s=scene){return s.spatial??={adds:[],edits:{}}}
 function at(d,t=time){
   if(!d.keys.length)return pose(d);
   const i=d.keys.findIndex(k=>k.t>=t);if(i<=0)return pose(i===0?d.keys[0]:d.keys.at(-1));
   const a=d.keys[i-1],b=d.keys[i];let u=bound((t-a.t)/Math.max(b.t-a.t,.00001),0,1);if(d.smooth)u=u*u*(3-2*u);
   return Object.fromEntries(nums.map(k=>[k,a[k]+(b[k]-a[k])*u]));
 }
 function frame(d,t){t=hundred(t);let p={...at(d,t),t};d.keys=d.keys.filter(k=>Math.abs(k.t-t)>.01);d.keys.push(p);d.keys.sort((a,b)=>a.t-b.t);return p}
 function split(s,r,t){
   for(let [k,d] of Object.entries(s.spatial?.edits||{})){
     if(!d.keys.length)continue;
     let other=r.spatial.edits[k];frame(d,t);frame(other,t);
     d.keys=d.keys.filter(p=>p.t<=t);other.keys=other.keys.filter(p=>p.t>=t).map(p=>({...p,t:p.t-t}));
   }
 }
 async function load(imports){
   if(!glOk)return;
   const map=document.createElement('script');map.type='importmap';map.textContent=JSON.stringify({imports});document.head.append(map);
   try{T=await import('rainy-three-core');Loader=(await import('rainy-GLTFLoader')).GLTFLoader}
   catch(e){console.warn('3D',e)}
 }
 function setup(){
   if(renderer)return;
   if(!T)throw Error('3D-д WebGL 2 шаардлагатай. Төхөөрөмжийн график хурдатгалыг шалгаарай.');
   renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
   root=new T.Scene();camera=new T.PerspectiveCamera(38,16/9,.02,500);camera.position.z=6;
   const sun=new T.DirectionalLight(0xfff1d8,2.6),rim=new T.DirectionalLight(0x90bbff,3);
   sun.position.set(4,6,5);rim.position.set(-4,2,-3);
   root.add(new T.HemisphereLight(0xffffff,0x5863a8,1.75),sun,rim);
 }
 async function make(a){
   if(a.type==='glb'){
     let manager=new T.LoadingManager();manager.setURLModifier(url=>{if(!url.startsWith('blob:'))fail();return url});
     const obj=(await new Loader(manager).parseAsync(glb(a.src),'')).scene,b=new T.Box3().setFromObject(obj);
     if(b.isEmpty())fail();
     let group=new T.Group(),size=b.getSize(new T.Vector3()),k=1.9/Math.max(.001,size.x,size.y,size.z);
     obj.position.sub(b.getCenter(new T.Vector3()));group.add(obj);group.scale.setScalar(k);return group;
   }
   if(a.type==='light'){let l=new T.PointLight(0xffffff,40);l.position.set(-1,2,3);return l}
   let geo=({box:()=>new T.BoxGeometry(1.5,1.5,1.5),sphere:()=>new T.SphereGeometry(.95,56,36),torus:()=>new T.TorusGeometry(.8,.24,32,96),cylinder:()=>new T.CylinderGeometry(.7,.7,1.8,48),cone:()=>new T.ConeGeometry(.9,1.9,48),diamond:()=>new T.IcosahedronGeometry(1,0),knot:()=>new T.TorusKnotGeometry(.64,.21,156,22)})[a.type]();
   return new T.Mesh(geo,new T.MeshStandardMaterial({color:0x8eafff,metalness:.3,roughness:.28}));
 }
 function release(obj){
   obj.traverse(o=>{o.geometry?.dispose();for(let m of [].concat(o.material||[])){for(let v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose()}});
 }
 async function prepare(s){
   const list=s.spatial?.adds||[];
   if(list.length)setup();
   for(let [key,item] of custom)if(!list.some(a=>a.id===key&&a.type===item.type&&a.src===item.src)){
     item.obj?.removeFromParent();if(item.obj)release(item.obj);custom.delete(key);
   }
   await Promise.all(list.map(async a=>{
     if(!custom.has(a.id))custom.set(a.id,{...a,ready:make(a)});
     let entry=custom.get(a.id);
     try{entry.obj=await entry.ready}catch(e){custom.delete(a.id);throw Error('3D загварыг уншиж чадсангүй. GLB файлаа шалгана уу.')}
   }));
 }
 function begin(s,t){
   if(scene!==s){selectedId='';signature=''}
   scene=s;time=t;pass=0;entries.clear();views=[];
 }
 function material(o,src,d,p,i){
   let slots=materialCache.get(o)||[];materialCache.set(o,slots);
   if(slots[i]?.src!==src){
     slots[i]?.m.dispose();slots[i]={src,m:src.clone()};
   }
   const m=slots[i].m;
   if(m.color&&src.color){m.color.copy(src.color);if(d.tint)m.color.set(d.color)}
   if('wireframe'in m)m.wireframe=d.wire||src.wireframe;
   m.opacity=src.opacity*p.opacity/100;m.transparent=src.transparent||m.opacity<1;m.depthWrite=m.opacity<1?false:src.depthWrite;
   if('roughness'in m){m.roughness=d.surface?p.rough/100:src.roughness;m.metalness=d.surface?p.metal/100:src.metalness}
   return m;
 }
 function apply(o,d,undo){
   const p=at(d),pos=o.position.clone(),q=o.quaternion.clone(),scale=o.scale.clone(),vis=o.visible,mat=o.material,
     col=o.isLight?o.color.clone():null,power=o.intensity,zoom=o.zoom,matrix=o.matrix.clone();
   undo.push(()=>{
     o.position.copy(pos);o.quaternion.copy(q);o.scale.copy(scale);o.visible=vis;o.matrix.copy(matrix);o.matrixWorldNeedsUpdate=true;
     if(mat)o.material=mat;if(col){o.color.copy(col);o.intensity=power}
     if(o.isCamera){o.zoom=zoom;o.updateProjectionMatrix()}
   });
   if(d.hidden)o.visible=false;
   let r=Math.PI/180;
   o.position.add(new T.Vector3(p.x,p.y,p.z));o.quaternion.multiply(new T.Quaternion().setFromEuler(new T.Euler(p.rx*r,p.ry*r,p.rz*r)));
   if(o.isCamera){o.zoom*=p.sx/100;o.updateProjectionMatrix()}
   else o.scale.multiply(new T.Vector3(p.sx/100,p.sy/100,p.sz/100));
   o.updateMatrix();
   if(col){if(d.tint)o.color.set(d.color);o.intensity*=p.power/100}
   if(mat&&(d.tint||d.surface||d.wire||p.opacity!==100))o.material=Array.isArray(mat)?mat.map((m,i)=>material(o,m,d,p,i)):material(o,mat,d,p,0);
 }
 function render(world,cam,draw,prefix,user=false){
   const edits=scene.spatial?.edits||{},inspect=tab==='space'&&!busy&&!playing&&!preparingFX;
   if(!inspect&&!Object.keys(edits).length)return draw();
   let undo=[],map=new Map(),view={map,user};
   function walk(o,id,parent='',name=''){
     let d=edits[id];
     if(d)apply(o,d,undo);
     if(inspect){
       let tag=o.geometry?.type||o.type;
       let title=name||o.name||names[tag]||names[o.type]||tag;
       entries.set(id,{o,id,parent,view,title,d});map.set(o,id);
     }
     o.children.forEach((v,i)=>walk(v,id+'.'+i,id));
   }
   try{
     if(user){
       for(let a of scene.spatial.adds)walk(custom.get(a.id).obj,a.id,'',types[a.type]);
       root.children.slice(0,3).forEach((o,i)=>walk(o,'studio.'+i));
     }else world.children.forEach((o,i)=>walk(o,prefix+'.'+i));
     if(!map.has(cam))walk(cam,prefix+'.cam','','Камер');
     const result=draw();
     if(inspect){
       view.cam=cam.clone(false);view.cam.matrixWorld.copy(cam.matrixWorld);view.cam.matrixWorldInverse.copy(cam.matrixWorldInverse);
       views.push(view);
     }
     return result;
   }finally{for(let f of undo.reverse())f()}
 }
 function renderTemplate(world,cam,draw){
   if(!T)return draw();
   return render(world,cam,draw,'t'+scene.id+'r'+pass++);
 }
 function overlay(w,h){
   if(!scene.spatial?.adds?.length)return;
   for(let a of scene.spatial.adds){let obj=custom.get(a.id)?.obj;if(!obj)return;if(!obj.parent)root.add(obj)}
   if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false);
   camera.aspect=w/h;camera.updateProjectionMatrix();
   render(root,camera,()=>renderer.render(root,camera),'studio',true);
   ctx.drawImage(renderer.domElement,0,0,w,h);
 }
 function hide(){if($('pivot3'))$('pivot3').hidden=true}
 function location3(v){
   const {w,h,x,y,r}=rectangle(),z=v.user?1:(scene.baseScale??100)/100;
   return {x:x+w*(.5+(v.user?0:(scene.baseX||0)/100)),y:y+h*(.5+(v.user?0:(scene.baseY||0)/100)),w:w*z,h:h*z,r};
 }
 function screenPoint(entry){
   let {o,view}=entry,q=new T.Vector3().setFromMatrixPosition(o.matrixWorld);
   if(o.geometry?.attributes?.position){if(!o.geometry.boundingSphere)o.geometry.computeBoundingSphere();if(o.geometry.boundingSphere)q.copy(o.geometry.boundingSphere.center).applyMatrix4(o.matrixWorld)}
   return q.project(view.cam);
 }
 function ui(force=false){
   hide();if(tab!=='space'||busy||playing||!scene||!$('sNode'))return;
   const ids=[...entries.keys()],pick=$('sNode');
   const stamp=ids.join('|')+$('sFilter').value;
   if(!entries.has(selectedId))selectedId=ids.find(k=>entries.get(k).o.isMesh)||ids[0]||'';
   if(stamp!==signature||force){
     signature=stamp;pick.replaceChildren();const filter=$('sFilter').value.toLowerCase();
     ids.forEach((id,i)=>{
       let e=entries.get(id),name=(e.d?.hidden?'○ ':'')+(i+1)+' · '+(e.d?.name||e.title);
       if(!filter||id===selectedId||name.toLowerCase().includes(filter))pick.add(new Option(' '.repeat(Math.min(6,id.split('.').length-1))+name,id));
     });
     $('sCount').textContent=ids.length+' биет';
     $('sEmpty').hidden=!!ids.length;$('sProps').hidden=!ids.length;
   }
   if(!selectedId)return;
   pick.value=selectedId;
   let e=entries.get(selectedId),d=e.d||read(),p=at(d);
   $('sParent').disabled=!e.parent;
   const extra=scene.spatial?.adds.find(a=>a.id===selectedId);
   $('sDuplicate').hidden=!extra;$('sCoat').hidden=!(e.o.material||e.o.isLight);
   $('s_sy').parentElement.hidden=$('s_sz').parentElement.hidden=!!e.o.isCamera;
   $('sDelete').textContent=extra?'Устгах':d.hidden?'Харуулах':'Нуух';
   $('sLight').hidden=!e.o.isLight;$('sMat').hidden=!e.o.material;
   $('sScale').hidden=e.o.isLight;$('sScaleTitle').textContent=e.o.isCamera?'Камерын томрол · X':'Хэмжээ · %';
   for(let k of [...nums,'name','tint','color','hidden','wire','smooth','surface']){
     let el=$('s_'+k);
     if(document.activeElement===el&&!force)continue;
     if(el.type==='checkbox')el.checked=d[k];
     else if(k==='color'&&!d.tint)el.value='#'+((e.o.color||e.o.material?.color)?.getHexString?.()||'8eafff');
     else el.value=nums.includes(k)?hundred(p[k]):d[k];
   }
   $('s_name').placeholder=e.title;
   $('sKeys').replaceChildren();
   for(let k of d.keys)$('sKeys').append(button(k.t+' с',()=>jump(timing().clips[pos].start+k.t)),button('×',()=>change(o=>{o.keys=o.keys.filter(v=>v.t!==k.t)})));
   if(e.o.isCamera||d.hidden)return;
   let pt=screenPoint(e),loc=location3(e.view);
   if(Math.abs(pt.z)<=1&&Math.abs(pt.x)<=1&&Math.abs(pt.y)<=1){
     Object.assign($('pivot3').style,{left:loc.x+pt.x*loc.w/2+'px',top:loc.y-pt.y*loc.h/2+'px'});$('pivot3').hidden=false;
   }
 }
 function edit(){return model().edits[selectedId]??=read()}
 function change(fn){if(!selectedId||!entries.has(selectedId)||scene!==scenes[pos])return;remember();fn(edit());signature='';update()}
 function click3(ev){
   if(tab!=='space'||busy||playing||!T)return;
   ev.stopImmediatePropagation();
   for(let view of views.slice().reverse()){
     const {r,x,y,w,h}=location3(view),px=2*(ev.clientX-r.left-x)/w,py=-2*(ev.clientY-r.top-y)/h;
     const ray=new T.Raycaster();ray.params.Points.threshold=.08;ray.params.Line.threshold=.05;
     ray.setFromCamera(new T.Vector2(px,py),view.cam);
     let hits=ray.intersectObjects([...view.map.keys()].filter(o=>o.isMesh||o.isSprite||o.isLine||o.isPoints),false);
     let hit=hits.find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible||entries.get(view.map.get(o))?.d?.hidden)return false;return true});
     if(!hit)continue;
     let id=view.map.get(hit.object);
     if(ev.shiftKey)id=entries.get(id).parent||id;
     selectedId=id;ui(true);
     let e=entries.get(id),p=at(e.d||read()),depth=hit.point.clone().project(view.cam).z,base=hit.point.clone();
     let inverse=e.o.parent?.matrixWorld.clone().invert(),dest;
     if(inverse)base.applyMatrix4(inverse);
     drag(ev,(dx,dy)=>{
       if(!dest){remember();let d=edit();dest=d.keys.length?frame(d,time):d}
       if(mode==='turn'||ev.altKey){dest.ry=p.ry+dx*.8;dest.rx=p.rx+dy*.8}
       else if(mode==='size'||ev.ctrlKey){for(let k of ['sx','sy','sz'])dest[k]=value(k,p[k]*Math.exp((dx-dy)*.007))}
       else{
         let v=new T.Vector3(px+dx*2/w,py-dy*2/h,depth).unproject(view.cam);if(inverse)v.applyMatrix4(inverse);v.sub(base);
         for(let k of ['x','y','z'])dest[k]=value(k,p[k]+v[k]);
       }
       transitionMemo=null;jump(clock);
     },()=>{if(dest)update()});return;
   }
 }
 async function add(type,src=null,name=''){
   let s=scenes[pos];if(!s||busy)return;
   if((s.spatial?.adds.length||0)>=48)return notice('48 хүртэл биет нэмнэ.');
   try{
     setup();
     const a={type,id:'u'+crypto.randomUUID().replaceAll('-','')};if(src)a.src=src;
     if(src&&new Blob([JSON.stringify(project()),src]).size>84500000)throw Error('Төсөл хэт том болсон байна.');
     let obj=await make(a);if(s!==scenes[pos]){release(obj);return}
     stop();remember();model(s).adds.push(a);
     custom.set(a.id,{...a,ready:Promise.resolve(obj),obj});
     model(s).edits[a.id]=read({name:name||types[type]+' '+model(s).adds.length,rx:type==='box'?20:0,ry:type==='box'?30:0});
     selectedId=a.id;signature='';transitionMemo=null;persist();reel();await jump(clock);selectedId=a.id;ui(true);
   }catch(e){report(e)}
 }
 function bind(){
   const input=k=>'<input type="number" id="s_'+k+'" min="'+spec[k][1]+'" max="'+spec[k][2]+'" step="'+spec[k][3]+'">';
   const group=prefix=>'<div class="triplet">'+['x','y','z'].map(k=>'<label>'+k.toUpperCase()+input(prefix+k)+'</label>').join('')+'</div>';
   $('spacePane').innerHTML=`
    <div class="headrow"><h2>3D орчин</h2><span class="tag6" id="sCount"></span></div>
    <div class="pair"><select id="sAdd"><option value="">+ Биет</option></select><button id="sOpen" class="minor">GLB оруулах</button><input hidden id="sFile" type="file" accept=".glb"></div>
    <p class="hint" id="sEmpty">Энэ кадрт тусдаа 3D биет алга. Биет нэмэх эсвэл 001 загварыг сонгоорой.</p>
    <div id="sProps">
     <div class="segments" id="sModes"><button data-mode="move" aria-pressed="true">Зөөх</button><button data-mode="turn">Эргүүлэх</button><button data-mode="size">Хэмжээ</button></div>
     <p class="hint">Биет дээр дарж чирнэ. Shift дарж бүлгийг сонгоно.</p>
     <input id="sFilter" placeholder="Биет хайх" aria-label="Биет хайх"><select id="sNode" aria-label="Сонгосон биет"></select>
     <div class="row"><button id="sParent">↑ Бүлэг</button><button id="sDuplicate">Хувилах</button><button id="sDelete">Нуух</button><button id="sReset">Сэргээх</button></div>
     <input id="s_name" maxlength="64" aria-label="Биетийн нэр">
     <button class="primary" id="sKey">◇ Хөдөлгөөний цэг нэмэх</button><div class="wrap6" id="sKeys"></div>
     <label class="check"><input type="checkbox" id="s_smooth">Зөөлөн хөдөлгөөн</label>
     <b>Байрлал</b>${group('')}<b>Эргэлт · °</b>${group('r')}
     <div id="sScale"><b id="sScaleTitle"></b>${group('s')}</div>
     <div id="sLight"><label>Гэрлийн хүч · %${input('power')}</label></div>
     <label class="check"><input id="s_hidden" type="checkbox">Нуух</label>
     <div class="pair" id="sCoat"><label class="check"><input id="s_tint" type="checkbox">Өнгө</label><input type="color" id="s_color"></div>
     <div id="sMat"><label>Тунгалаг бус байдал · %${input('opacity')}</label>
      <label class="check"><input type="checkbox" id="s_wire">Торон дүрслэл</label>
      <label class="check"><input type="checkbox" id="s_surface">Материалын тохиргоо</label>
      <div class="pair"><label>Металл · %${input('metal')}</label><label>Барзгар · %${input('rough')}</label></div></div>
    </div>`;
   for(let [type,name] of Object.entries(types))if(type!=='glb')$('sAdd').add(new Option(name,type));
   $('sAdd').onchange=e=>{const type=e.target.value;e.target.value='';if(type)add(type)};
   $('sFile').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;
     if(f.size>16e6)return notice('16 МБ хүртэлх GLB сонгоно уу.');
     try{await add('glb','data:model/gltf-binary;base64,'+(await fileData(f)).split(',')[1],f.name)}catch(e){report(e)}};
   $('sOpen').onclick=()=>$('sFile').click();
   $('spaceTab').onclick=()=>{stop();pane('space');jump(clock)};
   $('sFilter').oninput=()=>ui(true);$('sNode').onchange=e=>{selectedId=e.target.value;ui(true)};
   $('sParent').onclick=()=>{selectedId=entries.get(selectedId)?.parent||selectedId;ui(true)};
   $('sKey').onclick=()=>change(d=>frame(d,time));
   $('sDuplicate').onclick=async()=>{
     const a=scene.spatial?.adds.find(a=>a.id===selectedId);if(!a)return;
     const id=a.id,original=Object.entries(model().edits).filter(([k])=>k===id||k.startsWith(id+'.'));
     await add(a.type,a.src);if(!selectedId||selectedId===id)return;
     for(let [k,v] of original){let d=structuredClone(v);
       if(k===id){d.x+=.6;d.name=(d.name+' · 2').slice(0,64);for(let p of d.keys)p.x+=.6}
       model().edits[selectedId+k.slice(id.length)]=d;
     }
     update();
   };
   $('sReset').onclick=()=>change(d=>Object.assign(d,read()));
   $('sDelete').onclick=()=>change(d=>{
     if(model().adds.some(a=>a.id===selectedId)){
       scene.spatial.adds=scene.spatial.adds.filter(a=>a.id!==selectedId);
       for(let k of Object.keys(model().edits))if(k===selectedId||k.startsWith(selectedId+'.'))delete model().edits[k];
       selectedId='';
     }else d.hidden=!d.hidden;
   });
   for(let b of $('sModes').children)b.onclick=()=>{mode=b.dataset.mode;for(let a of $('sModes').children)a.ariaPressed=String(a===b)};
   for(let k of [...nums,'name','tint','color','hidden','wire','smooth','surface']){
     const el=$('s_'+k);let dirty=false;
     el.onblur=el.onchange=()=>{dirty=false;signature='';ui(true)};
     el.oninput=()=>{
       if(!selectedId||!entries.has(selectedId)||el.type==='number'&&!el.value)return;
       if(!dirty){remember();dirty=true}
       const d=edit();
       if(nums.includes(k)){let dest=d.keys.length?frame(d,time):d;dest[k]=value(k,el.value)}
       else d[k]=el.type==='checkbox'?el.checked:el.value;
       if(k==='color')d.tint=true;if(k==='rough'||k==='metal')d.surface=true;
       signature='';update();
     };
   }
   screenCanvas.addEventListener('pointerdown',click3,true);
 }
 function select(id){selectedId=id;signature='';ui(true)}
 return {select,parse,load,bind,begin,renderTemplate,overlay,prepare,ui,hide,split,retarget,add,at,keys:()=>[...entries.keys()],selected:()=>selectedId};
})();
