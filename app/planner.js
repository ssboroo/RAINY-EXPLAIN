// Retrieve individual beats from the 133 Mongolian scripts. The source script is never copied into the user's narration.
let manual=false,picks=[],indexMN;
const normalized=t=>cleanWords(t).join(' ');
const exceptions=[
 [11,/((133|гурван|хөдөлгөөнт) загвар|загварын сан|загвараас|загвараа сонго)/],
 [128,/утас [0-9]{4}|холбоо барих|хямдрал|хямдар|захиалга авах/],
 [96,/бархасбад|санчир/],[102,/үүл(н|э| бол| үүс)|агаар мандал/],
 [85,/хар нүх/],[96,/(?:гар[аи]г|нарны аймаг|нарыг тойр)/],[56,/нийлмэл хүү|хүүгийн хүү/],
 [54,/далай.{0,25}(кабел|интерн|зурвас|сүлжээ)|зурвас.{0,16}далай|шилэн кабел/],
 [133,/хиймэл дагуул/],[9,/үнийн багц|багцын үнэ/],[10,/орлог.{0,14}өс/],
 [111,/цусны эргэ/],[3,/гар утасны (апп|программ)/],[25,/хэлний загвар/],
 [101,/цахилгаан хөдөлгүүр/],[63,/хуримтлал|хуримтлуул/],[37,/дотоод.{0,12}(ai|хиймэл оюун)/],
 [90,/тархи.{0,12}(дохио|нейрон)/],[59,/инфляц/],[22,/хиймэл оюун ухаан/]
];
function roots(t){
  return new Set(terms(normalized(t)).filter(w=>!/^(?:загвар|гурван|сонго|бичээрэй|таны|миний|шинэ$|өөрийн|танилцуу|бүтээгдэхүүн|болгох|дэлгэр|гэж$|бэлд|хэсэг|тавтай)/.test(w)).map(w=>w.replace(/(уудын|үүдийн|аараа|ээрээ|ийг|ыг|ийн|аас|ээс|ээсээ|оос|өөс|ууд|үүд|аар|ээр|оор|өөр|тай|тэй|той|анд|энд|ны|ний|ын|даа|дээ)$/u,'')).filter(w=>w.length>=3||w==='ai'));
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
  if(r.i===85){
    if(/сүүдэр|бараан/.test(v))return [16/24,19/24];
    if(/улаан|доплер|цэнхэр|гэрэлт/.test(v))return [11/24,16/24];
    if(/диск|нум|таталц|мурий/.test(v))return [5/24,11/24];
    if(/хар нүх/.test(v))return [0,5/24];
  }
  if(r.i===96){
    if(/санчир/.test(v))return [5/24,10/24];
    if(/бархасбад|гар[аи]г/.test(v))return [0,5/24];
    if(/антен/.test(v))return [10/24,15/24];
    if(/зурвас|дохио/.test(v))return [15/24,19.5/24];
    if(/од хооронд/.test(v))return [19.5/24,1];
  }
  if(r.i===102&&/үүл/.test(v))return [0,.23];
  if(r.i===54){
    if(/өсгөгч|давтагч/.test(v))return [.5,.66];
    if(/дагуул/.test(v))return [.67,.83];
    if(/эрги|эрэг|хүлээн авагч/.test(v))return [.835,1];
    if(/кабел|гэрл|импульс/.test(v))return [8/24,.5];
    if(/илгээ|ёроол|сүлжээ/.test(v))return [4/24,8/24];
    if(/далай|зурвас/.test(v))return [0,4/24];
  }
  if(!hit.ok||beat<0)return [step/n,(step+1)/n];
  const cuts=r.cuts;
  if(cuts?.length>=3){
    let j=Math.round(beat*(cuts.length-2)/3);
    return [cuts[j],cuts[j+1]];
  }
  return [beat/4,(beat+1)/4];
}
function bindCopy(s){
  // Editable foreground for type-led, numeric and text-heavy layouts.
  if(s.kind!=='template'||!s.custom)return s;
  let hero=[11,128,18,19,29,34,36,9,10,30,35,16,119].includes(s.id);
  let number=s.text.match(/\d[\d ,.]*(?:%|₮|төгрөг|мянга|сая|хувь|тэрбум)/i)?.[0];
  let copy=(s.layers||[]).find(o=>o.role==='copy');
  if(!s.autoTitle&&s.title)hero=true;
  if(!hero&&!number){
    if(copy)s.layers=s.layers.filter(l=>l!==copy);
    return s;
  }
  const text=s.autoTitle?(number&&!([11,128].includes(s.id))?number:s.text):s.title;
  if(!copy){
    copy=createLayer('text',s.duration,{role:'copy',anim:s.id===128?'slide':'pop',lw:hero?84:38,lh:hero?38:15,ly:hero?45:14,plate:true,fontSize:hero?98:73});
    (s.layers??=[]).unshift(copy);
  }
  copy.layerText=text.slice(0,320);return s;
}
function scripted(text,hit,i=0,n=1){
  const s=item(text,'template',shortTitle(text)||' ',Math.max(3,Math.ceil(text.length/12)),hit.r.i);
  return bindCopy(Object.assign(s,{part:segment(hit,text,i,n),custom:true,hideLabels:true,transition:'fade',autoTitle:true,layers:[]}));
}
function planText(t,selection=manual?picks:[]){
  t=t.trim();
  if(!t)throw Error('Эхлээд видеоныхоо эхийг оруулна уу.');
  if(manual&&!selection.length)throw Error('Загвар дээрх + тэмдгээр дор хаяж нэг загвар сонгоно уу.');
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
    if(last?.i===102&&/бороо|үүсн|уурш/.test(text)&&!hit)hit={...scores.find(x=>x.r.i===102),ok:true};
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
    b.classList.toggle('chosen',at>=0&&manual);b.textContent=at<0||!manual?'+':String(at+1);
  }
}
function selectPick(id){
  if(!manual)picks=[];
  manual=true;
  if(picks.includes(id))picks=picks.filter(k=>k!==id);
  else if(picks.length<limit)picks.push(id);
  setPicks();$('picks').scrollLeft=$('picks').scrollWidth;persist();
}
