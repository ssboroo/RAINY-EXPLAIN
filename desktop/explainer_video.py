"""Offline Explainer Video adapter. A local LLM selects data, never executable code."""
import json
import base64
import io
from functools import lru_cache
import re
import shutil
import tempfile
import wave
import math
from pathlib import Path
import local_runtime as rt
from template_mn import localized_title,localized_demo_title,localized_tagline

ROOT = rt.ROOT / "explainer-video"
PREFIX = "explainer:"
AUTO = PREFIX + "auto"
CATEGORIES = {"01-product-launch":"Бүтээгдэхүүн", "02-viral-shorts":"Богино видео", "03-ai-tech":"AI ба технологи", "04-documentary":"Баримтат", "05-finance-maps":"Бизнес ба газрын зураг", "06-science-3d":"Шинжлэх ухаан", "07-courses-books":"Боловсрол", "08-creative-brand":"Уран бүтээл"}

def styles():
    result = {}
    for file in (ROOT / "styles").glob("*/style.json"):
        item = json.loads(file.read_text(encoding="utf8"))
        key = item["id"]
        if key == file.parent.name and re.fullmatch(r"[a-z0-9-]+", key) and (file.parent/"demo/index.html").is_file():
            result[PREFIX+key] = item
    return dict(sorted(result.items(), key=lambda row: row[1]["order"]))

def ready():
    return (len(styles()) == 133 and (ROOT/"skills/explainer-video/SKILL.md").is_file()
            and (ROOT/"node_modules/three/build/three.module.js").is_file()
            and (ROOT/"node_modules/playwright-core/package.json").is_file()
            and bool(rt.NODE.is_file() or (not rt.FROZEN and shutil.which("node"))))

@lru_cache(maxsize=150)
def thumbnail(style_id):
    # Use the first actual frame of the pinned upstream visual rather than an
    # invented placeholder. Downsample once to keep the offline gallery small.
    try:
        from PIL import Image
        path=ROOT/"docs/cards"/(style_id+".webp")
        with Image.open(path) as image:
            image.seek(min(2,getattr(image,"n_frames",1)-1))
            frame=image.convert("RGB")
            frame.thumbnail((170,96),Image.Resampling.LANCZOS)
            out=io.BytesIO()
            frame.save(out,format="JPEG",quality=78,optimize=True)
        return "data:image/jpeg;base64,"+base64.b64encode(out.getvalue()).decode("ascii")
    except (OSError,ValueError,EOFError,ImportError):
        return ""

def catalog():
    from explainer_localization import narration_cues
    return [dict(id=key,name=localized_title(item),category=CATEGORIES.get(item["station"],"Монгол тайлбар"),
                 format="16:9 / 9:16 · 1080p",size=[1920,1080],blurb=localized_tagline(item),
                 scenes=1,recipe="explainer-video",accent=item["palette"][0],license="MIT",
                 thumbnail=thumbnail(item["id"]),exactNarration=narration_cues(item)[1])
            for key,item in styles().items()]

def choose(doc, check):
    items = styles()
    selected = doc.get("template")
    if selected in items:
        return selected
    if not items:
        raise ValueError("Explainer Video суулгааг шалгана уу.")
    # Shortlist by semantic cues; local Qwen receives category-aware metadata, not 133 full prompts.
    text = (doc["title"]+" "+" ".join(s["subtitle"] for s in doc["scenes"])).casefold()
    groups = [
      ("атом сансар физик шинжлэх science space atom", "science"),
      ("түүх улс газрын зураг history map", "map"),
      ("орлого бизнес мөнгө finance business", "business"),
      ("апп программ бүтээгдэхүүн технологи app software product", "product"),
      ("хичээл сурах боловсрол education lesson", "education"),
    ]
    hints = [tag for words,tag in groups if any(w in text for w in words.split())]
    def score(item):
        blob = (item["stationTitleEn"]+" "+item["titleEn"]+" "+" ".join(item.get("bestForEn",[]))).casefold()
        return sum(tag in blob for tag in hints)
    ranked = sorted(items, key=lambda k: -score(items[k]))[:18]
    schema = {"type":"object","properties":{"style":{"type":"string","enum":ranked}},
              "required":["style"],"additionalProperties":False}
    prompt = ("Монгол кирилл эсвэл латин сэдэвт тохирох дүрслэлийн загвар сонго. "
              "Choose one style ID; never generate code. Topic: "+text[:800]+"\n"+
              "\n".join(k+" "+items[k]["titleEn"]+" "+items[k]["stationTitleEn"] for k in ranked))
    if rt.installed_model():
        try:
            result=rt.infer(prompt,schema,check,tokens=96)["style"]
            if result in ranked:return result
        except InterruptedError:
            raise
        except (ValueError,RuntimeError,KeyError,TypeError,OSError):
            check()
    return ranked[0]

