const Pro=(()=>{
 const main=document.querySelector('main');
 function layout(side){
   if(!side){
     main.classList.toggle('offL',innerWidth<670);main.classList.toggle('offR',innerWidth<970);
   }else{
     main.classList.toggle('off'+side);
     if(innerWidth<970&&!main.classList.contains('off'+side))main.classList.add('off'+(side==='L'?'R':'L'));
   }
   $('leftDock').ariaPressed=String(!main.classList.contains('offL'));
   $('rightDock').ariaPressed=String(!main.classList.contains('offR'));
   if(scenes.length){syncHandles();Space.ui()}
 }
 function bind(){
   layout();$('leftDock').onclick=()=>layout('L');$('rightDock').onclick=()=>layout('R');
   let band=()=>innerWidth<670?0:innerWidth<970?1:2,prev=band();
   window.addEventListener('resize',()=>{if(prev!==band()){prev=band();layout()}});
   new ResizeObserver(()=>{if(scenes.length){syncHandles();Space.ui()}}).observe($('stage'));
   $('renderOpts').hidden=!native;
 }
 return {bind,layout};
})();
