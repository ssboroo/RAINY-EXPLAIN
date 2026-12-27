"""Non-destructive Mongolian localization of pinned original demos.

No model-generated HTML or JavaScript is executed. Only a fixed dictionary
and a trusted display adapter are added to a writable COPY of the demo.
The full original scene code, geometry, camera, animation timing and assets
remain in place. Missing translations are deliberately reported, not treated
as verified Mongolian localization.
"""
from __future__ import annotations
import html
import json
import re
import shutil
from pathlib import Path
from template_mn import (
    MONGOLIAN_TITLES, localized_title, localized_demo_title, localized_tagline,
)

# Manually translated complete timed source captions for selected examples.
# Each tuple retains the original start/end time and literal text.
EXACT_CAPTIONS = {
    "kurzgesagt-cosmos": (
        (0,4.5,"Can a single crystal make a rainbow?","Ганц талст солонго үүсгэж чадах уу?"),
        (4.5,9,"Let's send a beam of white light through it.","Түүгээр цагаан гэрлийн цацраг нэвтрүүлье."),
        (9,13,"Light bends as it enters the crystal at an angle.","Гэрэл талст руу өнцгөөр нэвтрэхдээ хугарна."),
        (13,18.5,"Violet bends more than red, so the colors spread apart.","Нил ягаан гэрэл улаанаас илүү хугарч, өнгөнүүд сална."),
        (18.5,24,"All those colors were in the white light from the start.","Эдгээр бүх өнгө анхнаасаа цагаан гэрэлд агуулагдаж байжээ."),
    ),
    "clean-vector-explainer": (
        (0,3.6,"Getting started takes a push.","Эхлэхэд өөрийгөө түлхэх хэрэгтэй."),
        (3.6,7,"Your alarm rings at seven.","Сэрүүлэг өглөө долоон цагт дуугарна."),
        (7,10.4,"You run one lap.","Та нэг тойрог гүйнэ."),
        (10.4,14,"You get a burst of energy.","Эрч хүч нэмэгдэнэ."),
        (14,20.4,"Each run ties the alarm to your first step.","Гүйлт бүр сэрүүлгийг эхний алхамтай холбодог."),
        (20.4,24,"You hear the alarm and just go.","Сэрүүлэг дуугарахад та шууд гарна."),
    ),
    "machine-cutaway-3d": (
        (.2,3.45,"What lifts a bulldozer’s blade?","Бульдозерын түрэгчийг юу өргөдөг вэ?"),
        (3.6,6.85,"Two hydraulic cylinders pull it up.","Хоёр гидравлик цилиндр түүнийг дээш татна."),
        (7,10.75,"Inside each barrel, a piston slides with the rod.","Цилиндр бүрийн дотор поршень иштэйгээ хамт гулсана."),
        (11,14.7,"Oil pushes the piston in, pulling the rod back.","Тос поршенийг дотогш шахаж, ишийг буцаан татна."),
        (15,18.75,"Pressure on the other side pushes the rod out.","Нөгөө талын даралт ишийг гадагш түрнэ."),
        (19,23.85,"When both rods pull together, the blade swings up.","Хоёр иш хамт татахад түрэгч дээш эргэнэ."),
    ),
}

EXACT_LABELS = {
    "kurzgesagt-cosmos": {
        "The find":"Олдвор","The test":"Туршилт","Refraction":"Хугарал",
        "Dispersion":"Өнгөний задрал","The spectrum":"Спектр",
        "White light":"Цагаан гэрэл",
        "A Rainbow in a Crystal · Kurzgesagt Bold Vector Cosmos":"Талст доторх солонго",
    },
    "clean-vector-explainer":{
        "DAY ONE":"ЭХНИЙ ӨДӨР","THE CUE":"ДОХИО","THE ACTION":"ҮЙЛДЭЛ",
        "THE REWARD":"УРАМШУУЛАЛ","THE HABIT LOOP":"ДАДЛЫН ХЭЛХЭЭ","WEEKS LATER":"ХЭДЭН ДОЛОО ХОНОГИЙН ДАРАА",
    },
    "machine-cutaway-3d":{
        "Blade lift":"Түрэгч өргөлт","Inside the cylinder":"Цилиндрийн дотор",
        "Oil pressure":"Тосны даралт","Both rods pull":"Хоёр иш татна",
    },
    "science-scale-journeys":{
        "Above the clouds":"Үүлний дээгүүр","Into the light":"Гэрэл рүү",
        "Solar prominence":"Нарны дөл","Beyond the galaxy":"Галактикаас цааш",
        "The observable universe":"Ажиглагдах ертөнц",
    },
    "nasa-cosmos-sim":{
        "Orbital observatory":"Тойрог замын ажиглалтын станц",
        "Stellar outflow":"Одны гадагш урсгал","Accretion disk":"Хуримтлалын диск",
        "The far side":"Цаад тал","Gravitational lensing":"Таталцлын линз",
    },
}

COMMON_DISPLAY={
    "START":"ЭХЛЭХ","END":"ТӨГСГӨЛ","NEXT":"ДАРААХ","PREVIOUS":"ӨМНӨХ",
    "BEFORE":"ӨМНӨ","AFTER":"ДАРАА","INPUT":"ОРОЛТ","OUTPUT":"ГАРАЛТ",
    "RESULT":"ҮР ДҮН","TOTAL":"НИЙТ","PROGRESS":"ЯВЦ","REVENUE":"ОРЛОГО",
    "COST":"ЗАРДАЛ","PRICE":"ҮНЭ","DATA":"ӨГӨГДӨЛ","SYSTEM":"СИСТЕМ",
    "YEAR":"ОН","DAY":"ӨДӨР","MONTH":"САР","HOUR":"ЦАГ",
    "Jupiter":"Бархасбадь","Saturn":"Санчир","Earth":"Дэлхий","Moon":"Сар",
    "Sun":"Нар","Mars":"Ангараг","Mercury":"Буд","Venus":"Сугар",
    "Neptune":"Далай ван","Uranus":"Тэнгэрийн ван",
    "Start":"Эхлэл","End":"Төгсгөл","Before":"Өмнө","After":"Дараа",
    "Input":"Оролт","Output":"Гаралт","Result":"Үр дүн","Total":"Нийт",
    "Revenue":"Орлого","Cost":"Зардал","Price":"Үнэ","Data":"Өгөгдөл",
    "Timeline":"Цагийн шугам","Chapter":"Бүлэг","Scene":"Үзэгдэл",
    "Pressure":"Даралт","Light":"Гэрэл","Water":"Ус","Energy":"Энерги",
}

