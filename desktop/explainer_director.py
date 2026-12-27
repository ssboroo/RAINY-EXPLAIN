"""The local Qwen video-only director. Executes the upstream skill in bounded stages.

No model output becomes code, command line arguments, a URL or a filesystem path.
A small structured storyboard is compiled to deterministic Three.js/Canvas.
"""
from pathlib import Path
import hashlib
import json
import re
import local_runtime as rt
import explainer_video as ev
from mongolian import latin_to_cyrillic
from template_mn import localized_title

SYSTEM = rt.VIDEO_SYSTEM
SUBJECTS = ("abstract","planet","atom","leaf","water","building","phone","computer","network","coins","book","gear","vehicle","cup","bars","timeline","mountain","person")
CAMERAS = ("orbit","push","reveal","overhead")
WORLDS = ("light","dark","paper")
FOLEY = ("none","whoosh","pop","click","paper_flip","data_tick","chime")
EFFECTS = ev.VISUALS

def skill_source():
    root=ev.ROOT/"skills/explainer-video"
    if not (root/"SKILL.md").is_file():
        raise ValueError("Explainer Video skill суулгаагүй байна.")
    text=(root/"SKILL.md").read_text("utf8")
    sections={}
    pieces=re.split(r"(?m)^### Step ([1-5])[^\n]*\n",text)
    for i in range(1,len(pieces),2):
        sections[int(pieces[i])]=pieces[i+1].split("## Optional External Partners",1)[0]
    if set(sections)!=set(range(1,6)):
        raise ValueError("Explainer Video skill-ийн таван шат дутуу байна.")
    return root,text,sections

def guidance(stage, style=""):
    root,_,sections=skill_source()
    # All stages are loaded; use a context-sized excerpt for the current task.
    references={1:"style-catalog.md",2:"retention-hooks.md",3:"director-playbook.md",4:"dual-aspect-qa.md",5:"audio-tts-guide.md"}
    guide=(root/"references"/references[stage]).read_text("utf8")
    checklist={
      1:"Match topic to one of the 133 immutable source IDs, use requested template and aspect exactly. Never invent a style ID.",
      2:"Hook immediately; compose concrete Mongolian sentences, preserve supplied facts, numbers and narrative order. Each beat is 3.5–5 seconds when narration permits.",
      3:"Compose a physical subject, cinematic camera, motivated light, deterministic absolute time and Foley. Avoid unlabeled fabricated charts and invented numerical data. Keep typography in safe areas.",
      4:"Require actual dual-aspect readcheck; reject clipped/overlapping text and blank or static scenes. Repair layout at most three times.",
      5:"Synchronize actual narration and captions, master to -14 LUFS and export H.264 MP4 at 30 fps. Never add a third-party service or background music without permission."
    }
    result=checklist[stage]+"\n"+sections[stage][:1050]+("\n"+guide[:550] if stage!=1 else "")
    if style:
        item=ev.styles().get(style)
        if item:
            result+="\n"+(ev.ROOT/"styles"/item["id"]/"STYLE.md").read_text("utf8")[:650]
    return result

def require():
    if not ev.ready() or not rt.installed_model():
        raise ValueError("Explainer Video skill болон ганц Qwen3 0.6B загварыг суулгана уу.")

def decide(stage, instruction, schema, check, *, style="", tokens=128, writing=False):
    require()
    return rt.infer("SKILL STAGE "+str(stage)+":\n"+guidance(stage,style)+"\nTASK:\n"+instruction,
                    schema,check,tokens=tokens,writing=writing,system_prompt=SYSTEM)

def enum_schema(name, options):
    return {"type":"object","properties":{name:{"type":"string","enum":list(options)}},"required":[name],"additionalProperties":False}

def category_and_style(topic, check, chosen=""):
    data=ev.styles()
    if chosen in data:return chosen
    for key,item in data.items():
        if key.removeprefix(ev.PREFIX) in topic.casefold() or item["titleEn"].casefold() in topic.casefold() or localized_title(item).casefold() in topic.casefold():
            return key
    stations=tuple(dict.fromkeys(item["station"] for item in data.values()))
    categories={k:ev.CATEGORIES.get(k,k) for k in stations}
    # Ground category in common Mongolian/romanized terms before small-model selection.
    text=latin_to_cyrillic(topic).casefold()+" "+topic.casefold()
    rules=[(r"нарны аймаг|сансар|гараг|одон орон|атом|фотосинтез|эсийн|хими|физик|science|planet|narny aimag|sansar", "06-science-3d"),(r"орлого|санхүү|борлуулалт|эдийн засаг|газрын зураг|business|finance", "05-finance-maps"),(r"түүх|эзэнт|баримтат|history|tuuh","04-documentary"),(r"программ|алгоритм|хиймэл оюун|технологи|code|software|program","03-ai-tech"),(r"бүтээгдэхүүн|танилцуулга|product|launch","01-product-launch")]
    grounded=next((category for pattern,category in rules if re.search(pattern,text) and category in stations),None)
    category=grounded or decide(1,"Pick exactly one category for requested Mongolian video. Categories: "+json.dumps(categories,ensure_ascii=False)+"\nTopic: "+topic[:500],enum_schema("category",stations),check)["category"]
    if category not in stations:raise ValueError("Видео ангиллыг зөв сонгоогүй байна.")
    choices={key:item for key,item in data.items() if item["station"]==category}
    if not choices:raise ValueError("Загварын ангилал хоосон байна.")
    # List every style in the chosen category; all 133 are discoverable.
    # Topic-specific shortlist is semantic, not first-N ordering of the catalog.
    if re.search(r"нарны аймаг|сансар|гараг|одон орон|planet|narny aimag|sansar",text):
        subset={k:v for k,v in choices.items() if re.search(r"space|cosm|solar|orbit|planet",v["titleEn"],re.I)}
        if subset:choices=subset
    options="\n".join(k+" "+localized_title(v)+" | "+v["titleEn"] for k,v in choices.items())
    selected=decide(1,"Select one style ID for the topic. These are allowed:\n"+options+"\nTopic: "+topic[:500],enum_schema("style",choices),check,tokens=96)["style"]
    if selected not in choices:raise ValueError("Загвар танигдсангүй.")
    return selected