def demo_project(key):
    from workspace import fresh
    from explainer_localization import narration_cues
    from engine import OFFLINE_VOICE
    item=styles()[key]
    cues,exact=narration_cues(item)
    lines=[]
    from studio import storyboard
    title=localized_demo_title(item)[:80]
    for cue in cues:
        _,split,_=storyboard(title,cue["text"])
        lines.extend(split.splitlines())
    doc=fresh(title,lines)
    doc.update(template=key,templateMode="localized",voice=OFFLINE_VOICE)
    return doc

VISUALS = ("orbit","flow","chart","phone","product","route","waves","particles","action","coffee")

def direct(doc, style, check):
    item=styles()[style]
    result=[s["effect"] for s in doc["scenes"]]
    if not rt.installed_model():return result
    guide=(ROOT/"styles"/item["id"]/"STYLE.md").read_text(encoding="utf8")[:750]
    skill=(ROOT/"skills/explainer-video/SKILL.md").read_text(encoding="utf8")
    start=skill.find("### Step 3")
    rules=skill[start:start+1100]
    for start in range(0,len(result),4):
        chunk=doc["scenes"][start:start+4]
        schema={"type":"object","properties":{"effects":{"type":"array","minItems":len(chunk),"maxItems":len(chunk),"items":{"type":"string","enum":list(VISUALS)}}},"required":["effects"],"additionalProperties":False}
        prompt=("Use this explainer skill and style guidance to select a visual for each Mongolian caption. Keep facts and narration unchanged. Return JSON only. No code.\n"+rules+"\n"+guide+"\n"+json.dumps([s["subtitle"] for s in chunk],ensure_ascii=False))
        try:
            choices=rt.infer(prompt,schema,check,tokens=128)["effects"]
            if len(choices)==len(chunk) and all(v in VISUALS for v in choices):
                result[start:start+len(chunk)]=choices
        except InterruptedError:
            raise
        except (ValueError,RuntimeError,KeyError,TypeError,OSError):
            check()
    return result

def style_family(item):
    title=(item.get("titleEn","")+" "+" ".join(item.get("tech",[]))).casefold()
    for key,pattern in (
        ("map",r"cartograph|map|atlas|topographic"),
        ("data",r"chart|metric|data poster|scoreboard|bar chart|ranking"),
        ("editorial",r"paper|halftone|editorial|ink|storybook|dossier"),
        ("vector",r"flat vector|stick|doodle|whiteboard|vector animation"),
        ("kinetic",r"kinetic|typography|poster|manifesto"),
        ("interface",r"terminal|command|code diff|screen|app showcase|bento"),
    ):
        if re.search(pattern,title):return key
    return "physical"

def payload(doc, lengths, style, effects=None, shots=None, repair=0):
    item = styles()[style]
    # The original demo is distinct from a new user-authored film. Custom films
    # use the selected style's palette/category and Rainy's validated narration.
    return dict(title=doc["title"], id=item["id"], palette=item["palette"],
                station=item["station"], order=item["order"], captions=doc["captions"], repair=repair, tech=item.get("tech",[]), family=style_family(item),
                scenes=[dict(title=s["title"], text=s["subtitle"], metric=s.get("metric",""), effect=(effects or [x["effect"] for x in doc["scenes"]])[i], frames=n, shot=shots[i] if shots else None)
                        for i,(s,n) in enumerate(zip(doc["scenes"],lengths))])

def run_render(target, path, size, work, check, audio=None, duration=None):
    node=str(rt.NODE) if rt.NODE.is_file() else shutil.which("node")
    aspect="9:16" if size[1]>size[0] else "16:9"
    cmd=[node,str(ROOT/"core/render/render-video.mjs"),str(target),"--aspect",aspect,
         "--scale",str(min(size)/1080),"--fps","30","--out",str(path)]
    if audio:cmd+=["--audio",str(audio)]
    if duration is not None:cmd+=["--duration",str(duration)]
    rt.execute(cmd,work,check,timeout=3600,logname="explainer-render.log")

