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
 const terms=b.dataset.quote;
 el('quote').textContent=terms;
 el('contact').href='mailto:apple.ssboroo@gmail.com?subject='+encodeURIComponent('RAINY EXPLAIN 6.0 · '+terms)
};
document.querySelector('.plans button').click();
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)play();
const LICENSE='https://license.rainy.studio';
const accountStatus=el('accountStatus'),googleLogin=el('googleLogin'),googleLogout=el('googleLogout');
function sessionToken(){return sessionStorage.getItem('rainy_session')||''}
function setSession(token){if(token)sessionStorage.setItem('rainy_session',token);else sessionStorage.removeItem('rainy_session')}
async function licenseApi(path,payload){
 const headers={'Content-Type':'application/json'};
 const token=sessionToken();
 if(token)headers.Authorization='Bearer '+token;
 const response=await fetch(LICENSE+path,{method:payload?'POST':'GET',headers,body:payload?JSON.stringify(payload):undefined});
 const data=await response.json().catch(()=>({}));
 if(!response.ok)throw new Error(data.detail||'Холбогдож чадсангүй');
 return data;
}
async function refreshAccount(){
 if(!accountStatus)return;
 try{
  const data=await licenseApi('/v6/account');
  accountStatus.textContent=data.email+(data.until?' · '+data.plan+' · '+data.until:' · Идэвхтэй лиценз алга');
  googleLogout.hidden=false;
 }catch(error){
  accountStatus.textContent='Нэвтрээгүй. Эхний 1 хоногийн туршилт нэвтрэх шаардлагагүй.';
  googleLogout.hidden=true;
 }
}
if(googleLogin){
 const params=new URLSearchParams(location.search);
 const handoff=params.get('handoff');
 googleLogin.onclick=()=>{location.href=LICENSE+'/auth/google?return_to='+encodeURIComponent(location.origin+location.pathname)};
 googleLogout.onclick=async()=>{try{await licenseApi('/auth/logout',{})}catch(error){}setSession('');refreshAccount()};
 for(const button of document.querySelectorAll('[data-buy]'))button.onclick=async()=>{
  try{
   const plans=await licenseApi('/v6/plans');
   const months=+button.dataset.buy;
   const claim=[...crypto.getRandomValues(new Uint8Array(32))].map(x=>x.toString(16).padStart(2,'0')).join('');
   const started=await licenseApi('/v6/start',{claim,device:el('accountDevice').value.trim(),months,amount:plans.prices[months]});
   location.href=started.url;
  }catch(error){accountStatus.textContent=error.message}
 };
 (async()=>{
  if(handoff){
   try{
    const data=await licenseApi('/auth/handoff',{code:handoff});
    setSession(data.token);
    history.replaceState({},'',location.pathname+location.hash);
   }catch(error){accountStatus.textContent=error.message}
  }
  refreshAccount();
 })();
}
