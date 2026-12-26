'use strict';

const $ = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];

// Keep the mobile menu and highlighted section in sync with keyboard and scroll navigation.
const header = $('header');
const menu = $('#menu');
const links = all('#links a');
const sections = links.map(link => $(link.hash));
function toggleMenu(open) {
  header.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', open);
}
menu.addEventListener('click', () => toggleMenu(!header.classList.contains('open')));
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) toggleMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && header.classList.contains('open')) {
    toggleMenu(false);
    menu.focus();
  }
});
header.addEventListener('focusout', event => {
  if (!header.contains(event.relatedTarget)) toggleMenu(false);
});
function updateHeader() {
  header.classList.toggle('solid', scrollY > 24);
  const current = sections.findLastIndex(s => s.getBoundingClientRect().top < innerHeight * .42);
  links.forEach((link, i) => {
    if (i === current) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}
window.addEventListener('scroll', updateHeader, {passive: true});
window.addEventListener('resize', updateHeader);
updateHeader();

// Native dialogs restore focus and handle the Escape key.
for (const modal of all('dialog')) {
  $('[data-close]', modal).onclick = () => modal.close();
  modal.addEventListener('click', event => {
    if (event.target !== modal) return;
    const rect = modal.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) modal.close();
  });
}
$('#editor').onclick = () => {
  const image = $('#lightbox img');
  image.src = image.dataset.src;
  $('#lightbox').showModal();
};

const cinema = $('#cinema');
const player = $('#player');
const failure = $('#video-error');
const clips = all('.gallery button').map(button => ({
  id: button.dataset.clip, title: $('b', button).textContent
}));
for (const clip of clips) {
  const choice = document.createElement('button');
  choice.dataset.clip = clip.id;
  choice.textContent = clip.title;
  $('#choices').append(choice);
}
function playClip(id) {
  const clip = clips.find(item => item.id === id);
  $('#film-title').textContent = clip.title;
  player.setAttribute('aria-label', clip.title);
  failure.hidden = true;
  $('#video-error a').href = id + '.mp4';
  all('#choices button').forEach(button => {
    button.setAttribute('aria-pressed', button.dataset.clip === id);
  });
  if (!cinema.open) cinema.showModal();
  player.poster = 'site/' + id + '.jpg';
  player.src = id + '.mp4';
  player.play().catch(() => {
    // The native play control stays available if the browser restricts playback.
    if (player.error && cinema.open) failure.hidden = false;
  });
}
for (const button of all('[data-clip]')) button.onclick = () => playClip(button.dataset.clip);
player.onerror = () => { if (cinema.open) failure.hidden = false; };
cinema.onclose = () => {
  player.pause();
  player.removeAttribute('src');
  player.load();
};

// Build a draft locally. No requests go to the licensing or payment service.
const email = $('#email').textContent.trim();
const order = $('#order');
const notice = $('#notice');
$('.address span').textContent = email;
function compose(plan) {
  let subject = 'Rainy Explain программын тухай';
  let body = 'Сайн байна уу? Rainy Explain программын талаар тодруулах зүйл байна.\n\n';
  $('#summary').hidden = !plan;
  $('#order-title').textContent = plan ? 'Лицензийн хүсэлт' : 'Холбоо барих';
  $('#explain').textContent = 'Программ, лиценз эсвэл суулгалтын талаар асуух зүйлээ бидэнд имэйлээр илгээгээрэй.';
  if (plan) {
    const period = $('h3', plan).textContent;
    const total = $('strong', plan).textContent;
    const term = plan.dataset.months === '12' ? '1 жилийн' : period + 'ын';
    $('#summary span').textContent = period + ' · 1 компьютер';
    $('#summary b').textContent = total;
    subject = 'Rainy Explain 6.0 · ' + term + ' лицензийн хүсэлт';
    body = 'Сайн байна уу? Rainy Explain 6.0 программын ' + term +
      ' лицензийг нэг компьютерт авах хүсэлтэй байна.\n\nБагц — ' + period +
      '\nНийт үнэ — ' + total + '\n\nБорлуулалт нээгдэхэд надад суулгах болон төлбөр төлөх заавар илгээнэ үү. Баярлалаа.';
    $('#explain').textContent = 'Сонгосон багцын мэдээлэлтэй имэйлийг нээгээд илгээгээрэй. Борлуулалт нээгдэхэд лиценз авах зааврыг танд имэйлээр хүргэнэ.';
  }
  const encodedSubject = encodeURIComponent(subject);
  const encodedBody = encodeURIComponent(body.replaceAll('\n', '\r\n'));
  $('#compose').href = 'mailto:' + email + '?subject=' + encodedSubject + '&body=' + encodedBody;
  $('#gmail').href = 'https://mail.google.com/mail/?view=cm&fs=1&to=' + encodeURIComponent(email) +
    '&su=' + encodedSubject + '&body=' + encodedBody;
  notice.textContent = '';
  order.showModal();
}
for (const button of all('[data-contact]')) button.onclick = () => compose();
$('#copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(email);
    notice.textContent = 'Имэйл хаягийг хууллаа.';
  } catch {
    const range = document.createRange();
    range.selectNodeContents($('.address span'));
    getSelection().removeAllRanges();
    getSelection().addRange(range);
    notice.textContent = 'Сонгосон хаягийг хуулна уу.';
  }
};