def narrate(topic, style, check):
    """Generate one spoken line per beat, not a chat response."""
    minutes=re.search(r"(\d+)\s*(?:минут|min)",topic,re.I)
    count=min(24,max(4,int(minutes[1])*9)) if minutes else 4
    lines=[]
    from explainer_lessons import fact_cards
    facts=fact_cards(topic)
    if facts:
        # Use the model as a director over grounded narration. The immutable fact
        # order is deliberately retained when it rejects an invalid permutation.
        ids=list(range(len(facts)))
        schema={"type":"object","properties":{"hook":{"type":"integer","enum":ids}},"required":["hook"],"additionalProperties":False}
        try:
            hook=decide(2,"Select the index of the best opening fact for this Mongolian video. "
                        +json.dumps(list(enumerate(facts)),ensure_ascii=False),schema,check,style=style,tokens=32)["hook"]
            if type(hook) is int and hook in ids:
                # Preserve the lesson order except for a valid hook.
                return [facts[hook]]+[fact for i,fact in enumerate(facts) if i!=hook]
        except InterruptedError:raise
        except (RuntimeError,ValueError,TypeError,KeyError):pass
        return facts
    # Short per-beat generation keeps the 0.6B model within its capabilities.
    schema={"type":"object","properties":{"line":{"type":"string"}},"required":["line"],"additionalProperties":False}
    for i in range(count):
        purpose="hook" if i==0 else "conclusion" if i==count-1 else "concrete explanation"
        for attempt in range(3):
            check()
            try:
                result=decide(2,"Write ONE new Mongolian Cyrillic sentence of narration. "
                              "Example valid output for a different topic: {\"line\":\"Далай дэлхийн гадаргын ихэнх хэсгийг бүрхдэг.\"}. "
                              "Do not repeat the request or previous lines. Do not copy the example. "
                              "Role: "+purpose+". Original requested topic: "+topic[:450]+"\n"
                              "Previous narration: "+json.dumps(lines[-3:],ensure_ascii=False)+
                              ("\nDifferent words. Actual explanation, not an instruction." if attempt else ""),
                              schema,check,style=style,tokens=150,writing=True)
                line=" ".join(result["line"].split())
                if (6<=len(line)<=155 and len(re.findall(r"[А-Яа-яӨөҮүЁё]",line))>=max(5,len(re.findall(r"[A-Za-z]",line))*2)
                    and line not in lines and line!="Далай дэлхийн гадаргын ихэнх хэсгийг бүрхдэг." and line.casefold().strip(".?!")!=topic.casefold().strip(".?!")
                    and not re.search(r"JSON|schema|өгүүлбэрээр.*тайлбарла|монгол хэлээр.*бич",line,re.I)):
                    lines.append(line);break
            except (KeyError,TypeError,ValueError,RuntimeError):pass
        else:
            raise ValueError("Жижиг local AI давхардсан эсвэл буруу зохиол гаргалаа. Ярих текстээ оруулж дахин оролдоно уу.")
    return lines

def validate_shot(value, line=None):
    if not isinstance(value,dict):raise ValueError("Үзэгдэл буруу байна.")
    fields={"subject":SUBJECTS,"camera":CAMERAS,"world":WORLDS,"effect":EFFECTS,"foley":FOLEY}
    if any(value.get(k) not in choices for k,choices in fields.items()):
        raise ValueError("Үзэгдлийн утга зөвшөөрөгдсөн жагсаалтад байхгүй.")
    shot={k:value[k] for k in fields}
    if line is not None:shot["source"]=line
    return shot