def translation_map(item:dict)->dict[str,str]:
    style_id=item["id"]
    result={}
    for en,mn in ((item.get("titleEn"),localized_title(item)),
                  (item.get("demoTitleEn"),localized_demo_title(item)),
                  (item.get("taglineEn"),localized_tagline(item))):
        if en:result[en]=mn
    result.update(EXACT_LABELS.get(style_id,{}))
    result.update({en:mn for _,_,en,mn in EXACT_CAPTIONS.get(style_id,())})
    if style_id in EXTRA_UNTIMED:
        rows=EXTRA_UNTIMED[style_id]
        result[" ".join(c[2] for c in rows)]=" ".join(c[3] for c in rows)
    return result

def narration_cues(item:dict)->tuple[list[dict],bool]:
    """Return original timed translated captions if exact map exists.
    Uncurated templates return the translated source synopsis (not transcript).
    """
    exact=EXACT_CAPTIONS.get(item["id"])
    if exact:
        return [{"start":a,"end":b,"text":mn} for a,b,_,mn in exact],True
    if item["id"] in CHAPTER_DISPLAY_CUES:
        return [{"start":a,"end":b,"text":mn} for a,b,_,mn in CHAPTER_DISPLAY_CUES[item["id"]]],False
    duration=float(item.get("duration",24))
    return [{"start":0.2,"end":max(.3,duration-.2),"text":localized_tagline(item)}],False

# Use display-only replacements for generic labels so JS identifiers and state
# comparisons remain untouched. Stage-specific caption literals are replaced at
# source for correct paragraph wrapping and metadata narration.
_DISPLAY_JS=r"""
(function(){
  const dictionary=Object.freeze(__DICTIONARY__);
  const strict=__STRICT__;
  const accepted=new Set(Object.values(dictionary).map(s=>s.trim()));
  const cues=__CUES__;
  const hasExact=__EXACT__;
  const repair=__REPAIR__;
  const style=__STYLE__;
  const unmapped=new Set();
  const captions=new Set(cues.map(c=>c.text));
  const preserve=/^(?:[\d\s.,%$€¥₮+−×÷=:/²³°′″–—-]+|AI|GPU|CPU|RAM|SSD|USB|HD|HDMI|API|SaaS|JSON|HTTP|HTML|CSS|JS|GLB|MIT|GitHub|Redis|PostgreSQL|NVIDIA|Voyager ?1|Fieldnote|Dynamic Island|[KMG]B|[kM]Hz|[mk]s|km|kg|fps|kPa)$/i;
  const lookup=text=>{
    const s=String(text??"");
    const key=Object.prototype.hasOwnProperty.call(dictionary,s)?s:s.trim();
    if(Object.prototype.hasOwnProperty.call(dictionary,key))return dictionary[key];
    // Style-scoped generated values, not translation of executable identifiers.
    if(style==="magnates-corkboard" && /^AC\s*\/\s*\d+$/.test(key))return key.replace(/^AC/,"ДАНС");
    if(style==="kinetic-stomp-drums" && /^BEAT \d+ · .* · 60FPS #\d+$/.test(key)){
      const names={LIME:"ЛАЙМ",INVERT:"УРВУУ",COBALT:"КОБАЛЬТ",OVERDRIVE:"ХУРДСАЛТ",CORAL:"ШҮРЭН",STROBE:"АНИВЧИЛТ",OBSIDIAN:"ОБСИДИАН",FINALE:"ТӨГСГӨЛ"};
      return key.replace(/^BEAT (\d+) · (\w+) · 60FPS (#\d+)$/,(_,n,k,f)=>"ХЭМНЭЛ "+n+" · "+(names[k]||k)+" · 60 КАДР/СЕК "+f);
    }
    if(style==="aviation-blackbox-radar"){
      if(/^[\d,.]+ FT$/.test(key))return key.replace(/ FT$/," фут");
      if(/^[\d,.]+ KT(?:  \/  IAS)?$/.test(key))return key.replace(/ KT/," зангилаа").replace(/IAS$/,"ЗААЛТЫН ХУРД");
    }
    if(style==="engineering-force-diagram"&&/^[=−+\s\d,.]+kPa$/.test(key))return key.replace("kPa","кПа");
    return s;
  };
  const visible=text=>{
    const s=String(text??"");
    const translated=lookup(s);
    const metric=s.trim().match(/^([\d,.]+)\s+(km|cm|mm|kg|m|ms|s)$/i);
    if(metric && translated===s){
      const units={km:"км",cm:"см",mm:"мм",kg:"кг",m:"м",ms:"мс",s:"сек"};
      return metric[1]+" "+units[metric[2].toLowerCase()];
    }
    // Exact cues are displayed by the source at their original positions.
    if((hasExact && captions.has(translated)) || accepted.has(translated.trim()))return translated;
    if(/[A-Za-z]{2}/.test(translated)&&!preserve.test(translated.trim())&&translated===s){
      if(s.length<500&&unmapped.size<5000)unmapped.add(s);
      if(strict)return "";
    }
    return translated;
  };
  Object.defineProperty(window,"RAINY_MN_DISPLAY",{value:visible});
  Object.defineProperty(window,"RAINY_MN_UNTRANSLATED",{get:()=>Array.from(unmapped)});
  for(const C of [window.CanvasRenderingContext2D,window.OffscreenCanvasRenderingContext2D]){
    if(!C)continue;
    for(const name of ["fillText","strokeText","measureText"]){
      const original=C.prototype[name];
      if(typeof original==="function")C.prototype[name]=function(text,...args){
        // Keep the geometry of a missing label stable: measure it as before,
        // but do not display the untranslated text.
        const content=name==="measureText"?lookup(text):visible(text);
        const prior=this.font;
        if(repair&&/[А-Яа-яӨөҮүЁё]/.test(content))this.font=prior.replace(/(\d+(?:\.\d+)?)px/,(_,n)=>Number(n)*(1-repair*.10)+"px");
        try{return original.call(this,content,...args);}finally{if(this.font!==prior)this.font=prior}
      };
    }
  }
  function scan(node){
    if(node.nodeType===Node.TEXT_NODE){
      if(node.parentElement && !node.parentElement.closest("script,style,title,[data-rainy-caption]")){
        const s=node.nodeValue, t=visible(s);
        if(s!==t)node.nodeValue=t;
      }
      return;
    }
    if(node.nodeType!==Node.ELEMENT_NODE || node.matches("script,style,title,[data-rainy-caption]"))return;
    for(const child of node.childNodes)scan(child);
  }
  function start(){
    scan(document.body);
    new MutationObserver(records=>{
      for(const r of records){
        if(r.type==="characterData")scan(r.target);
        else for(const child of r.addedNodes)scan(child);
      }
    }).observe(document.body,{subtree:true,childList:true,characterData:true});
  }
  document.documentElement.lang="mn";
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});
  else start();

  // For a fallback synopsis, add a deterministic caption over the original
  // scene. Exact translations use the original caption positions and timing;
  // do not double the subtitles. The renderer seeks every frame, so wrap
  // seekTo rather than depending on wall-clock playback.
  if(cues.length&&!hasExact){
    let actualSeek,overlay;
    function captionAt(seconds){
      if(!document.body)return;
      if(!overlay){
        overlay=document.createElement("div");overlay.dataset.rainyCaption="1";
        overlay.style.cssText="position:fixed;z-index:2147483647;left:8%;right:8%;bottom:8%;text-align:center;pointer-events:none;font:600 clamp(16px,2.4vmin,42px) Segoe UI,Arial,sans-serif;color:white;text-shadow:0 2px 4px #000;background:rgba(0,0,0,.68);padding:.5em .8em;border-radius:.45em;line-height:1.3;";
        document.body.appendChild(overlay);
      }
      const cue=cues.find(c=>seconds>=c.start&&seconds<c.end);
      const active=cue?cue.text:"";
      if(overlay.textContent!==active)overlay.textContent=active;
      overlay.style.display=active?"block":"none";
    }
    try{
      Object.defineProperty(window,"seekTo",{configurable:true,get:()=>actualSeek,set:fn=>{
        actualSeek=typeof fn==="function"?function(seconds,...args){const result=fn.call(this,seconds,...args);captionAt(Number(seconds));return result;}:fn;
      }});
    }catch(_){}
  }
})();
"""