// The seasonal backgrounds only change on request. Particles and falling water
// run independently of the images, stopping when out of view or in a dialog.
const scene = $('#landscape');
const views = all('.view');
const scenery = all('#landscape img');
const motion = $('#motion');
const canvas = $('#sky');
const ctx = canvas.getContext('2d');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let animate = !reduced.matches;
let season = 0;
let frame = 0;
let visible = true;
let last = 0, clock = 0, width, height, scale, ox, oy;
const motes = Array.from({length: 118}, () => ({
  x: Math.random(), y: Math.random(), z: Math.random(), phase: Math.random() * Math.PI * 2
}));
function measure() {
  width = scene.clientWidth;
  height = scene.clientHeight;
  const ratio = Math.min(devicePixelRatio || 1, 1.5);
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  const pos = getComputedStyle(scenery[0]).objectPosition.split(' ').map(parseFloat);
  scale = Math.max(width / 1672, height / 941);
  ox = (width - scale * 1672) * pos[0] / 100;
  oy = (height - scale * 941) * pos[1] / 100;
}
function draw(now) {
  frame = requestAnimationFrame(draw);
  if (now - last < 32) return;
  clock += Math.min(65, now - last) / 1000;
  last = now;
  ctx.clearRect(0, 0, width, height);
  const snow = season === 2;
  const count = snow ? motes.length : 64;
  for (let i = 0; i < count; i++) {
    const p = motes[i];
    const drift = clock * (.35 + p.z * .65);
    const x = (p.x * width + 14 * drift + 16 * Math.cos(drift + p.phase)) % width;
    const y = ((p.y * height + (snow ? 43 : -10) * drift) % height + height) % height;
    const alpha = .34 + .29 * Math.sin(clock * 1.3 + p.phase);
    ctx.globalAlpha = alpha * (snow ? 1 : .8);
    ctx.fillStyle = snow ? '#d8efff' : season === 1 || i % 3 ? '#ffdf9c' : '#84ffee';
    ctx.beginPath();
    ctx.arc(x, y, .45 + p.z * (snow ? 1.85 : 1.15), 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.save();
  ctx.translate(ox, oy);
  ctx.scale(scale, scale);
  ctx.lineWidth = 1.7;
  ctx.strokeStyle = '#d6ffff';
  for (let i = 0; i < 36; i++) {
    const p = motes[i];
    const f = (clock * (.55 + .45 * p.z) + p.phase) % 1;
    const t = .35 * f + .65 * f * f;
    const x = 1158 + p.x * 48 - 34 * (1 - Math.exp(-t * 5));
    const y = 647 + 180 * t;
    ctx.globalAlpha = .38 * Math.sin(f * Math.PI);
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x - 3 * (1 - t), y + 3 + 11 * t);
    ctx.stroke();
  }
  ctx.restore();
}
function syncMotion() {
  cancelAnimationFrame(frame);
  const label = animate ? 'Хөдөлгөөнийг зогсоох' : 'Хөдөлгөөнийг эхлүүлэх';
  motion.setAttribute('aria-label', label);
  motion.title = label;
  $('use', motion).setAttribute('href', animate ? '#i-pause' : '#i-play');
  const run = animate && visible && !document.hidden && !$('dialog[open]');
  $('.hero').classList.toggle('paused', !run);
  if (run) frame = requestAnimationFrame(draw);
}
views.forEach((view, i) => {
  view.onclick = () => {
    season = i;
    views.forEach((item, index) => {
      item.setAttribute('aria-pressed', i === index);
      scenery[index].classList.toggle('shown', i === index);
    });
    if (!animate) ctx.clearRect(0, 0, width, height);
  };
});
motion.onclick = () => { animate = !animate; syncMotion(); };
reduced.addEventListener('change', () => { animate = !reduced.matches; syncMotion(); });
document.addEventListener('visibilitychange', syncMotion);
new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; syncMotion(); }).observe(scene);
new ResizeObserver(measure).observe(scene);
const dialogs = new MutationObserver(syncMotion);
for (const dialog of all('dialog')) dialogs.observe(dialog, {attributes:true, attributeFilter:['open']});
measure();
syncMotion();

