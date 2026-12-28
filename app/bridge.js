// One-file visual composition for Code Video Lab. The snapshot is taken before editor state changes.
const rawLayout=typeof document.documentElement?.outerHTML==='string'&&!$('embeddedFilm')?'<!doctype html>'+document.documentElement.outerHTML:'';
function exportPlayer(){
 if(!rawLayout||Object.values(film.pool).some(m=>m.file))return notice('Компьютер дээрх медиа ашигласан бол MP4 хэлбэрээр хадгална уу.');
 const snap=project(),p=timing();
 const [w,h]=dimensions();
 const payload=JSON.stringify({snap,times:voiceTimes,meta:{width:w,height:h,duration:p.duration,fps:30}}).replaceAll('<','\\u003c');
 const tag='<script id="embeddedFilm" type="application/json">'+payload+'</script>';
 const sheet='<style>body{display:block!important;background:#060815;min-height:0!important;overflow:hidden}header,footer,aside,#panel,.controls,.foot,.bar,#handles,#filmHandles,#safe{display:none!important}main,article,#stage,#screen{position:fixed!important;inset:0!important;height:100vh!important;width:100vw!important;display:block!important;max-width:none!important;max-height:none!important;padding:0!important;margin:0!important;border:0!important;border-radius:0!important;object-fit:contain!important}</style>';
 download(rawLayout.replace('</head>',()=>sheet+'</head>').replace('<body>',()=>'<body>'+tag),'Rainy-Composition.html','text/html');
 notice('Дуугүй дүрслэл бэлэн. Хөтөч дээр дарж тоглуулна.');
}
async function bootPlayer(){
 const {snap,times,meta}=JSON.parse($('embeddedFilm').textContent);
 window.VIDEO=meta;
 for(const f of Craft)if(f.group==='trans')$('transition').add(new Option(f.mn,f.id));
 scenes=fromData(snap);aspect=snap.aspect;film=parseFilm(snap.film);media=usedMedia(scenes,null,snap.media);
 fields(readFields(snap.options,options),options);$('captions').checked=snap.captions;voiceTimes=times;busy=true;
 const p=timing();
 let ticket=0;
 window.renderAt=async t=>{ticket++;await paint(bound(t,0,p.duration-1/30),p)};
 await window.renderAt(0);status('');window.__ready=true;
 async function playPlayer(){
  if(playing){ticket++;playing=false;return}
  if(clock>=p.duration-.04)clock=0;
  playing=true;
  const start=performance.now()-clock*1000,id=++ticket;
  async function frame(){
   if(id!==ticket)return;
   const t=(performance.now()-start)/1000;
   await paint(Math.min(t,p.duration-1/30),p);
   if(t<p.duration)requestAnimationFrame(frame);else playing=false;
  }
  await frame();
 }
 screenCanvas.onclick=playPlayer;
 window.addEventListener('keydown',e=>{if(e.code==='Space'){e.preventDefault();playPlayer()}});
}
