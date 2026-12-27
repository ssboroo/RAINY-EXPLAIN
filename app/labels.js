// Install before the scene module runs, so offscreen textures are localized too.
function installMongolian(row,aspect) {
  window.rainyAspect=aspect;
  window.rainyBeat=0;
  const labels={
    'free fall':'Чөлөөт уналт','near side':'Наад тал','far side':'Цаад тал','receding gas':'Холдох хий','approaching gas':'Ойртох хий','the shadow':'Сүүдэр','rec':'БИЧЛЭГ',
    'stop':'ТҮР','scrolling.':'ЗОГС.','write':'ГАНЦ','one prompt.':'САНАА.','render':'НЭГ','60 fps.':'ХЭМНЭЛ.','own your':'ӨӨРИЙН','studio.':'СТУДИ.', 'studio':'Студи',
    'the find':'Олдвор','the test':'Туршилт','refraction':'Хугарал','dispersion':'Задрал','the spectrum':'Өнгөний зурвас','spectrum':'Спектр','white light':'Цагаан гэрэл','crystal':'Талст','light':'Гэрэл','air':'Агаар','water':'Ус',
    'set the':'Тороо','grid.':'зур.','bend the':'Шугамаа','rule.':'нугал.','find the':'Зайгаа','interval.':'ол.','leave it':'Нээлттэй','open.':'үлдээ.','tilt the':'Тэнхлэгээ','axis.':'хазайлга.','hold the':'Тэнцвэрээ','tension.':'хадгал.',
    'raster':'Тор','bogen':'Нум','abstand':'Зай','gegenform':'Хоосон зай','achse':'Тэнхлэг','balance':'Тэнцвэр','zürich / typografische studien':'ҮСГИЙН ХЭЛБЭР',
    'the cue':'Дохио','the action':'Үйлдэл','the reward':'Урамшуулал','the habit loop':'Дадлын тойрог','weeks later':'Хэдэн долоо хоногийн дараа','day one':'Эхний өдөр',
    'earth':'Дэлхий','moon':'Сар','the moon':'Сар','mars':'Ангараг','sun':'Нар','jupiter':'Бархасбадь','saturn':'Санчир','mercury':'Буд','venus':'Сугар','neptune':'Далайн ван','uranus':'Тэнгэрийн ван','pluto':'Плутон','solar system':'Нарны аймаг','milky way':'Сүүн зам','black hole':'Хар нүх','orbit':'Тойрог зам','low earth orbit':'Нам тойрог зам',
    'new york':'Нью-Йорк','london':'Лондон','atlantic ocean':'Атлантын далай','north atlantic':'Хойд Атлант','pacific ocean':'Номхон далай','landfall':'Эрэг','repeater':'Өсгөгч','north':'Хойд','south':'Өмнөд','east':'Зүүн','west':'Баруун','china':'Хятад','mongolia':'Монгол','russia':'Орос','japan':'Япон','united states':'АНУ','france':'Франц','germany':'Герман','poland':'Польш','berlin':'Берлин',
    'today':'Өнөөдөр','total':'Нийт','after':'Дараа','before':'Өмнө','now':'Одоо','then':'Тэр үед','start':'Эхлэх','end':'Дуусах','next':'Цааш','manual':'Гараар','local':'Дотоод','cloud':'Үүлэн','input':'Оролт','output':'Гаралт','user':'Хэрэглэгч','users':'Хэрэглэгчид','server':'Сервер','cache':'Түр сан','database':'Өгөгдлийн сан','search':'Хайх','code':'Код','run':'Ажиллуулах','ready':'Бэлэн','done':'Дууслаа','open source':'Нээлттэй эх',
    'free':'Үнэгүй','basic':'Энгийн','pro':'Ахисан','team':'Баг','price':'Үнэ','monthly':'Сараар','yearly':'Жилээр','annual':'Жилээр','per month':'Сар бүр','plan':'Багц','profit':'Ашиг','cost':'Зардал','revenue':'Орлого','income':'Орлого','interest':'Хүү','cash':'Бэлэн мөнгө','time':'Хугацаа','speed':'Хурд','distance':'Зай','force':'Хүч','pressure':'Даралт','flow':'Урсгал','lift':'Өргөлт','blood':'Цус','heart':'Зүрх','brain':'Тархи','cell':'Эс','oxygen':'Хүчилтөрөгч','energy':'Энерги','heat':'Дулаан','cold':'Хүйтэн','hot':'Халуун','power':'Чадал',
    'day':'Өдөр','days':'Хоног','hours':'Цаг','month':'Сар','months':'Сар','year':'Он','years':'Жил','seconds':'Секунд','minutes':'Минут','yes':'Тийм','no':'Үгүй','vs':'ба','vs.':'ба','km':'км','kg':'кг','m':'м','cm':'см','mm':'мм','km/h':'км/ц','m/s':'м/с','sec':'сек','min':'мин','h':'ц','s':'с','ft':'фут','mph':'миль/ц','million':'сая','billion':'тэрбум'
  };
  Object.assign(labels,parent.rainyGlossary);
  const skip=/^(?:[A-Za-z]([0-9]+)?|AI|3D|2D|API|CPU|GPU|LLM|RAM|USB|HTTP|HTML|CSS|JSON|SSD|DNA|ATP|H₂O|CO₂|GHz|MB|GB|TB|ms|GB\/s|NASA|km²|°C|Hz|MIT|Wi-Fi|GPS|LED|V|HD|MP4|PDF|RNA|Q[1-4])$/;
  const credit=/EO[xX]|Copernicus|Mapzen|Rob Holland|CC BY|Natural Earth|Sentinel|©/;
  const topic=row.title.split(' ');
  window.mnLabel=(value,role='',size=0)=>{
    const s=String(value??'').trim(),k=s.toLowerCase().replace(/\s+/g,' ');
    if(!/[a-zA-ZÀ-ž\u4e00-\u9fff]/.test(s)||credit.test(s))return s;
    if(Object.hasOwn(labels,k))return labels[k];
    if(/^(E = (mc²|hf)|F = ma|[+−0-9 ρgh₁₂=Pvk.²]+|M = kz³\/6)$/.test(s))return s;
    if(/^running total/i.test(s))return 'Нийт '+s.split(' ').pop();
    if(/^cesarean birth/i.test(s))return 'Кесар хагалгаа '+s.slice(-2);
    if(/^generation [0-9]+$/i.test(s))return s.split(' ').pop()+'-р үе';
    if(/^([0-9]+)% of u.s. parcels$/i.test(s))return 'Илгээмжийн '+s.split(' ')[0];
    const qty=k.match(/^([+−0-9.,]+) (.+)$/);
    if(qty){
      const unit=labels[qty[2]]||({'stations':'буудал','ft':'фут','kt':'зангилаа','trucks':'машин','truck':'машин','medics':'эмч','days':'хоног','bc':'МЭӨ','ce':'он','kpa':'кПа','cm²':'см²','miles':'миль'})[qty[2]];
      if(unit)return qty[2]==='bc'?'МЭӨ '+qty[1]:qty[1]+' '+unit;
    }
    if(skip.test(s))return s;
    if(/^[0-9.,$%+():/ ·–−×-]+[a-zA-Z°²/]+$/i.test(s)){
      const u=s.match(/[a-zA-Z°²/]+$/)[0];
      if(labels[u.toLowerCase()]||skip.test(u))return s.slice(0,-u.length)+(labels[u.toLowerCase()]||u);
    }
    const n=k.match(/^(day|year|month|week|scene|step|part)\s+(\d+)$/);
    if(n)return (labels[n[1]]||({scene:'Үзэгдэл',step:'Алхам',part:'Хэсэг',week:'Долоо хоног'})[n[1]])+' '+n[2];
    if(/^[^а-яөү]*$/i.test(s)&&k.split(' ').length<=3&&k.split(' ').every(w=>labels[w]||/^\d+$/.test(w)))return k.split(' ').map(w=>labels[w]||w).join(' ');
    if(/caption|subtit|source|narration/.test(role))return '';
    if(/headline|hero|title|giant/.test(role)||size>=86){
      let words=(window.rainyCopy||row.text).split(/[.!?\n]+/).filter(x=>x.trim());
      let line=words[Math.min(words.length-1,Math.floor((window.rainyBeat||0)*words.length))];
      let parts=line?.trim().split(/\s+/)||topic;
      let start=parts.findIndex(w=>w.length>=4);
      return (parts[start]||topic[0]).toUpperCase();
    }
    return '';
  };
  for(let name of ['fillText','strokeText']){
    const raw=CanvasRenderingContext2D.prototype[name];
    CanvasRenderingContext2D.prototype[name]=function(text,x,y,maxWidth){
      let s=window.mnLabel(text);
      if(s&&!credit.test(s)){
        if(window.seenLabels?.size<80)window.seenLabels.add(s);
        if(Object.hasOwn(window.rainyEdits||{},s))s=window.rainyEdits[s];
        else if(window.cleanType)return;
      }
      if(!s)return;
      const original=String(text);
      if(s!==original)maxWidth=Math.min(maxWidth||Infinity,this.measureText(original).width*1.2+4);
      if(maxWidth>0)return raw.call(this,s,x,y,maxWidth);
      return raw.call(this,s,x,y);
    };
  }
}