def master_audio(track,lengths,shots,work,check):
    import sys
    from engine import encoder
    python=str(rt.PYTHON) if rt.PYTHON.is_file() else sys.executable
    elapsed=0
    events=[]
    for count,shot in zip(lengths,shots):
        if shot["foley"]!="none":
            events.append({"t":elapsed/30,"sfx":shot["foley"],"gain":0.10})
        elapsed+=count
    seconds=sum(lengths)/30
    eventfile=work/"events.json"
    eventfile.write_text(json.dumps(events),encoding="utf8")
    raw=work/"master-raw.wav"
    master=work/"master.wav"
    script=ROOT/"core/audio/mix_master.py"
    # Embedded Windows Python uses an isolated ._pth; explicitly mount only the
    # trusted sibling directory so mix_master can import synth_audio.
    runner="import runpy,sys,pathlib; script=sys.argv[1]; sys.path.insert(0,str(pathlib.Path(script).parent)); sys.argv=sys.argv[1:]; runpy.run_path(script,run_name='__main__')"
    rt.execute([python,"-c",runner,str(script),"--duration",str(seconds),
                "--bgm","none","--voice",str(track),"--voice-offset","0",
                "--events-json",str(eventfile),"--out",str(raw)],work,check,timeout=300,logname="master.log")
    rt.execute([encoder(),"-y","-v","error","-i",str(raw),"-af",f"atrim=end_sample={sum(lengths)*1600},apad=whole_len={sum(lengths)*1600}","-ar","48000","-ac","2",str(master)],work,check,timeout=120,logname="master-trim.log")
    return master


def machine_translate_template(choice,work,check):
    """Attempt complete on-device source-cue translation where curated text is unavailable.

    The fallback never masquerades as a verified exact source translation.
    """
    from explainer_director import translate_caption
    from explainer_localization import narration_cues
    item=styles()[choice]
    if narration_cues(item)[1] or not rt.installed_model():return None
    node=str(rt.NODE) if rt.NODE.is_file() else shutil.which("node")
    metadata=work/"source-meta.json"
    inspect=Path(__file__).with_name("web")/"template_meta.mjs"
    try:
        rt.execute([node,str(inspect),str(ROOT),item["id"],str(metadata)],work,check,timeout=90,logname="source-meta.log")
        data=json.loads(metadata.read_text("utf8"))
        duration=float(data["duration"])
        cues=[c for c in data["captions"] if c.get("text") and 0<=c["start"]<c["end"]<=duration+.1]
        overlay=False
        if not cues and data.get("narration"):
            chunks=[x.strip() for x in re.split(r"(?<=[.!?])\s+",data["narration"]) if x.strip()]
            if not chunks or len(chunks)>24:return None
            words=[max(1,len(t.split())) for t in chunks]
            total=sum(words)
            elapsed=0
            cues=[]
            for text,w in zip(chunks,words):
                cues.append({"start":duration*elapsed/total,"end":duration*(elapsed+w)/total,"text":text})
                elapsed+=w
            overlay=True
        if not cues or len(cues)>30:return None
        result=[]
        for c in cues:
            check()
            source=c["text"]
            result.append({"start":c["start"],"end":min(duration,c["end"]),
                           "source":source,"text":translate_caption(source,check)})
        if len(set(c["text"] for c in result))!=len(set(c["source"] for c in result)):return None
        return {"cues":result,"overlay":overlay}
    except InterruptedError:raise
    except (ValueError,RuntimeError,OSError,KeyError,TypeError,AttributeError):
        check()
        return None


def timed_mongolian_voice(doc,cues,seconds,work,check):
    """Fit authored Mongolian narration to original scene timings, with no network TTS."""
    from engine import audio,encoder,OFFLINE_VOICE,RECORD_VOICE,stamp
    sample_rate=48000
    n=round(seconds*sample_rate)
    result=bytearray(n*4)
    folder=work/"dub"
    folder.mkdir()
    speaker=doc.get("voice",OFFLINE_VOICE)
    if not OFFLINE_VOICE<=speaker<RECORD_VOICE:speaker=OFFLINE_VOICE
    subtitles=[]
    for i,cue in enumerate(cues):
        check()
        start=max(0,round(float(cue["start"])*sample_rate))
        end=min(n,round(float(cue["end"])*sample_rate))
        if end<=start:continue
        clip=audio(folder,i,cue["text"],speaker,doc["speed"],"",doc.get("profile","neutral"),doc.get("pitch",0))
        with wave.open(str(clip),"rb") as src:
            count=src.getnframes()
            rate=src.getframerate()
        target=end-start
        ratio=max(1.0,(count/rate)/(target/sample_rate))
        filters=[]
        while ratio>2:
            filters.append("atempo=2")
            ratio/=2
        if ratio>1.001:filters.append(f"atempo={ratio:.8f}")
        filters += [f"apad=whole_len={target}",f"atrim=end_sample={target}"]
        fitted=folder/f"fit{i}.wav"
        rt.execute([encoder(),"-nostdin","-y","-v","error","-i",str(clip),"-af",",".join(filters),
                    "-ar","48000","-ac","2","-c:a","pcm_s16le",str(fitted)],work,check,timeout=120,logname=f"dubfit-{i}.log")
        with wave.open(str(fitted),"rb") as src:
            data=src.readframes(target)
        # All authored cues are sequential. Preserve the exact visual duration.
        result[start*4:start*4+len(data)]=data
        subtitles.append(f"{len(subtitles)+1}\n{stamp(start/sample_rate)} --> {stamp(end/sample_rate)}\n{cue['text']}\n\n")
    voice=work/"voice.wav"
    with wave.open(str(voice),"wb") as dst:
        dst.setparams((2,2,sample_rate,0,"NONE",""))
        dst.writeframes(result)
    captions=work/"captions.srt"
    captions.write_text("".join(subtitles),encoding="utf-8-sig")
    return voice,captions