def _adapt_vector_lettering(source:str,style_id:str)->str:
    """Keep authored path lettering for supported glyphs; render Mongolian
    glyphs in the original ink bounds, colors and canvas transforms."""
    if style_id=="sports-telestrator":
        before='  const w = [...text].reduce((n,k) => n + (k === " " ? 26 : letters[k][0]+5),0);'
        after='''  const supported=[...text].every(k=>k===" "||letters[k]);
  const probe=canvas.getContext("2d");
  probe.font="900 100px Arial Black, Arial, sans-serif";
  const metrics=probe.measureText(text);
  const capHeight=Math.max(1,metrics.actualBoundingBoxAscent||80);
  const w=supported?[...text].reduce((n,k)=>n+(k===" "?26:letters[k][0]+5),0):Math.max(12,Math.ceil(metrics.width*100/capHeight+4));'''
        if source.count(before)!=1:raise ValueError("Unexpected sports lettering source")
        source=source.replace(before,after)
        before='  for (const k of text) {\n    if (k === " ")'
        after='''  if(!supported){
    g.save();g.scale(100/capHeight,100/capHeight);
    g.font="900 100px Arial Black, Arial, sans-serif";
    g.textBaseline="alphabetic";g.fillText(text,0,capHeight);g.restore();
  }else for (const k of text) {
    if (k === " ")'''
        if source.count(before)!=1:raise ValueError("Unexpected sports ink source")
        source=source.replace(before,after)
    elif style_id=="wealth-compounding":
        before='  const {path,width} = lettering(text);'
        after='''  text=window.RAINY_MN_DISPLAY(text);
  if(!text)return;
  if([...text].some(ch=>!glyphs[ch])){
    c.save();c.font="900 100px Arial Black, Arial, sans-serif";
    const metric=c.measureText(text),cap=Math.max(1,metric.actualBoundingBoxAscent||80);
    const scale=Math.min(height/cap,maxWidth/Math.max(1,metric.width));
    const width=metric.width*scale,half=width/2;
    c.translate(x,y);c.scale(scale,scale);c.textAlign="center";c.textBaseline="alphabetic";
    if(shadow){
      c.lineJoin="round";c.shadowColor="rgba(0,4,0,.98)";
      c.shadowBlur=Math.max(8,scale*9);c.shadowOffsetY=scale*3.1;
      c.lineWidth=4;c.strokeStyle="#070c06";c.strokeText(text,0,cap/2);
    }
    c.fillStyle=color;c.fillText(text,0,cap/2);c.restore();
    st.frameTexts.push({text,role:"headline",x0:x-half,x1:x+half,y0:y-height/2,y1:y+height/2,alpha:c.globalAlpha});
    return;
  }
  const {path,width} = lettering(text);'''
        if source.count(before)!=1:raise ValueError("Unexpected wealth lettering source")
        source=source.replace(before,after)
    elif style_id=="macro-cycle-clock":
        before='  const glyphs = Array.from(text, c => alphabet[c]);'
        after='''  text=window.RAINY_MN_DISPLAY(text);
  if(!text)return;
  if([...text].some(ch=>!alphabet[ch])){
    g.save();g.font='600 100px "Segoe UI",Arial,sans-serif';
    const m=g.measureText(text),cap=Math.max(1,m.actualBoundingBoxAscent||80);
    const scale=Math.min(height/cap,maxWidth/Math.max(1,m.width*stretch));
    const dx=m.width*scale*stretch/2,dy=height/2;
    g.translate(x,y);g.scale(scale*stretch,scale);g.textAlign="center";g.textBaseline="alphabetic";
    g.fillStyle=color;g.fillText(text,0,cap/2);g.restore();
    if(g.globalAlpha>=.25)st.frameTexts.push({text,role,x0:x-dx,x1:x+dx,y0:y-dy,y1:y+dy,alpha:g.globalAlpha});
    return;
  }
  const glyphs = Array.from(text, c => alphabet[c]);'''
        if source.count(before)!=1:raise ValueError("Unexpected macro lettering source")
        source=source.replace(before,after)
    elif style_id=="mindset-minimal-ink":
        before='  const glyphs = [...text].map(k => letters[k]);'
        after='''  text=window.RAINY_MN_DISPLAY(text);
  if(!text)return;
  if([...text].some(ch=>!letters[ch])){
    c.save();c.font='700 100px "Segoe UI",Arial,sans-serif';
    const m=c.measureText(text),cap=Math.max(1,m.actualBoundingBoxAscent||80);
    const scale=Math.min(height/cap,limit/Math.max(1,m.width));
    let left=-m.width/2;
    c.translate(cx,cy);c.scale(scale,scale);c.textAlign="left";c.textBaseline="alphabetic";c.fillStyle=color;
    const baseAlpha=c.globalAlpha;
    [...text].forEach((glyph,i)=>{
      const enter=ease(t,.026*i,.026*i+.24);
      const w=c.measureText(glyph).width;
      c.globalAlpha=baseAlpha*enter;
      c.fillText(glyph,left,cap/2+8*(1-enter)+2.6*sin(i*7.8));left+=w;
    });
    c.restore();
    if(t>0)st.frameTexts.push({text,role:"caption",alpha:ease(t,0,.24),x0:cx-m.width*scale/2,x1:cx+m.width*scale/2,y0:cy-height*.6,y1:cy+height*.7});
    return;
  }
  const glyphs = [...text].map(k => letters[k]);'''
        if source.count(before)!=1:raise ValueError("Unexpected mindset lettering source")
        source=source.replace(before,after)
    elif style_id=="rich-vs-broke-cashflow":
        before='  const pen=bold?5.9:2.15, tracking=bold?9.1:6.1, height=30+pen;'
        after='''  text=window.RAINY_MN_DISPLAY(text);
  if([...text].some(ch=>!letters[ch])||!text){
    g.save();const font=(bold?"800":"400")+' 100px "Segoe UI",Arial,sans-serif';g.font=font;
    const m=g.measureText(text),cap=Math.max(1,m.actualBoundingBoxAscent||80),width=Math.max(1,m.width);
    g.restore();
    return {ratio:width/cap, draw(x,y,h){
      const scale=h/cap;
      at(x,y,scale,0,()=>{g.font=font;g.textAlign="left";g.textBaseline="alphabetic";g.fillStyle=bold?gold:"#FFFAFF";g.fillText(text,0,cap);});
      const px=st.W/480;st.frameTexts.push({role:"title",text,alpha:1,x0:x*px,x1:(x+width*scale)*px,y0:y*px,y1:(y+h)*px});
    }};
  }
  const pen=bold?5.9:2.15, tracking=bold?9.1:6.1, height=30+pen;'''
        if source.count(before)!=1:raise ValueError("Unexpected cashflow lettering source")
        source=source.replace(before,after)
    return source

