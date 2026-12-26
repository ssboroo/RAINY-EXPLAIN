(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const order = el('order');
  const message = el('checkout-message');
  const form = el('payform');
  const key = 'rainy:web-order:6';
  const plans = [...document.querySelectorAll('[data-months]')].map(card => ({
    button: card.querySelector('button'),
    months: Number(card.dataset.months),
    name: card.querySelector('h3').textContent,
    label: card.querySelector('strong').textContent,
    amount: Number(card.querySelector('strong').textContent.replace(/[^0-9]/g,''))
  }));
  let selected;
  let current;
  let quote;
  let busy = false;
  let checkTimer;
  let generation = 0;

  for (const button of document.querySelectorAll('[data-contact]')) {
    button.onclick = () => {
      if (order.open) order.close();
      el('notice').textContent = '';
      el('support').showModal();
    };
  }
  el('copy').onclick = async () => {
    const address = document.querySelector('.address a');
    try {
      await navigator.clipboard.writeText(address.textContent);
      el('notice').textContent = 'Имэйлийг хууллаа.';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(address);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      el('notice').textContent = 'Сонгосон хаягийг хуулна уу.';
    }
  };
  document.querySelector('[data-trial]').onclick = () => el('trial').showModal();

  const origin = document.querySelector('meta[name="rainy-billing"]').content.trim();
  const offline = 'Сайтын төлбөр одоогоор нээгдээгүй. Лиценз авах талаар бидэнтэй холбогдоорой.';
  function checkoutURL(value) {
    return typeof value === 'string' && /^https:\/\/pay\.wire\.mn\/[a-zA-Z0-9_./?&=%-]+$/.test(value);
  }
  async function api(method, payload) {
    // Empty configuration means the site operator has not connected billing.
    if (origin !== 'self' && !/^https:\/\/[a-z0-9.-]+(?::\d+)?$/.test(origin)) throw Error(offline);
    const controller = new AbortController();
    const id = setTimeout(() => controller.abort(), 30000);
    try {
      const response = await fetch((origin === 'self' ? '' : origin) + '/api/checkout/' + method, {
        method: payload ? 'POST' : 'GET',
        ...(payload && {headers:{'Content-Type':'application/json'},body: JSON.stringify(payload)}),
        signal: controller.signal, referrerPolicy:'no-referrer', credentials:'omit', redirect:'error', cache:'no-store'
      });
      if (!response.ok) throw Object.assign(Error('order'),{status:response.status});
      return await response.json();
    } finally { clearTimeout(id); }
  }
  function remember(value) {
    sessionStorage.setItem(key, JSON.stringify(value));
    current = value;
  }
  try {
    const saved = JSON.parse(sessionStorage.getItem(key));
    if (saved && /^[a-f0-9]{64}$/.test(saved.claim) && plans.some(p => p.months === saved.months)
        && (!saved.url || checkoutURL(saved.url))) current = saved;
  } catch { /* Unavailable storage is checked again before starting payment. */ }

  function availability() {
    const line = el('availability');
    line.textContent = quote?.available && plans.every(p => quote.prices?.[p.months] === p.amount) ? 'Төлбөр баталгаажиж, админ зөвшөөрөхөд программ дахь эрх идэвхжинэ. Сайтаас авахад түлхүүрийг имэйлээр хүргэнэ.' : offline;
    if (current) {
      const restore = document.createElement('button');
      restore.textContent = 'Өмнөх захиалгыг шалгах';
      restore.onclick = () => show(plans.find(p => p.months === current.months));
      line.append(' ',restore);
    }
  }
  function summary() {
    el('summary').querySelector('span').textContent = selected.name + ' · 1 компьютер';
    el('summary').querySelector('b').textContent = selected.label;
    el('period').textContent = selected.months === 12 ? '1 жилийн' : selected.name + 'ын';
    el('pay').textContent = 'Wire.mn-ээр төлөх · ' + selected.label;
  }
  function method(web) {
    clearTimeout(checkTimer);
    generation++;
    el('online-panel').hidden = !web;
    el('inapp-panel').hidden = web;
    el('inapp').setAttribute('aria-pressed',String(!web));
    el('online').setAttribute('aria-pressed',String(web));
    if (!web) return;
    message.textContent = '';
    form.hidden = Boolean(current);
    for (const id of ['check','reopen','finish']) el(id).hidden = true;
    if (current) {
      selected = plans.find(p => p.months === current.months);
      summary();
      check();
    } else {
      el('pay').disabled = true;
      message.textContent = 'Үнэ шалгаж байна…';
      const n = generation;
      api('plans').then(data => {
        if (n !== generation) return;
        quote = data;
        availability();
        if (!data.available) message.textContent = offline;
        else if (data.prices?.[selected.months] !== selected.amount) message.textContent = 'Үнэ өөрчлөгдсөн байна. Төлбөр хийхээс өмнө бидэнтэй холбогдоорой.';
        else { el('pay').disabled = false; message.textContent = ''; }
      }).catch(() => { if (n === generation) message.textContent = offline; });
    }
  }

  function show(plan) {
    if (busy) return;
    selected = plan;
    summary();
    method(Boolean(current));
    order.showModal();
  }
  for (const plan of plans) plan.button.onclick = () => show(plan);
  el('inapp').onclick = () => { if(!busy) method(false); };
  el('online').onclick = () => { if(!busy) method(true); };
  order.onclose = () => { clearTimeout(checkTimer); generation++; };
  function generateClaim() {
    return Array.from(crypto.getRandomValues(new Uint8Array(32)), b => b.toString(16).padStart(2,'0')).join('');
  }
  form.onsubmit = async event => {
    event.preventDefault();
    if (busy || current || el('pay').disabled) return;
    const device = el('device').value.trim().toUpperCase();
    if (!/^PC6-[A-Z2-7]{26}-[A-F0-9]{6}$/.test(device)) {
      message.textContent = 'Программаас PC6 кодыг бүтнээр нь хуулна уу.';
      el('device').focus();
      return;
    }
    const pending = {claim:generateClaim(),months:selected.months};
    try { remember(pending); }
    catch { message.textContent = 'Захиалгаа хадгалахын тулд хөтчийн хадгалах тохиргоог зөвшөөрнө үү.'; return; }
    busy = true;
    el('pay').disabled = true;
    message.textContent = 'Нэхэмжлэл үүсгэж байна…';
    try {
      const result = await api('start',{...pending,email:el('buyer').value.trim(),device,amount:selected.amount});
      if (!checkoutURL(result.url)) throw Error('Untrusted checkout URL');
      remember({...pending,url:result.url});
      form.reset();
      availability();
      if (order.open) {
        form.hidden = true;
        message.textContent = 'Wire.mn дээр төлсний дараа энэ цонхонд буцаж төлөвөө шалгана уу.';
        el('reopen').href = current.url;
        el('reopen').hidden = false;
        el('check').hidden = false;
        // Keep the original tab and order claim intact, even if pop-ups are blocked.
        window.open(current.url,'_blank','noopener,noreferrer');
        checkTimer = setTimeout(check,6500);
      }
    } catch (e) {
      if ([400,409,422,429,503].includes(e.status)) {
        current = null;
        sessionStorage.removeItem(key);
        el('pay').disabled = false;
        message.textContent = ({400:'Компьютерийн код болон имэйлээ шалгана уу.',409:'Үнэ эсвэл захиалгын мэдээлэл зөрлөө.',422:'Оруулсан мэдээллээ шалгана уу.',429:'Түр хүлээгээд дахин оролдоорой.',503:offline})[e.status];
      } else {
        form.hidden = true;
        message.textContent = 'Холболт тасарлаа. Давхар төлбөр хийхээс өмнө төлөвөө шалгана уу.';
        el('check').hidden = false;
      }
    } finally { busy = false; availability(); }
  };
  async function check() {
    clearTimeout(checkTimer);
    if (!current || !order.open || el('online-panel').hidden) return;
    const n = generation;
    const data = current;
    el('check').hidden = false;
    el('check').disabled = true;
    let retry = false;
    try {
      const result = await api('status',{claim:data.claim});
      if (n !== generation || current !== data) return;
      const states = {
        pending:'Wire.mn төлбөр хүлээж байна. Төлсөн бол дахин төлөх шаардлагагүй.',
        paid:'Төлбөр баталгаажлаа. Админ зөвшөөрсний дараа түлхүүрийг илгээнэ.',
        sending:'Лиценз бэлэн боллоо. Имэйлээр илгээж байна.',
        sent:'Лицензийн түлхүүрийг имэйлээр илгээлээ. Ирсэн имэйл болон спам хавтсаа шалгаарай.',
        canceled:'Нэхэмжлэл цуцлагдсан байна.'
      };
      const pending = result.state === 'pending';
      retry = ['pending','paid','sending'].includes(result.state);
      if (!Object.hasOwn(states,result.state)) throw Error('Unknown status');
      message.textContent = states[result.state] + ' Захиалгын дугаар ' + result.reference;
      el('reopen').hidden = !pending || !data.url;
      if (data.url) el('reopen').href = data.url;
      el('check').hidden = !retry;
      el('finish').hidden = retry && !pending;
      el('finish').textContent = pending ? 'Төлөөгүй захиалгыг солих' : 'Захиалгыг хаах';
    } catch (error) {
      if (n !== generation) return;
      message.textContent = 'Захиалгыг шалгаж чадсангүй. Төлсөн бол дахин төлөлгүй бидэнтэй холбогдоорой.';
      el('finish').hidden = Boolean(data.url);
      el('finish').textContent = 'Төлөөгүй захиалгыг солих';
    } finally {
      el('check').disabled = false;
      if (retry && generation === n && order.open) checkTimer = setTimeout(check,10000);
    }
  }
  el('check').onclick = check;
  el('finish').onclick = () => {
    if (el('check').hidden || confirm('Хэрэв төлбөр төлөөгүй бол өөр захиалга үүсгэж болно. Үргэлжлүүлэх үү?')) {
      sessionStorage.removeItem(key);
      current = null;
      availability();
      order.close();
    }
  };
  availability();
  if (origin) api('plans').then(data => {quote=data;availability();}).catch(availability);
})();