def shots(doc, style, check):
    fields={"subject":SUBJECTS,"camera":CAMERAS,"world":WORLDS,"effect":EFFECTS,"foley":FOLEY}
    schema={"type":"object","properties":{k:{"type":"string","enum":list(v)} for k,v in fields.items()},
            "required":list(fields),"additionalProperties":False}
    result=[]
    subject_rules=[
        (r"нарны аймаг|гараг|дэлхий|сансар|planet|solar|narny aimag","planet"),
        (r"атом|электрон|протон|молекул","atom"),
        (r"ургамал|навч|хлорофилл|фотосинтез","leaf"),
        (r"ус|үүл|уурш","water"), (r"кофе|kofe|coffee","cup"),
        (r"утас|апп","phone"), (r"компьютер|программ|өгөгдөл","computer"),
        (r"барилга|байшин","building"), (r"мөнгө|үнэ|орлого|хямдрал","coins"),
    ]
    for i,scene in enumerate(doc["scenes"]):
        line=scene["subtitle"]
        cached=scene.get("explainerShot")
        if isinstance(cached,dict) and cached.get("source")==line and cached.get("style")==style:
            try:result.append(validate_shot(cached,line));continue
            except ValueError:pass
        blob=latin_to_cyrillic(line).casefold()+" "+line.casefold()
        grounded=next((subject for pattern,subject in subject_rules if re.search(pattern,blob)),None)
        if not grounded:
            topic=latin_to_cyrillic(doc["title"]).casefold()+" "+doc["title"].casefold()
            grounded=next((subject for pattern,subject in subject_rules if re.search(pattern,topic)),None)
        scene_schema=json.loads(json.dumps(schema))
        if grounded:scene_schema["properties"]["subject"]["enum"]=[grounded]
        for attempt in range(2):
            try:
                value=decide(3,"Design one deterministic visual shot about the actual narration. "
                             "Choose a concrete physical subject; do not add unsupported numeric charts. "
                             "Use a different camera and atmosphere when appropriate. "
                             "Topic: "+doc["title"]+"\nNarration: "+line+
                             "\nPrevious shot: "+json.dumps(result[-1] if result else {},ensure_ascii=False),
                             scene_schema,check,style=style,tokens=200)
                checked=validate_shot(value,line)
                if grounded and checked["subject"]!=grounded:raise ValueError("Ungrounded subject")
                result.append(checked);break
            except (KeyError,TypeError,ValueError,RuntimeError):pass
        else:raise ValueError(f"{i+1}-р үзэгдлийг skill-ийн дагуу зохиож чадсангүй.")
    return result

def create_project(topic, script, check, chosen=""):
    from workspace import fresh
    from studio import storyboard
    require()
    topic=" ".join(topic.split())
    if not 1<=len(topic)<=500:raise ValueError("1–500 тэмдэгттэй санаагаа оруулна уу.")
    translated=latin_to_cyrillic(topic)
    if chosen and chosen not in ev.styles():raise ValueError("133 загвараас зөв загвар сонгоно уу.")
    style=category_and_style(topic+" "+translated,check,chosen)
    if script.strip():
        title,text,_=storyboard(topic[:80],script)
        lines=text.splitlines()
    else:
        title=translated[:80]
        lines=narrate(topic+" / "+translated,style,check)
    doc=fresh(title,lines)
    from engine import OFFLINE_VOICE
    doc.update(template=style,templateMode="custom",voice=OFFLINE_VOICE)
    if re.search(r"9\s*[:x]\s*16|шорт|shorts|reels",topic,re.I):
        doc["size"]=[1080,1920]
    elif re.search(r"16\s*[:x]\s*9",topic,re.I):
        doc["size"]=[1920,1080]
    for scene,shot in zip(doc["scenes"],shots(doc,style,check)):
        scene["explainerShot"]={**shot,"style":style}
        scene["effect"]=shot["effect"]
    return doc

def translate_caption(text, check):
    """Skill-stage 2 translation only, guarded against repeated source or invented numbers."""
    schema={"type":"object","properties":{"text":{"type":"string"}},"required":["text"],"additionalProperties":False}
    text=" ".join(text.split())
    if not text or len(text)>280:raise ValueError("Caption too long for local translation")
    result=rt.infer("SKILL STAGE 2: Translate this video caption from English to natural Mongolian Cyrillic. "
                    "Preserve all numbers and names; no explanation. Example: Solar system -> Нарны аймаг. "
                    "A green leaf -> Ногоон навч. Source: "+text,
                    schema,check,tokens=192,writing=True,system_prompt=SYSTEM)
    translated=" ".join(result["text"].split())
    if (not 2<=len(translated)<=170 or not re.search(r"[А-Яа-яӨөҮүЁё]",translated)
        or translated.casefold()==text.casefold()
        or len(re.findall(r"[A-Za-z]",translated))>len(re.findall(r"[А-Яа-яӨөҮүЁё]",translated))
        or re.findall(r"\d+(?:[.,]\d+)?",text)!=re.findall(r"\d+(?:[.,]\d+)?",translated)):
        raise ValueError("Unreliable local caption translation")
    return translated

def fingerprint():
    _,text,_=skill_source()
    return hashlib.sha256(text.encode()).hexdigest()