def localize_html(source:str,item:dict,strict_display:bool=True,dynamic=None,repair:int=0)->tuple[str,dict]:
    """Translate trusted known literals only. All source timings stay unchanged."""
    mapping=translation_map(item)
    if dynamic:mapping.update({c["source"]:c["text"] for c in dynamic["cues"]})
    # Caption strings must be translated before upstream drawParagraph() wraps
    # them. Replace whole quoted literals, preserving valid JS quoting.
    edited=source
    replaced=0
    for old,new in sorted(mapping.items(),key=lambda p:-len(p[0])):
        for quote in ('"',"'"):
            before=quote+old.replace("\\","\\\\").replace(quote,"\\"+quote)+quote
            after=quote+new.replace("\\","\\\\").replace(quote,"\\"+quote)+quote
            n=edited.count(before)
            if n:
                edited=edited.replace(before,after)
                replaced+=n
    edited=_adapt_vector_lettering(edited,item["id"])
    # HTML title isn't a JS string literal.
    edited=re.sub(r"<title>.*?</title>",lambda _:f"<title>{html.escape(localized_demo_title(item))}</title>",edited,count=1,flags=re.I|re.S)
    dictionary={**COMMON_DISPLAY,**mapping,**AUDITED_DISPLAY.get(item["id"],{})}
    encoded=json.dumps(dictionary,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e")
    cues,exact=narration_cues(item)
    if dynamic:cues=[{k:c[k] for k in ("start","end","text")} for c in dynamic["cues"]]
    cue_json=json.dumps(cues,ensure_ascii=False).replace("<","\\u003c")
    code=_DISPLAY_JS.replace("__STYLE__",json.dumps(item["id"])).replace("__REPAIR__",str(max(0,min(2,repair)))).replace("__DICTIONARY__",encoded).replace("__STRICT__","true" if strict_display else "false").replace("__CUES__",cue_json).replace("__EXACT__","true" if (exact and item["id"] not in EXTRA_UNTIMED) or (not dynamic and item["id"] in CHAPTER_DISPLAY_CUES) or (dynamic and not dynamic["overlay"]) else "false")
    adapter="<script>"+code+"</script>"
    edited,count=re.subn(r"</head\s*>",lambda _:adapter+"\n</head>",edited,count=1,flags=re.I)
    if not count:
        # Some source demos are valid HTML fragments with an implicit head.
        edited,count=re.subn(r"<script\b",lambda _:adapter+"\n<script",edited,count=1,flags=re.I)
    if not count:
        raise ValueError("Demo copy has no script tag")
    return edited,{"style":item["id"],"source_transcript_translated":exact,
                   "literal_replacements":replaced,"narration":cues,
                   "all_visible_labels_verified":False,"strict_display":strict_display,
                   "source_caption_timing_exact":exact and item["id"] not in EXTRA_UNTIMED,
                   "source_display_only_candidate":item["id"] in DISPLAY_ONLY_CANDIDATES,
                   "source_chapter_display_timing_exact":item["id"] in CHAPTER_DISPLAY_CUES,
                   "machine_translated":bool(dynamic)}

def prepare_localized_demo(root,style_id,destination,strict_display=True,dynamic=None,repair=0):
    """Return (copy/index.html, coverage). Never write into installed runtime."""
    root,destination=Path(root),Path(destination)
    if style_id.startswith("explainer:"):style_id=style_id.removeprefix("explainer:")
    if style_id not in MONGOLIAN_TITLES:raise ValueError("Unknown template id")
    folder=root/"styles"/style_id
    item=json.loads((folder/"style.json").read_text("utf8"))
    if item["id"]!=style_id:raise ValueError("Style id mismatch")
    demo=folder/"demo"
    target=destination/"localized-demo"
    shutil.copytree(demo,target,dirs_exist_ok=False)
    path=target/"index.html"
    rendered,coverage=localize_html(path.read_text("utf8"),item,strict_display=strict_display,dynamic=dynamic,repair=repair)
    path.write_text(rendered,"utf8")
    return path,coverage

# Additional manually checked source caption arrays.
EXACT_CAPTIONS.update({
    "anatomy-orbit-tutorial":(
        (3.8,7.1,"Supraspinatus helps lift the arm.","Өргөст дээд булчин гарыг өргөхөд тусална."),
        (7.7,11.2,"Infraspinatus turns the arm outward.","Өргөст доод булчин гарыг гадагш эргүүлнэ."),
        (11.8,15.2,"Teres minor assists that outward turn.","Жижиг дугуй булчин гадагш эргүүлэхэд тусална."),
        (16.4,20.1,"Subscapularis turns the arm inward.","Далны доорх булчин гарыг дотогш эргүүлнэ."),
        (20.9,23.95,"Together they steady the shoulder joint.","Эдгээр булчин хамтдаа мөрний үеийг тогтворжуулна."),
    ),
    "ancient-civ-mapboard":(
        (0,4,"Who Were the Philistines?","Филистчүүд гэж хэн байсан бэ?"),
        (4.2,7.8,"Around 1200 BCE, people sailed across the eastern Mediterranean.","МЭӨ 1200 оны орчим хүмүүс Газар дундын тэнгисийн зүүн хэсгээр аялав."),
        (7.8,11.8,"Some settled on the southern coast of Canaan.","Зарим нь Канааны өмнөд эрэгт суурьшжээ."),
        (12,15.7,"Three Philistine cities stood near the sea.","Филистчүүдийн гурван хот далайн эрэгт ойр байв."),
        (15.7,18.8,"Ekron and Gath lay farther inland.","Экрон, Гат хотууд эх газрын гүнд байжээ."),
        (19,24,"Local potters painted vessels in an Aegean style.","Нутгийн ваарчид сав суулгаа Эгейн хэв маягаар буддаг байв."),
    ),
    "engineering-force-diagram":(
        (.35,3.65,"What happens to pressure along this streamline?","Урсгалын энэ шугамын дагуу даралт хэрхэн өөрчлөгдөх вэ?"),
        (4.35,6.35,"Water flows steadily through a level pipe.","Ус хэвтээ хоолойгоор тогтвортой урсана."),
        (6.35,8.95,"Halving the area doubles the speed.","Талбай хоёр дахин багасвал хурд хоёр дахин өснө."),
        (9.4,11.7,"Pressure pushes inward on each face.","Даралт тал бүр дээр дотогш үйлчилнэ."),
        (11.7,14.35,"The pressure falls by six kilopascals.","Даралт зургаан килопаскалиар буурна."),
        (15.05,17.15,"Now raise the outlet by one metre.","Одоо гаралтын хэсгийг нэг метр өргөе."),
        (17.15,19.4,"That adds another 9.81 kilopascals.","Ингэхэд дахиад 9.81 килопаскал нэмэгдэнэ."),
        (19.85,23.9,"With no losses, the pressure drops by 15.81 kPa.","Алдагдалгүй бол даралт 15.81 килопаскалиар буурна."),
    ),
    "github-3d-skyline":(
        (.4,4.7,"Every commit builds momentum—watch 112 days erupt in real 3D.","Коммит бүр эрч хүч нэмнэ. 112 өдрийн үр дүнг бодит 3D дүрслэлээр харна уу."),
        (5.2,9.7,"Fly low across pull requests, core benchmarks, and shipping streaks.","Өөрчлөлтийн хүсэлт, гүйцэтгэлийн шалгалт, дараалсан нээлтүүдийн дээгүүр ниснэ."),
        (10.2,14.7,"Launch day hits—release v3.0 surges past thirty thousand GitHub stars.","3.0 хувилбар нээлтээ хийхэд GitHub-ийн гучин мянган од давна."),
        (15.2,19.6,"Clone the MIT repo and ship studio launch videos from terminal.","MIT лицензтэй санг хуулж, терминалаас студийн танилцуулга гаргаарай."),
    ),
    "iphone-spatial-reel":(
        (.4,4.7,"Ditch flat screen captures—stage your mobile app in warm 3D light.","Хавтгай дэлгэцийн бичлэгийн оронд аппыг дулаан гэрэлтэй 3D орчинд танилцуул."),
        (5.2,9.7,"Expand the Dynamic Island with live 60fps voice waves and swipeable cards.","Dynamic Island хэсгийг 60 кадртай дууны долгион, гүйлгэх картуудаар өргөжүүлнэ."),
        (10.2,14.7,"Orbit the titanium frame while spatial metrics validate real growth.","Титан хүрээг тойрон харж, орон зайн үзүүлэлтээр бодит өсөлтийг үзүүлнэ."),
        (15.2,19.6,"One pure-code scene ships crisp 16:9 launches and 9:16 Reels.","Нэг кодчилсон үзэгдлээс тод 16:9 танилцуулга ба 9:16 богино видео гарна."),
    ),
    "kinetic-stomp-drums":(
        (.25,4.3,"Stop scrolling—your launch video shouldn't look like a template.","Гүйлгэхээ зогсоо. Таны нээлтийн видео бэлэн загвар мэт харагдах ёсгүй."),
        (4.75,8.8,"Write one clean prompt and choreograph every beat in pure code.","Нэг тодорхой санаа бичээд хэмнэл бүрийг цэвэр кодоор хөдөлгөөнд оруул."),
        (9.25,13.3,"Render deterministic sixty-frame motion with zero agency bottlenecks.","Агентлагийн түгжрэлгүй, 60 кадртай тогтмол хөдөлгөөн гарга."),
        (13.75,17.7,"Open source, dual aspect, zero API tax—own your creative studio.","Нээлттэй эх, хоёр харьцаа, API-ийн төлбөргүй өөрийн бүтээлч студитэй бол."),
    ),
    "nautical-diagram-cutaway":(
        (4.06,7.92,"Two short floats flank a long, narrow hull.","Урт нарийн их биеийн хоёр талд богино хөвөгч байрлана."),
        (8.06,11.94,"The main hull carries most of the load.","Үндсэн их бие ачааны ихэнхийг даана."),
        (12.06,15.94,"As the float sinks, buoyancy increases.","Хөвөгч усанд живэх тусам хөвөх хүч нэмэгдэнэ."),
        (16.06,20.43,"The same push has more leverage farther out.","Ижил хүч төвөөс хол үйлчлэхэд хөшүүргийн нөлөө ихэснэ."),
        (20.56,24,"That push helps bring the ship upright.","Энэ хүч хөлгийг эгц байрлалд буцаахад тусална."),
    ),
    "quote-highlighter-reel":(
        (.35,3.85,"A note from an imaginary field journal.","Төсөөллийн тэмдэглэлийн дэвтрээс авсан тэмдэглэл."),
        (4.2,7.85,"Leave a little light","Бяцхан гэрэл үлдээ"),
        (8.2,11.9,"for the person you are becoming.","ирээдүйд болох өөртөө зориулж."),
        (16.24,19.8,"Send this line to someone starting over.","Шинээр эхэлж буй нэгэнд энэ мөрийг илгээ."),
    ),
})

def _acts(style, rows, span=5, lead=0, tail=0):
    """Explicitly transcribed caption array with upstream timing expression."""
    EXACT_CAPTIONS[style]=tuple((i*span+lead,(i+1)*span-tail,en,mn)
                               for i,(en,mn) in enumerate(rows))

_acts("agent-swarm-orch",[
    ("One pulse sets the agents in motion.","Нэг импульс агентуудыг хөдөлгөөнд оруулна."),
    ("Independent orbits gather around the core.","Бие даасан тойрог замууд төвийн орчим цугларна."),
    ("Each agent finds its place on the sphere.","Агент бүр бөмбөрцөг дээр байр сууриа олно."),
    ("All 180 now turn together.","Одоо 180 агент бүгд хамтдаа эргэлдэнэ."),
],lead=.2,tail=.15)
_acts("api-cost-showdown",[
    ("Both prices buy the same number of tokens.","Хоёр үнээр ижил тооны токен авна."),
    ("The iron crate lands on the left pan.","Төмөр хайрцаг зүүн таваг дээр бууна."),
    ("The crystal wafer stands for fourteen cents.","Талст нимгэн хавтан арван дөрвөн центийг илэрхийлнэ."),
    ("At the same volume, the higher rate costs over a thousand times as much.","Ижил хэмжээгээр өндөр үнэ мянга гаруй дахин их байна."),
])
_acts("before-after-ux-slider",[
    ("Every control competes for the same glance.","Удирдлага бүр хэрэглэгчийн анхаарлыг татахаар өрсөлдөнө."),
    ("The glass passes over the first row.","Шил эхний мөрийн дээгүүр өнгөрнө."),
    ("Each block turns and settles into place.","Блок бүр эргэж, байрандаа тогтоно."),
    ("Your eye can follow the cobalt line to checkout.","Цэнхэр шугамыг дагаад төлбөрийн хэсэгт хүрнэ."),
])
_acts("bento-keynote",[
    ("Six ceramic wells cradle the assembly.","Шаазан зургаан хонхор эд ангиудыг тогтооно."),
    ("The die, lens and copper winding lift clear.","Чип, линз, зэс ороомог дээш өргөгдөнө."),
    ("A lattice, a heat sink and an impeller rise.","Тор, дулаан сарниулагч, сэнсний дугуй дээшилнэ."),
    ("The six components settle back into the tray.","Зургаан эд анги тавиуртаа эргэн сууна."),
],lead=.25,tail=.15)
_acts("cinema-code-diff",[
    ("Eight iron blocks crowd the carriage.","Найман төмөр блок тавцанг дүүргэнэ."),
    ("The old blocks lift clear of the track.","Хуучин блокууд замаас өргөгдөнө."),
    ("Two polished guides take their place.","Тэдний оронд өнгөлсөн хоёр чиглүүлэгч сууна."),
    ("The same trip takes one second instead of four.","Ижил замыг дөрвөн бус нэг секундэд туулна."),
],lead=.2,tail=.15)
_acts("cli-terminal-launch",[
    ("The console wakes at the first keystroke.","Эхний товчлуур дарахад консол асна."),
    ("The install command appears on the display.","Дэлгэц дээр суулгах команд гарна."),
    ("Press return to submit the command.","Командыг ажиллуулахын тулд Enter дарна."),
    ("The command stays on screen for reference.","Команд лавлагаа болгон дэлгэц дээр үлдэнэ."),
],lead=.2,tail=.15)
_acts("cyberpunk-glitch",[
    ("A hairline seam catches the light on the face of the stone.","Чулууны гадаргуугийн нарийн ан цав гэрэлд гялалзана."),
    ("Each section slips sideways a little farther than the last.","Хэсэг бүр өмнөхөөсөө арай хол хажуу тийш гулгана."),
    ("Crimson light spills through six open cuts.","Зургаан нээлхий дундуур улаан гэрэл цацарна."),
    ("The sections settle around the last sliver of light.","Хэсгүүд сүүлчийн гэрлийн зурвасыг тойрон тогтоно."),
])
_acts("day30-challenge-tracker",[
    ("Each finished day turns one wooden tile to gold.","Дуусгасан өдөр бүр нэг модон хавтанг алтан өнгөтэй болгоно."),
    ("Seven turns carry the run into its second row.","Долоон өдөр өнгөрөхөд хоёр дахь мөр рүү орно."),
    ("Read the days from left to right.","Өдрүүдийг зүүнээс баруун тийш уншина."),
    ("The last turn completes the month.","Сүүлчийн өдөр сараа гүйцээнэ."),
])
_acts("founder-mrr-milestone",[
    ("One customer comes back for a second month.","Нэг хэрэглэгч хоёр дахь сард буцаж ирнэ."),
    ("Each new subscription lifts the monthly run rate.","Шинэ захиалга бүр сарын орлогыг өсгөнө."),
    ("Twelve times monthly recurring revenue gives ARR.","Сарын тогтмол орлогыг арван хоёроор үржүүлбэл жилийн орлого гарна."),
    ("About $8,333 a month carries Fieldnote to the arch.","Сард ойролцоогоор 8333 долларын орлого Fieldnote-ыг зорилгод хүргэнэ."),
])
_acts("local-vs-cloud-stack",[
    ("The silver cube runs the model beside you.","Мөнгөлөг шоо таны дэргэд загварыг ажиллуулна."),
    ("Follow the red cord from the desk to the cloud.","Ширээнээс үүлэн систем хүрэх улаан утсыг дагана."),
    ("The remote service receives what you send.","Алсын үйлчилгээ таны илгээсэн мэдээллийг авна."),
    ("The prompt and its reply stay inside the cube.","Санаа ба хариу шооны дотор үлдэнэ."),
])
_acts("magnates-corkboard",[
    ("Three offshore firms shared one mailbox.","Оффшор гурван компани нэг шуудангийн хайрцаг ашиглажээ."),
    ("The auditor’s signature was missing.","Аудиторын гарын үсэг байгаагүй."),
    ("At midnight, Atlas sent it all to one shell.","Шөнө дунд Atlas бүх мөнгийг нэг халхавч компанид шилжүүлжээ."),
    ("By dawn, Atlas had filed for bankruptcy.","Үүрээр Atlas дампуурлаа мэдүүлжээ."),
],span=6)
_acts("old-vs-new-workflow",[
    ("Both bearings travel from the feed end toward delivery.","Хоёр холхивч эхлэлээс хүргэлтийн цэг рүү явна."),
    ("The grey pipe takes the edit through ten bends.","Саарал хоолой эвлүүлгийг арван нугалаагаар дамжуулна."),
    ("The brass bridge carries the same edit straight through.","Гуулин гүүр ижил эвлүүлгийг шууд дамжуулна."),
    ("Four minutes leaves five hours and fifty-six minutes free.","Дөрвөн минутаар дуусгахад таван цаг тавин зургаан минут хэмнэнэ."),
])
_acts("pricing-tier-magnet",[
    ("Starter, Pro and Decoy share the same table.","Анхан, Pro, харьцуулах багц нэг ширээн дээр байна."),
    ("The largest offer makes Pro look economical.","Хамгийн том багц Pro-г хэмнэлттэй мэт харагдуулна."),
    ("Watch the silver stream bend toward the gold rim.","Мөнгөлөг урсгал алтан хүрээ рүү муруйхыг ажиглана."),
    ("The votes gather on the middle pedestal.","Саналууд дунд тавцан дээр цугларна."),
])
_acts("product-hunt-teaser",[
    ("Each printed flap turns on a brass axle.","Хэвлэсэн хавтан бүр гуулин тэнхлэг дээр эргэнэ."),
    ("Each falling token carries an upvote.","Унах жетон бүр эерэг санал илэрхийлнэ."),
    ("All three wheels turn together at the carry.","Тоолуурын шилжилтийн үед гурван дугуй зэрэг эргэнэ."),
    ("The brass number one rises beside the counter.","Тоолуурын дэргэд гуулин нэгийн тоо дээшилнэ."),
],lead=.25,tail=.15)
_acts("prompt-to-profit-loop",[
    ("One good question starts the first edition.","Нэг сайн асуултаар эхний хувилбар үүснэ."),
    ("An essay can become a clip, a talk, a post and a letter.","Эсээг богино видео, яриа, нийтлэл, захидал болгож болно."),
    ("Each reply gives the next edition a starting point.","Хариулт бүр дараагийн хувилбарын эхлэл болно."),
    ("By the fifth edition, the research has travelled further.","Тав дахь хувилбарт судалгаа илүү өргөн хүрээнд таржээ."),
])
_acts("quantum-fluid-shader",[
    ("Six hundred silver beads lie scattered across the steel.","Зургаан зуун мөнгөлөг бөмбөлөг ган гадаргуу дээр таржээ."),
    ("As the plate vibrates, the beads hop across its face.","Хавтан чичирхэд бөмбөлгүүд гадаргуу дээгүүр үсэрнэ."),
    ("The beads gather along circles where the plate barely moves.","Хавтан бараг хөдөлдөггүй тойрог шугам дагуу бөмбөлгүүд цугларна."),
    ("Cut the sound and the rings remain on the steel.","Дууг зогсооход ган дээрх цагаригууд үлдэнэ."),
])
_acts("quiz-countdown-hook",[
    ("One cube holds a gold sphere.","Нэг шоо алтан бөмбөг агуулна."),
    ("The winning cube has a neighbour on each side.","Зөв шооны хоёр талд хөрш байна."),
    ("Pick a letter before the fifth beat ends.","Тав дахь цохилт дуусахаас өмнө нэг үсэг сонго."),
    ("Only B has both A and C beside it.","Зөвхөн В-ийн хоёр талд А, С байна."),
])
_acts("saas-spatial-tour",[
    ("From the front, the three openings read as one.","Урдаас харахад гурван нээлхий нэг мэт харагдана."),
    ("The outer frames slide along the desk rails.","Гаднах хүрээнүүд ширээний чиглүүлэгч дагуу гулгана."),
    ("Light catches each facet as the prism turns.","Призм эргэхэд тал бүр дээр гэрэл тусна."),
    ("The frames close around the still-lit core.","Хүрээнүүд гэрэлтсэн төвийг тойрон нийлнэ."),
],lead=.25,tail=.15)
_acts("side-hustle-scoreboard",[
    ("Each tower stands for a different way to earn the first $1,000.","Цамхаг бүр анхны 1000 долларыг олох өөр аргыг төлөөлнө."),
    ("Charge for the hours it takes to make and deliver the work.","Ажлыг хийж хүргэхэд зарцуулсан цагийг тооцно."),
    ("A finished template can serve the next customer too.","Бэлэн загвар дараагийн хэрэглэгчид ч үйлчилж чадна."),
    ("Over ninety days, reuse gives templates the highest return.","Ерэн хоногт дахин ашиглалт загварт хамгийн өндөр өгөөж өгнө."),
])
_acts("social-thread-viral",[
    ("One sheet takes flight.","Нэг цаас ниснэ."),
    ("Each new copy takes its own path.","Шинэ хуулбар бүр өөрийн замаар явна."),
    ("Every branch can split again.","Салаа бүр дахин салаалж болно."),
    ("A shared current turns the whole flock.","Нийтлэг урсгал сүргийг бүхэлд нь эргүүлнэ."),
],lead=.2,tail=.15)
_acts("spatial-command-k",[
    ("Two keycaps hover on separate brass springs.","Хоёр товч тусдаа гуулин пүршний дээр байрлана."),
    ("Press the command key, then the K.","Командын товч, дараа нь K товчийг дарна."),
    ("The signal travels from the contact to each block.","Дохио хүрэлцэх цэгээс блок бүрд дамжина."),
    ("As the keys rise, the five paths go quiet.","Товчнууд дээшлэхэд таван зам намжина."),
],lead=.25,tail=.15)
_acts("viral-retention-hook",[
    ("Watch where the first viewer leaves.","Эхний үзэгч хаана орхихыг ажиглана."),
    ("Each new arrival finds the same empty space.","Шинэ үзэгч бүр ижил хоосон зайтай таарна."),
    ("A question connects the opening to what comes next.","Асуулт эхлэлийг дараагийн хэсэгтэй холбоно."),
    ("The answer on the far side makes the crossing worthwhile.","Цаад талын хариулт үргэлжлүүлэн үзэх үнэ цэнийг өгнө."),
])

EXACT_CAPTIONS.update({
"geo-puzzle-diagram":(
(0,4.5,"How did a port end up so far inland?","Боомт хэрхэн далайгаас ийм хол үлдсэн бэ?"),
(4.5,7.5,"Boats once sailed from the Persian Gulf","Нэгэн цагт завь Персийн булангаас"),
(7.5,10,"through marshes to the city of Ur.","намаг дайран Ур хотод хүрдэг байв."),
(10,13.5,"The Tigris and Euphrates carried silt downstream.","Тигр, Евфрат мөрөн лаг шаврыг доош зөөв."),
(13.5,16.5,"As the water slowed, the silt settled.","Усны урсгал удаашрахад лаг тунав."),
(16.5,19.5,"Layer by layer, the delta grew.","Үе давхарга нэмэгдэх бүрд адаг тэлэв."),
(19.5,22,"Over thousands of years, the coast moved.","Мянга мянган жилийн турш эргийн шугам шилжив."),
(22,24,"Ur stayed put.","Ур хот байрандаа үлдэв.")),
"inflation-basket-shrink":(
(.15,3.25,"How much can a hundred dollars buy?","Зуун доллараар хэр их зүйл авч болох вэ?"),
(3.48,5.35,"Start in January 1995.","1995 оны нэгдүгээр сараас эхэлье."),
(5.45,7.32,"Fast-forward 31 years.","31 жилээр урагшилъя."),
(7.48,10.68,"That same cash buys less than half as much.","Тэр мөнгөөр өмнөхийн хагасаас ч бага зүйл авна."),
(10.88,12.83,"Now take a five-dollar bag of oats.","Одоо таван долларын овъёосыг авч үзье."),
(12.92,15.28,"Same price, fifty grams less.","Үнэ хэвээр, жин нь 50 граммаар бага."),
(15.48,18.68,"Each gram now costs 11.1% more.","Грамм бүрийн үнэ 11.1%-иар нэмэгджээ."),
(18.88,21.28,"Cash lost buying power.","Мөнгөний худалдан авах чадвар буурсан."),
(21.38,23.97,"Matching inflation would have preserved it.","Инфляцтай тэнцэх өсөлт уг чадварыг хадгалах байлаа.")),
"token-senate-diagram":(
(3.2,5.3,"Three ships waited for grain.","Гурван хөлөг үр тариа хүлээж байв."),
(5.3,7.6,"The Senate had to approve the sale.","Сенат уг худалдааг батлах ёстой байв."),
(7.6,10.1,"Twelve senators voted for it.","12 сенатор дэмжиж санал өгчээ."),
(10.1,12.6,"Twelve voted against.","12 нь эсэргүүцэв."),
(12.6,14.6,"That left Varro.","Варро л үлдэв."),
(14.6,17,"He walked toward the opposition.","Тэр эсэргүүцэгчдийн зүг алхав."),
(17.5,19.6,"The sale passed by one vote.","Худалдаа нэг саналын илүүгээр батлагдав."),
(19.6,21.8,"The crews loaded the grain.","Багийнхан үр тариагаа ачжээ."),
(21.8,24,"All three ships sailed that afternoon.","Тэр үдээс хойш гурван хөлөг бүгд хөдөлжээ.")),
"pareto-80-20-lever":(
(.2,3.7,"How can you do more by doing less?","Бага хийж илүү үр дүнд хэрхэн хүрэх вэ?"),
(4,5.9,"Twenty percent of your tasks","Таны ажлын 20 хувь"),
(5.9,8.4,"can drive eighty percent of your results.","үр дүнгийн 80 хувийг бий болгож чадна."),
(8.6,11.8,"Put four weights on the short arm.","Богино талд дөрвөн жин байрлуулна."),
(12.1,15.4,"Roll one ball down the long arm.","Урт тал дагуу нэг бөмбөг өнхрүүлнэ."),
(15.6,19.7,"With enough leverage, it lifts all four.","Хөшүүрэг хүрэлцэхэд дөрвүүлэнг нь өргөнө."),
(20.1,23.8,"Which task makes the biggest difference?","Аль ажил хамгийн их үр дүн авчрах вэ?")),
})

# Additional source-specific terminology and complete narration from the
# Obsidian Lime localization pass.
from template_mn_extra import EXTRA_CAPTIONS, EXTRA_LABELS, EXTRA_UNTIMED, AUDITED_DISPLAY, DISPLAY_ONLY_CANDIDATES, CHAPTER_DISPLAY_CUES
EXACT_CAPTIONS.update(EXTRA_CAPTIONS)
EXACT_CAPTIONS.update(EXTRA_UNTIMED)
for _key,_labels in EXTRA_LABELS.items():
    EXACT_LABELS.setdefault(_key,{}).update(_labels)
