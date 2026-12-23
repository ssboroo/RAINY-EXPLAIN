const el=id=>document.getElementById(id),v=el('player');
function play(){v.play().catch(()=>{el('toggle').textContent='▶'})}
function mute(m){v.muted=m;el('sound').textContent=m?'Дуу нээх':'Хаах'}
v.onplay=v.onpause=()=>{el('toggle').textContent=v.paused?'▶':'Ⅱ';el('toggle').ariaLabel=v.paused?'Тоглуулах':'Түр зогсоох'};
el('toggle').onclick=()=>v.paused?play():v.pause();
el('sound').onclick=()=>{mute(!v.muted);if(!v.muted)play()};
el('full').onclick=()=>{v.controls=true;if(v.requestFullscreen)v.requestFullscreen().catch(()=>v.controls=false);else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen()};
document.onfullscreenchange=()=>v.controls=!!document.fullscreenElement;
el('watch').onclick=()=>{mute(false);v.currentTime=0;play();el('demo').scrollIntoView({block:'center'})};
v.ontimeupdate=()=>{el('time').textContent='0:'+String(Math.floor(v.currentTime)).padStart(2,'0');el('seek').value=v.duration?1000*v.currentTime/v.duration:0};
el('seek').oninput=e=>{if(v.duration)v.currentTime=v.duration*e.target.value/1000};
for(const b of document.querySelectorAll('#clips button'))b.onclick=()=>{
 document.querySelectorAll('#clips button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 v.src=b.dataset.src+'.mp4';el('file').textContent=b.textContent+'.mp4';play()
};
for(const b of document.querySelectorAll('.plans button'))b.onclick=()=>{
 document.querySelectorAll('.plans button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 const terms=b.dataset.term+' сарын эрх · '+b.querySelector('strong').textContent;
 el('quote').textContent=terms;
 el('contact').href='mailto:apple.ssboroo@gmail.com?subject='+encodeURIComponent('RAINY EXPLAIN 6.0 · '+terms)
};
document.querySelector('.plans button').click();
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)play();