const LICENSE = 'https://license.rainy.studio';
const accountStatus = $('#accountStatus');
const googleLogin = $('#googleLogin');
const googleLogout = $('#googleLogout');
function sessionToken() { return sessionStorage.getItem('rainy_session') || ''; }
function setSession(token) { if (token) sessionStorage.setItem('rainy_session', token); else sessionStorage.removeItem('rainy_session'); }
async function licenseApi(path, payload) {
  const headers = {'Content-Type': 'application/json'};
  const token = sessionToken();
  if (token) headers.Authorization = 'Bearer ' + token;
  const response = await fetch(LICENSE + path, {method: payload ? 'POST' : 'GET', headers, body: payload ? JSON.stringify(payload) : undefined});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Холбогдож чадсангүй');
  return data;
}
async function refreshAccount() {
  if (!accountStatus) return;
  try {
    const data = await licenseApi('/v6/account');
    accountStatus.textContent = data.email + (data.until ? ' · ' + data.plan + ' · ' + data.until : ' · Идэвхтэй лиценз алга');
    googleLogout.hidden = false;
  } catch (error) {
    accountStatus.textContent = 'Нэвтрээгүй. Эхний 1 хоногийн туршилт нэвтрэх шаардлагагүй.';
    googleLogout.hidden = true;
  }
}
async function buyPlan(months) {
  try {
    if (!sessionToken()) {
      location.href = LICENSE + '/auth/google?return_to=' + encodeURIComponent(location.origin + location.pathname + '#account');
      return;
    }
    const plans = await licenseApi('/v6/plans');
    const claim = [...crypto.getRandomValues(new Uint8Array(32))].map(x => x.toString(16).padStart(2, '0')).join('');
    const started = await licenseApi('/v6/start', {claim, device: ($('#accountDevice').value || '').trim(), months, amount: plans.prices[months]});
    location.href = started.url;
  } catch (error) {
    accountStatus.textContent = error.message;
    $('#account').scrollIntoView({block: 'center'});
  }
}
for (const plan of all('[data-months]')) $('button', plan).onclick = () => buyPlan(+plan.dataset.months);
if (googleLogin) {
  const params = new URLSearchParams(location.search);
  const handoff = params.get('handoff');
  googleLogin.onclick = () => { location.href = LICENSE + '/auth/google?return_to=' + encodeURIComponent(location.origin + location.pathname); };
  googleLogout.onclick = async () => { try { await licenseApi('/auth/logout', {}); } catch (error) {} setSession(''); refreshAccount(); };
  (async () => {
    if (handoff) {
      try {
        const data = await licenseApi('/auth/handoff', {code: handoff});
        setSession(data.token);
        history.replaceState({}, '', location.pathname + location.hash);
      } catch (error) { accountStatus.textContent = error.message; }
    }
    refreshAccount();
  })();
}