def render(doc, path, prepared, check, progress, demo=False):
    from engine import install,mix_audio
    if not ready():raise ValueError("Explainer Video 133 загварын суулгац дутуу байна.")
    from explainer_director import category_and_style, shots as plan_shots, require
    if demo:
        choice=doc.get("template")
        if choice not in styles():raise ValueError("Монголчилсон 133 загвараас нэгийг сонгоно уу.")
    else:
        require()
        choice=category_and_style(doc["title"]+" "+" ".join(s["subtitle"] for s in doc["scenes"][:3]),check,doc.get("template",""))
    folder,lengths=prepared if prepared else (None,None)
    path=Path(path).resolve()
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        work=Path(tmp)
        output=work/"film.mp4"
        if demo:
            # Never expose the English original. Localize a private copy, so
            # upstream geometry, camera, timeline and relative assets stay intact.
            from explainer_localization import prepare_localized_demo
            dynamic=machine_translate_template(choice,work,check)
            item=styles()[choice]
            seconds=round(float(item.get("duration",24))*30)/30
            node=str(rt.NODE) if rt.NODE.is_file() else shutil.which("node")
            progress(10)
            for attempt in range(3):
                target,coverage=prepare_localized_demo(ROOT,choice,work/f"qa-{attempt}",dynamic=dynamic,repair=attempt)
                try:
                    rt.execute([node,str(ROOT/"core/render/readcheck.mjs"),str(target),"--aspect","both"],work,check,timeout=300,logname=f"localized-qa-{attempt}.log")
                    break
                except InterruptedError:raise
                except RuntimeError:
                    check()
                    if attempt==2:raise
            voice,captions=timed_mongolian_voice(doc,coverage["narration"],seconds,work,check)
            master=master_audio(voice,[round(seconds*30)],[{"foley":"none"}],work,check)
            progress(35)
            run_render(target,output,doc["size"],work,check,master,seconds)
            files=[(voice,path.with_suffix(".wav")),(captions,path.with_suffix(".srt"))]
        else:
            # SKILL steps 3–5: structured visual authoring, dual-aspect visual QA,
            # then frame-accurate Foley and -14 LUFS mastering.
            plan=plan_shots(doc,choice,check)
            source=Path(__file__).with_name("web")/"explainer_scene.html"
            target=work/"index.html"
            node=str(rt.NODE) if rt.NODE.is_file() else shutil.which("node")
            for attempt in range(3):
                data=json.dumps(payload(doc,lengths,choice,[v["effect"] for v in plan],shots=plan,repair=attempt),ensure_ascii=False).replace("<","\\u003c")
                target.write_text(source.read_text("utf8").replace("/*RAINY_PAYLOAD*/",data),encoding="utf8")
                try:
                    rt.execute([node,str(ROOT/"core/render/readcheck.mjs"),str(target),"--aspect","both"],work,check,timeout=300,logname=f"explainer-qa-{attempt}.log")
                    break
                except InterruptedError:raise
                except RuntimeError:
                    check()
                    if attempt==2:raise
            progress(30)
            track=mix_audio(folder,lengths,doc["music"],doc["volume"])
            master=master_audio(track,lengths,plan,work,check)
            run_render(target,output,doc["size"],work,check,master,sum(lengths)/30)
            # Provide the original narration and subtitle alongside the MP4.
            shutil.copyfile(folder/"dub.wav",work/"voice.wav")
            shutil.copyfile(folder/"dub.srt",work/"captions.srt")
            files=[(work/"voice.wav",path.with_suffix(".wav")),(work/"captions.srt",path.with_suffix(".srt"))]
        check()
        install(files+[(output,path)],work)
    progress(100)
