// Retrieve individual beats from the 133 Mongolian scripts. The source script is never copied into the user's narration.
let manual=false,picks=[],indexMN;
const normalized=t=>cleanWords(t).join(' ');
const exceptions=[
 [85,/хар нүх/],[96,/(?:гар[аи]г|нарны аймаг|нарыг тойр)/],[56,/нийлмэл хүү|хүүгийн хүү/],
 [54,/далай.{0,25}(кабел|интерн|зурвас|сүлжээ)|зурвас.{0,16}далай|шилэн кабел/],
 [133,/хиймэл дагуул/],[9,/үнийн багц|багцын үнэ/],[10,/орлог.{0,14}өс/],
 [111,/цусны эргэ/],[3,/гар утасны (апп|программ)/],[25,/хэлний загвар/],
 [101,/цахилгаан хөдөлгүүр/],[63,/хуримтлал|хуримтлуул/],[37,/дотоод.{0,12}(ai|хиймэл оюун)/],
 [90,/тархи.{0,12}(дохио|нейрон)/],[59,/инфляц/],[22,/хиймэл оюун ухаан/]
];
function roots(t){
  return new Set(terms(normalized(t)).map(w=>w.replace(/(уудын|үүдийн|аараа|ээрээ|ийг|ыг|ийн|аас|ээс|ээсээ|оос|өөс|ууд|үүд|аар|ээр|оор|өөр|тай|тэй|той|анд|энд|ны|ний|ын|даа|дээ)$/u,'')).filter(w=>w.length>=3||w==='ai'));
}
function rankParts(t){
  if(!indexMN){
    let df=new Map();
    let rows=data.catalog.map(r=>{
      const key=roots(r.title+' '+r.tags),beats=sentences(r.text).map(roots);
      for(let w of new Set([...key,...beats.flatMap(x=>[...x])]))df.set(w,1+(df.get(w)||0));
      return {r,key,beats,title:normalized(r.title)};
    });indexMN={rows,df};
  }
  const {rows,df}=indexMN,words=roots(t),v=normalized(t),pred=classify(t);
  const rule=exceptions.find(([,re])=>re.test(v))?.[0];
  function score(set){
    let total=0;
    for(let w of words){
      if(set.has(w))total+=Math.log(136/(1+df.get(w)));
      else if(w.length>=5&&[...set].some(k=>k.length>=5&&(k.startsWith(w)||w.startsWith(k))))total+=2.15;
    }return total;
  }
  return rows.map(({r,key,beats,title})=>{
    const b=beats.map(score),m=Math.max(...b),a=score(key),literal=v===title&&v;
    const weight=(literal?1000:rule===r.i?100:0)+a*1.6+m+(pred===r?2.8:0);
    return {r,weight,beat:m>0?b.indexOf(m):-1,ok:!!(literal||rule===r.i||a>=4&&pred===r||m+a>=6.8)};
  }).sort((a,b)=>b.weight-a.weight);
}
function segment(hit,t,step=0,n=1){
  let {r,beat}=hit;
  const v=normalized(t);
  if(r.i===54){
    if(/өсгөгч|давтагч/.test(v))return [.5,.66];
    if(/дагуул/.test(v))return [.67,.83];
    if(/эрги|эрэг|хүлээн авагч/.test(v))return [.835,1];
    if(/кабел|гэрл|импульс/.test(v))return [.17,.50];
  }
  if(!hit.ok||beat<0)return [step/n,(step+1)/n];
  return [beat/4,(beat+1)/4];
}
function scripted(text,hit,i=0,n=1){
  const s=item(text,'template',shortTitle(text)||' ',Math.max(3,Math.ceil(text.length/12)),hit.r.i);
  return Object.assign(s,{part:segment(hit,text,i,n),custom:true,hideLabels:true,transition:'fade',autoTitle:true,layers:[]});
}
function planText(t,selection=manual?picks:[]){
  t=t.trim();
  if(!t)throw Error('Эхлээд видеоныхоо эхийг оруулна уу.');
  if(manual&&!selection.length)throw Error('Загвар дээрх ＋ тэмдгээр дор хаяж нэг загвар сонгоно уу.');
  // One line per selected template when the author has explicitly aligned lines.
  const lines=t.split(/\n+/).map(s=>s.trim()).filter(Boolean);
  let parts=selection.length===lines.length&&lines.every(x=>x.length<=650)&&selection.length>1?lines:chunks(t,175);
  while(parts.length<selection.length){
    let idx=parts.reduce((a,s,i)=>/\s/.test(s)&&(a<0||s.length>parts[a].length)?i:a,-1);
    if(idx<0){parts.push('');continue}
    let s=parts[idx],cut=s.lastIndexOf(' ',s.length/2);
    if(cut<1)cut=s.search(/\s/);
    parts.splice(idx,1,s.slice(0,cut).trim(),s.slice(cut).trim());
  }
  if(parts.length>limit){
    let joined=[];
    for(let i=0;i<limit;i++){
      let s=parts.slice(Math.floor(i*parts.length/limit),Math.floor((i+1)*parts.length/limit)).join(' ');
      if(s.length>650)throw Error('Эхээ 40 хүртэлх богино хэсэгт хуваана уу.');
      joined.push(s);
    }parts=joined;
  }
  let fallback=0,last;
  let rows=parts.map((text,i)=>{
    let scores=rankParts(text),hit=scores.find(x=>x.ok);
    if(selection.length){
      const j=Math.floor(i*selection.length/parts.length),start=Math.ceil(j*parts.length/selection.length),end=Math.ceil((j+1)*parts.length/selection.length);
      return scripted(text,scores.find(x=>x.r.i===selection[j]),i-start,end-start);
    }
    if(last?.i===54&&/сүлжээ|эрги|доxио|дохио|кабел|зурвас/i.test(text)&&(!hit||hit.weight<100))hit={...scores.find(x=>x.r.i===54),ok:true};
    if(!hit){
      fallback++;
      hit=scores.find(x=>x.r.i===(i%2?128:11));
    }
    last=hit.r;
    return scripted(text,hit,i%4,4);
  });
  return {desc:selection.length?'Сонгосон загвараар':('AI сонголт'+(fallback?' · Хөдөлгөөнт бичвэр '+fallback:'')),rows};
}
function setPicks(){
  $('auto').setAttribute('aria-pressed',!manual);$('manual').setAttribute('aria-pressed',manual);
  $('picks').hidden=!manual;$('clearPicks').hidden=!manual||!picks.length;
  $('picks').replaceChildren();
  for(const id of picks){
    let b=document.createElement('button');b.textContent='#'+id+' ×';b.title=data.catalog[id-1].title;
    b.onclick=()=>selectPick(id);$('picks').append(b);
  }
  for(let b of document.querySelectorAll('[data-pick]')){
    const at=picks.indexOf(+b.dataset.pick);
    b.classList.toggle('chosen',at>=0&&manual);b.textContent=at<0||!manual?'＋':String(at+1);
  }
}
function selectPick(id){
  if(!manual)picks=[];
  manual=true;
  if(picks.includes(id))picks=picks.filter(k=>k!==id);
  else if(picks.length<limit)picks.push(id);
  setPicks();$('picks').scrollLeft=$('picks').scrollWidth;persist();
}
