"""Local desktop bindings. No listening socket, remote page or model-supplied script."""
import asyncio
from collections import OrderedDict
import http.client
import json
import os
import re
import shutil
import tempfile
import threading
import wave
from array import array
from pathlib import Path
from tkinter import filedialog as fd, messagebox
import tkinter as tk

import creative_engine as creative
from director import MODES
import scene58, objects3d, autodirect, orchestration, generation
import pro
import explainer_video
VIDEO_MODES=("explainer-video","explainer-demo","auto-film",*MODES,"mp4","motion-canvas","code2video","manim","givemotion","hyperframes")
from media_assets import PICTURES, CLIPS, LAYERS, layer_settings, composite, proxy
from neural import VOICE_PROFILES
from engine import RECORD_VOICE, audio, VOICES, DEFAULT_VOICE, OFFLINE_VOICE, FORMATS, assemble, check_lines, mix_audio, render
from glyphs import MASKS
from studio import storyboard

ORIGIN = "https://rainy.invalid/"
AUDIO = (".wav", ".mp3", ".m4a", ".flac", ".ogg")
def blank():
    return dict(title="Шинэ төсөл", size=list(next(iter(FORMATS.values()))), voice=OFFLINE_VOICE, speed=100,
                volume=14, music="", fade=12, captions=True, pitch=0, profile="neutral", pause=10,
                voiceSchema=3, scenes=[])


def fresh(title, lines):
    return dict(title=title, size=list(next(iter(FORMATS.values()))), voice=DEFAULT_VOICE, speed=100,
                volume=14, music="", fade=12, captions=True, pitch=0, profile="neutral", pause=10,
                voiceSchema=3, scenes=creative.heuristic_plan(title, lines))


def normalize(doc):
    scenes = doc["scenes"]
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 60:
        raise ValueError("1–60 үзэгдэл шаардлагатай.")
    plan = creative.validate_plan(doc, len(scenes))
    lines = [s["subtitle"].strip() for s in plan]
    if any(not line or len(line.splitlines()) != 1 for line in lines):
        raise ValueError("Хэсэг бүрд нэг мөр яриа оруулна уу.")
    check_lines("\n".join(lines))
    title = doc["title"].strip()
    if not 1 <= len(title) <= 80:
        raise ValueError("Гарчигт 1–80 тэмдэгт бичнэ үү.")
    clean = fresh(title, lines)
    for key, choices in (("speed", range(75,131,5)), ("voice", range(len(VOICES))),
                         ("volume", range(41)), ("fade", (0,6,12,24)),
                         ("pitch",range(-4,5)), ("pause",(0,6,10,15,24,30))):
        value = doc.get(key, clean[key])
        if type(value) is not int or value not in choices:
            raise ValueError("Төслийн тохиргоо буруу байна.")
        clean[key] = RECORD_VOICE if key=="voice" and value==3 and doc.get("voiceSchema") not in (2, 3) else (
            DEFAULT_VOICE if key=="voice" and value not in range(len(VOICES)) else value)
    clean["profile"]=doc.get("profile","neutral")
    if clean["profile"] not in VOICE_PROFILES:
        raise ValueError("Уншлагын горим буруу байна.")
    if tuple(doc["size"]) not in FORMATS.values():
        raise ValueError("Видеоны хэмжээ буруу байна.")
    clean.update(size=doc["size"], captions=bool(doc.get("captions",True)), music=doc.get("music",""))
    if doc.get("templateMode") in ("localized","custom"):clean["templateMode"]=doc["templateMode"]
    for key in ("template","recipe","mood"):
        value=doc.get(key)
        if isinstance(value,str) and value.strip():
            clean[key]=value.strip()[:80]
    for i, scene in enumerate(plan):
        scene["subtitle"] = lines[i]
        if scenes[i].get("explainerShot"):
            from explainer_director import validate_shot
            shot=scenes[i]["explainerShot"]
            if isinstance(shot,dict) and shot.get("source")==lines[i] and shot.get("style")==clean.get("template"):
                scene["explainerShot"]={**validate_shot(shot,lines[i]),"style":shot["style"]}
        for field in ("visualPrompt","aiReading"):
            value=scenes[i].get(field,"")
            if not isinstance(value,str) or len(value)>500:
                raise ValueError("Дүрслэлийн тайлбар эсвэл яриа хэт урт байна.")
            if value.strip():scene[field]=value.strip()
        if scenes[i].get('action58') in ('still','spin','rise','fall','drive','fly'):scene['action58']=scenes[i]['action58']
        if scenes[i].get('camera'):scene['camera']=scene58.keys(scenes[i]['camera'])
        if scenes[i].get('environment') in objects3d.PRESETS[1:-1]:scene['environment']=scenes[i]['environment']
        if scenes[i].get('vectors'):
            from rainy_mcp import vectors
            scene['vectors']=vectors(scenes[i]['vectors'])
        if scenes[i].get("aiArt") is True:scene["aiArt"]=True
        scene["icon"] = clean["scenes"][i]["icon"]
        scene.update(layer_settings(scenes[i]))
        scene.update(pro.settings(scenes[i]))
        extras=scenes[i].get('underlays',[])
        if not isinstance(extras,list) or len(extras)>4:raise ValueError('Дөрвөн арын давхарга зөвшөөрнө.')
        scene['underlays']=[]
        for item in extras:
            layer=dict(layer_settings(item),**pro.settings(item))
            if not (layer['asset'] or layer['symbol']):raise ValueError('Арын зураг сонгоно уу.')
            if layer['asset'] and Path(layer['asset']).suffix.lower() not in PICTURES:raise ValueError('Арын давхаргад зураг сонгоно уу.')
            scene['underlays'].append(layer)
        choice=scenes[i].get("model3d","auto")
        if choice not in objects3d.PRESETS:raise ValueError("3D загвараа шалгана уу.")
        scene.update(model3d=choice,parts=objects3d.validate(scenes[i].get("parts",[])))
        if choice=="custom" and not scene["parts"]:raise ValueError("3D эд анги оруулаагүй байна.")
        renderer=scenes[i].get("renderer","")
        if renderer not in ("",*orchestration.ENGINES):raise ValueError("Хөдөлгүүрээ шалгана уу.")
        if renderer:scene["renderer"]=renderer
        speaker=scenes[i].get("speaker",-1)
        if speaker==3 and doc.get("voiceSchema") not in (2, 3):
            speaker=RECORD_VOICE
        if type(speaker) is not int or not -1<=speaker<len(VOICES):
            raise ValueError("Үзэгдлийн дотоод хоолой буруу байна.")
        scene["speaker"]=-1 if speaker not in range(len(VOICES)) else speaker
        read_as=scenes[i].get("readAs","").strip()
        if read_as:
            if len(read_as.splitlines())!=1:raise ValueError("Дуудлагыг нэг мөрөнд оруулна уу.")
            check_lines(read_as)
        scene["readAs"]=read_as
        for field in ("picture","record"):
            scene[field] = scenes[i].get(field,"")
    clean["scenes"] = plan
    return clean


def read_project(path):
    raw = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".txt":
        title,text,_ = storyboard(path.stem[:80],raw)
        return fresh(title,text.splitlines())
    data = json.loads(raw)
    if path.suffix.lower() == ".json":
        sections = data["sections"]
        lines = [line for scene in sections for line in scene["lecture_lines"]]
        title,text,_ = storyboard(str(data.get("topic") or sections[0]["title"])[:80], "\n".join(lines))
        return fresh(title,text.splitlines())
    if "scenes" not in data:  # 3.0 project with indexed media
        doc = fresh(data["title"],check_lines(data["text"]))
        doc.update(size=list(FORMATS.get(data.get("aspect"),doc["size"])),fade=data.get("transition",12))
        for key in ("voice","speed","volume","music"):
            if key in data:
                doc[key] = data[key]
        for i,scene in enumerate(doc["scenes"]):
            for field in ("picture","record"):
                scene[field] = data.get(field+"s",{}).get(str(i),"")
        data = doc
    if data.get("voiceSchema")!=3:
        voice=data.get("voice", DEFAULT_VOICE)
        if data.get("voiceSchema")!=2:
            voice=6 if voice==3 else voice
            for scene in data.get("scenes") or []:
                if scene.get("speaker")==3:
                    scene["speaker"]=6
        data["voice"]=_schema3_voice(voice)
        data["voiceSchema"]=3
        for scene in data.get("scenes") or []:
            speaker=scene.get("speaker",-1)
            scene["speaker"]=-1 if speaker==-1 else _schema3_voice(speaker)
    elif data.get("voice",0) not in range(len(VOICES)):
        data["voice"] = DEFAULT_VOICE
    return normalize(data)


def _schema3_voice(value):
    if value==6:
        return RECORD_VOICE
    if isinstance(value,int) and 0<=value<=5:
        return value+2
    if isinstance(value,int) and value in range(len(VOICES)):
        return value
    return DEFAULT_VOICE


def voice_for(doc,scene):
    speaker=scene.get("speaker",-1)
    return doc["voice"] if speaker==-1 else speaker


def clip_key(doc,scene):
    speaker=voice_for(doc,scene)
    value=scene.get("readAs") or scene["subtitle"]
    if speaker==RECORD_VOICE and scene.get("aiReading") and scene["aiReading"]!=value.strip():
        raise ValueError("Яриа өөрчлөгдсөн байна. Дуу цэснээс өөрийн AI хоолойгоор дахин уншуулна уу.")
    if speaker==RECORD_VOICE:
        p=Path(scene.get("record",""))
        if not p.is_file():
            raise ValueError("Өөрийн бичлэг сонгосон үзэгдэлд дуу оруулна уу.")
        value=(str(p),p.stat().st_mtime_ns,p.stat().st_size)
    tone=scene.get("tone",9)
    return (speaker,value,scene.get("rate") or doc["speed"],doc.get("pitch",0) if tone==9 else tone,
            doc.get("profile","neutral"),scene.get("gain",100),scene.get("cue",0))


def audio_key(doc):
    return (doc.get("pause",10),tuple((s["subtitle"],clip_key(doc,s)) for s in doc["scenes"]))


def peaks(path):
    with wave.open(str(path),"rb") as w:
        count = max(1,w.getnframes()//96)
        result = []
        for _ in range(96):
            samples = array("h",w.readframes(count))
            result.append(round(max(map(abs,samples),default=0)/32768,3))
        return result


class Session:
    def __init__(self, root):
        self.root = Path(root)
        self.allowed = set()
        self.reference=None
        self.stop = threading.Event()
        self.progress = 0
        self.busy = False
        self.cached = None
        self.track = None
        self.version = 0
        self.samples=OrderedDict()
        self.sample=None
        self.sample_id=0
        self.proxies={}
        self.clips={}

    def check(self):
        if self.stop.is_set():
            raise InterruptedError("Цуцлагдлаа.")

    def progress_to(self, n):
        self.progress = int(n)

    def permit(self, path, formats):
        if not path:
            return
        p = Path(path)
        if (not p.is_absolute() or str(p).startswith(("//","\\"))
                or p.suffix.lower() not in formats or not p.is_file()):
            raise ValueError("Дотоод медиа файлаа шалгана уу. " + p.name)
        self.allowed.add(str(p.resolve()))

    def validate(self, doc):
        if not isinstance(doc, dict) or not doc.get("scenes"):
            raise ValueError("Эхлээд үзэгдэл нэмнэ үү.")
        doc = normalize(doc)
        for name in [doc["music"], *(u["asset"] for s in doc["scenes"] for u in s["underlays"]), *(s[k] for s in doc["scenes"] for k in ("picture","record","asset"))]:
            if name and (str(name).startswith(("//","\\")) or str(Path(name).resolve()) not in self.allowed):
                raise ValueError("Медиа файлаа дахин сонгоно уу.")
        return doc

    def clip(self,doc,index):
        scene=doc["scenes"][index]
        key=clip_key(doc,scene)
        if key not in self.samples:
            self.check()
            folder=Path(tempfile.mkdtemp(dir=self.root))
            try:
                part=audio(folder,0,scene.get("readAs") or scene["subtitle"],key[0],
                           key[2],scene.get("record",""),key[4],key[3])
                pro.mix(part,key[5],key[6])
                self.check()
                self.samples[key]=part
            except Exception:
                shutil.rmtree(folder,ignore_errors=True)
                raise
            for raw in folder.glob("raw*"):
                raw.unlink(missing_ok=True)
            if len(self.samples)>96:
                _,old=self.samples.popitem(last=False)
                shutil.rmtree(old.parent,ignore_errors=True)
        self.samples.move_to_end(key)
        return self.samples[key]

    def preview_voice(self,doc,index):
        self.sample=self.clip(doc,index)
        self.sample_id+=1
        with wave.open(str(self.sample),"rb") as w:
            return dict(url=f"voice/{self.sample_id}.wav",seconds=w.getnframes()/48000,
                        peaks=peaks(self.sample))

    def visual(self,name):
        p=Path(name)
        if str(name).startswith(("//",chr(92))) or str(p.resolve()) not in self.allowed or p.suffix.lower() not in LAYERS:
            raise ValueError("Медиа файлаа сонгоно уу.")
        if p.suffix.lower() in PICTURES:
            return creative.picture_data(name)
        stamp=(name,p.stat().st_size,p.stat().st_mtime_ns)
        if stamp not in self.proxies:
            dest=self.root/f"video{len(self.proxies)}.webm"
            proxy(p,dest,self.check)
            key=f"clips/{dest.name}"
            self.proxies[stamp]=key
            self.clips[key]=dest
        return self.proxies[stamp]

    def prepare(self, doc, preview):
        key = audio_key(doc)
        lines = [s["subtitle"] for s in doc["scenes"]]
        if not self.cached or self.cached[0] != key:
            folder = Path(tempfile.mkdtemp(dir=self.root))
            try:
                def supply(index):
                    part=folder/f"dub{index}.wav"
                    shutil.copyfile(self.clip(doc,index),part)
                    return part
                lengths = assemble(folder,lines,doc["voice"],doc["speed"],
                                   {i:s.get("record","") for i,s in enumerate(doc["scenes"])},
                                   lambda n:self.progress_to(n*(3.8 if preview else 1)),self.check,
                                   clip_provider=supply,pause=doc.get("pause",10))
                self.check()
            except Exception:
                shutil.rmtree(folder,ignore_errors=True)
                raise
            if self.cached:
                shutil.rmtree(self.cached[1],ignore_errors=True)
            self.cached = key,folder,lengths
        _,folder,lengths = self.cached
        if not preview:
            return folder,lengths
        self.track = mix_audio(folder,lengths,doc["music"],doc["volume"])
        self.check()
        self.version += 1
        return dict(lengths=lengths, audio=f"mix/{self.version}.wav",
                    peaks=[peaks(folder/f"dub{i}.wav") for i in range(len(lines))])

    def preview(self,doc,kind,index):
        if kind not in VIDEO_MODES:raise ValueError("Хөдөлгүүрээ сонгоно уу.")
        if index is not None:
            if type(index) is not int or not 0<=index<len(doc['scenes']):raise ValueError("Үзэгдлээ сонгоно уу.")
            doc=dict(doc,scenes=[doc['scenes'][index]])
        height=doc.get("previewSize",360)
        if height not in (360,720,1080):raise ValueError("Урьдчилж харах хэмжээг шалгана уу.")
        doc=dict(doc,size=[2*round(n*height/min(doc['size'])/2) for n in doc['size']])
        with tempfile.TemporaryDirectory(dir=self.root) as tmp:
            root=Path(tmp)
            mp4=root/'preview.mp4'
            self.export(doc,mp4,kind)
            self.check()
            return self.playable(mp4)

    def playable(self,mp4):
        from engine import encoder
        import local_runtime
        root=mp4.parent
        key='clips/preview-'+os.urandom(8).hex()+'.webm'
        output=self.root/Path(key).name
        local_runtime.execute([encoder(),'-v','error','-i',str(mp4),'-c:v','libvpx','-deadline','realtime',
             '-cpu-used','6','-b:v','5000k','-g','30','-c:a','libopus','-b:a','96k',str(output)],root,self.check)
        for old in list(self.clips):
            if old.startswith('clips/preview-'):
                try:self.clips.pop(old).unlink(missing_ok=True)
                except OSError:pass
        self.clips[key]=output
        return key

    def export(self,doc,path,kind):
        import licensing6
        licensing6.enforce()
        if kind=="explainer-demo":
            explainer_video.render(doc,path,None,self.check,self.progress_to,demo=True)
            return path.name
        layers=any(s.get("underlays") or s.get("asset") or s.get("symbol") for s in doc["scenes"])
        if layers and kind in VIDEO_MODES:
            with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                base=Path(tmp)/"base.mp4"
                self.export_base(doc,base,kind,lambda n:self.progress_to(n*.85))
                self.check()
                self.progress_to(87)
                composite(base,path,doc["scenes"],self.cached[2],doc["size"],self.check)
                self.progress_to(100)
                return path.name
        return self.export_base(doc,path,kind,self.progress_to)

    def export_base(self, doc, path, kind, progress):
        scenes = doc["scenes"]
        lines = [s["subtitle"] for s in scenes]
        photos = {i:s["picture"] for i,s in enumerate(scenes) if s.get("picture")}
        opts = dict(pictures=photos,size=doc["size"],transition=doc["fade"],captions=doc["captions"])
        if kind == "html":
            lengths = self.cached[2] if self.cached and self.cached[0] == audio_key(doc) else None
            creative.export_canvas_html(path,doc["title"],lines,scenes,lengths=lengths,**opts)
        else:
            prepared = self.prepare(doc,False)
            if kind=="auto-film" and doc.get("template","").startswith(explainer_video.PREFIX):
                explainer_video.render(doc,path,prepared,self.check,progress)
            elif kind=="auto-film":
                for scene in scenes:
                    if not scene.get("renderer"):scene["renderer"]=orchestration.route(scene)
                modes={s["renderer"] for s in scenes}
                if len(modes)==1:
                    return self.export_base(doc,path,modes.pop(),progress)
                orchestration.combine(path,doc,prepared,self.check,progress)
            elif kind in ("explainer-video","explainer-demo"):
                explainer_video.render(doc,path,prepared,self.check,progress,demo=kind=="explainer-demo")
            elif kind in ("manim","hyperframes","givemotion","code2video"):
                from interchange import external_render
                external_render(kind,path,doc,prepared,self.check,progress)
            elif kind == "zip":
                from interchange import export_projects
                export_projects(path,doc,prepared,self.check)
            else:
                render(path,doc["title"],lines,"auto",doc["voice"],doc["speed"],{},
                       progress,self.stop.is_set,canvas_plan=scenes,prepared=prepared,director_mode=MODES.get(kind,0),motion=(kind=="motion-canvas"),
                       music=doc["music"],volume=doc["volume"],**opts)
        return path.name

    def dialog(self, action, **options):
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost",True)
        try:
            return action(parent=root,**options)
        finally:
            root.destroy()

    def open(self, kind):
        patterns = {"open":("Төсөл", "*.rainy *.txt *.json"), "code2":("Code2Video", "*.json"),
                    "photo":("Зураг", " ".join("*"+k for k in PICTURES)),
                    "asset":("Зураг, видео", " ".join("*"+k for k in LAYERS))}
        name = self.dialog(fd.askopenfilename,filetypes=[patterns.get(kind,("Дуу","*.wav *.mp3 *.m4a *.ogg *.flac"))])
        if not name:
            return
        if kind in ("open","code2"):
            doc = read_project(Path(name))
            self.allow_project(doc)
            return doc
        self.permit(name,{"photo":PICTURES,"asset":LAYERS}.get(kind,AUDIO))
        return name

    def allow_project(self,doc):
            self.permit(doc["music"], AUDIO)
            for scene in doc["scenes"]:
                self.permit(scene.get("picture"),PICTURES)
                self.permit(scene.get("record"),AUDIO)
                self.permit(scene.get("asset"),LAYERS)
                for u in scene.get("underlays",[]):self.permit(u["asset"],PICTURES)

    def destination(self, kind, doc):
        if kind not in ("rainy","mp4","wav","zip","html"):
            raise ValueError("Өргөтгөл буруу байна.")
        ext = "."+kind
        name = self.dialog(fd.asksaveasfilename,defaultextension=ext,filetypes=[(kind.upper(),"*"+ext)])
        if not name:
            return None
        path = Path(name).resolve()
        if path.suffix.lower()!=ext:
            raise ValueError(ext+" өргөтгөл сонгоно уу.")
        related = {path.with_suffix(s) for s in [".wav",".srt"]} - {path} if kind in ("mp4","wav") else set()
        if any(str(p) in self.allowed for p in related|{path}):
            raise ValueError("Эх файлаас өөр нэр сонгоно уу.")
        if any(p.exists() for p in related) and not self.dialog(messagebox.askyesno,
                title="Хадгалах",message="Ижил нэртэй WAV эсвэл SRT файлыг солих уу?"):
            return None
        return path

    async def handle(self, action, args):
        import licensing6
        if action=="wire6":
            import subprocess,sys
            if not getattr(sys,'frozen',False):raise ValueError('Windows суулгац шаардлагатай.')
            subprocess.Popen([sys.executable,'--license'])
            return True
        if action=="license6":return licensing6.summary()
        if action=="google6":
            try:
                from trust6 import ORIGIN
            except ImportError:
                ORIGIN=''
            if not ORIGIN:raise ValueError('Google нэвтрэлт энэ хувилбарт тохируулаагүй.')
            from google6 import sign_in
            data=await asyncio.to_thread(sign_in,ORIGIN)
            return licensing6.summary() | dict(email=data.get('email') or '',synced=bool(data.get('serial')))
        if action=="sync6":
            from trust6 import ORIGIN
            from google6 import sync
            data=sync(ORIGIN)
            return licensing6.summary() | dict(email=data.get('email') or '',synced=bool(data.get('serial')))
        if action=="logout6":
            from google6 import sign_out
            sign_out()
            return licensing6.summary()
        if action=="renew6":
            from serial6 import display
            result=licensing6.check(args['serial'])
            return display(result['expires'])
        # Never lock unsaved edits or recovery when a subscription expires.
        if action in ('listen','plan','explainerPlan','generateMedia','prepare','preview','glb','svg58','sculpt','vector58','model3d') or (action=='export' and args.get('kind')!='rainy'):
            licensing6.enforce()
        if action in ("saveStyle","loadStyle"):
            path=pro.home()/"style.json"
            if action=="loadStyle" and not path.is_file():raise ValueError("Эхлээд хэв маягаа хадгална уу.")
            item=args if action=="saveStyle" else json.loads(path.read_text("utf8"))
            visual=creative.validate_plan({"scenes":[item]},1)[0]
            style={**layer_settings(item),**pro.settings(item),**visual}
            style={k:style[k] for k in ("accent","effect","anchor","endAnchor","ease","scale","opacity")}
            if action=="saveStyle":pro.atomic(path,json.dumps(style).encode())
            return style
        if action=="backup":
            pro.backup(self.validate(args))
            return True
        if action=="drafts":
            from datetime import datetime
            return [[p.name,datetime.fromtimestamp(p.stat().st_mtime).strftime('%m/%d %H:%M:%S')+' · '+json.loads(p.read_text('utf8'))['title']] for p in pro.drafts()]
        if action=="recover":
            p=next((p for p in pro.drafts() if p.name==args),None)
            if not p:raise ValueError('Ноорог олдсонгүй.')
            doc=read_project(p)
            self.allow_project(doc)
            return doc
        if action in ('searchIcons','useIcon'):return pro.library(action,args,self)
        if action=='geometry':return objects3d.validate(pro.build(args['kind'],args['n']))
        if action=="init":
            from templates import catalog
            return dict(packs={p:generation.ready(p) for p in generation.PACKS},doc=blank(), voices=VOICES, effects=creative.EFFECTS,
                        recordVoice=RECORD_VOICE,sizes=FORMATS, icons={k:"data:image/png;base64,"+v for k,v in MASKS.items()},
                        templates=explainer_video.catalog())
        if action=="status":
            return await asyncio.to_thread(creative.engine_status)
        if action=="progress":
            return self.progress
        if action=="cancel":
            self.stop.set()
            return
        if action=="suggest":
            return creative.heuristic_plan(args["title"],args["lines"])
        if action=="templates":
            from templates import catalog
            return explainer_video.catalog()
        if action=="template":
            from templates import apply
            key=args if isinstance(args,str) else args.get("id","")
            if key.startswith(explainer_video.PREFIX):
                return normalize(explainer_video.demo_project(key))
            return normalize(apply(key))
        if action=="new" and args.get("auto"):
            licensing6.enforce()
            if self.busy:raise ValueError("Боловсруулж байна.")
            self.busy=True
            self.stop.clear()
            self.progress=0
            try:
                from explainer_director import create_project
                return normalize(await asyncio.to_thread(create_project,args["title"],args["script"],self.check,args.get("template","")))
            finally:
                self.busy=False
        if action=="new":
            title,text,_=storyboard(args["title"],args["script"])
            doc=fresh(title,text.splitlines())
            if args.get("template") in explainer_video.styles():doc.update(template=args["template"],templateMode="custom")
            return doc
        if self.busy:
            raise ValueError("Боловсруулж байна.")
        if action=="reference":
            name=self.open("record")
            if name:self.reference=name
            return name
        if action=="clearReference":
            self.reference=None
            return
        if action in ("open","code2","record","music","photo","asset"):
            return self.open(action)
        self.stop.clear()
        self.progress = 0
        self.busy = True
        try:
            if action=="mcpConfig":
                import rainy_mcp
                folder=rainy_mcp.configure()
                if hasattr(os,"startfile"):os.startfile(str(folder))
                return str(folder)
            if action=="generateMedia":
                return await asyncio.to_thread(generation.generate,self,self.validate(args["doc"]),args,args["pack"])
            if action=="vector58":
                return await asyncio.to_thread(scene58.vector_art,args['prompt'],self.check)
            if action=="svg58":
                source=scene58.svg(args['vectors'])
                name=self.dialog(fd.asksaveasfilename,defaultextension=".svg",filetypes=[("SVG","*.svg")])
                if not name:return
                if Path(name).suffix.lower()!='.svg':raise ValueError('SVG өргөтгөл сонгоно уу.')
                pro.atomic(Path(name),source.encode())
                return Path(name).name
            if action=="glb":
                name=self.dialog(fd.asksaveasfilename,defaultextension=".glb",filetypes=[("GLB","*.glb")])
                if not name:return
                if Path(name).suffix.lower()!=".glb":raise ValueError("GLB өргөтгөл сонгоно уу.")
                return await asyncio.to_thread(objects3d.export_glb,args["model"],args["parts"],Path(name))
            if action=="sculpt":return await asyncio.to_thread(objects3d.sculpt,args["prompt"],self.check)
            if action=="model3d":
                return await asyncio.to_thread(objects3d.generate,args["prompt"],self.check)
            if action=="image":
                return await asyncio.to_thread(self.visual,args)
            if action=="pull":
                return await asyncio.to_thread(creative.pull_model,self.progress_to,self.check)
            doc = self.validate(args["doc"])
            if action=="explainerPlan":
                from explainer_director import category_and_style,shots,require
                require()
                style=await asyncio.to_thread(category_and_style,doc["title"]+" "+" ".join(s["subtitle"] for s in doc["scenes"][:3]),self.check,doc.get("template",""))
                # Keep all existing narration and editable media. Only add validated shot data.
                directed=await asyncio.to_thread(shots,doc,style,self.check)
                return {"template":style,"shots":[{**shot,"style":style} for shot in directed]}
            if action=="plan":
                if "index" in args:
                    i=args["index"]
                    if type(i) is not int or not 0<=i<len(doc["scenes"]):raise ValueError("Үзэгдэл сонгоно уу.")
                    doc=dict(doc,scenes=[doc["scenes"][i]])
                lines=[s["subtitle"] for s in doc["scenes"]]
                try:
                    plan=await asyncio.to_thread(creative.local_plan,doc["title"],lines,check=self.check)
                    used=True
                except InterruptedError:
                    raise
                except (OSError,RuntimeError,ValueError,TypeError,KeyError,http.client.HTTPException):
                    self.check()
                    plan=creative.heuristic_plan(doc["title"],lines)
                    used=False
                stats={}
                if args.get("geometry"):
                    stats=await asyncio.to_thread(autodirect.design,doc,plan,self.check,self.progress_to)
                return dict(scenes=plan,model=used,**stats)
            kind = args.get("kind")
            if action=="export":
                path = self.destination("mp4" if kind in VIDEO_MODES else kind,doc)
                if not path:
                    return
                if kind=="rainy":
                    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                        part=Path(tmp)/"doc.json"
                        part.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf8")
                        os.replace(part,path)
                    return path.name
            if action in ("listen","prepare","preview") or (action=="export" and kind!="html"):
                if action=="listen" or (action=="preview" and args.get("index") is not None):
                    index=args["index"]
                    if type(index) is not int or not 0<=index<len(doc["scenes"]):
                        raise ValueError("Үзэгдэл сонгоно уу.")
                    requested=[doc["scenes"][index]]
                else:
                    requested=doc["scenes"]
                pending={voice_for(doc,s) for s in requested if clip_key(doc,s) not in self.samples}
                if action=="listen":
                    return await asyncio.to_thread(self.preview_voice,doc,index)
            if action=="preview":
                doc["previewSize"]=args.get("previewSize",360)
                return await asyncio.to_thread(self.preview,doc,kind,args.get("index"))
            if action=="prepare":
                return await asyncio.to_thread(self.prepare,doc,True)
            if action=="export":
                return await asyncio.to_thread(self.export,doc,path,kind)
            raise ValueError("Үйлдлийг таньсангүй.")
        finally:
            self.busy = False


async def mount(context, page, session):
    async def route(req):
        url = req.request.url
        if not url.startswith(ORIGIN):
            return await req.abort()
        key = url[len(ORIGIN):] or "index.html"
        if key in ("index.html","editor.js","editor.css","draw.js","motion.js","scene3d.js","story_scene.js","vendor/three.min.js"):
            path = creative.WEB/key
            if key=="motion.js" and not path.exists():
                return await req.fulfill(content_type="application/javascript",body="")
            return await req.fulfill(path=str(path))
        media=session.clips.get(key)
        mime="video/webm"
        if key == f"mix/{session.version}.wav":
            media,mime=session.track,"audio/wav"
        if key == f"voice/{session.sample_id}.wav":
            media,mime=session.sample,"audio/wav"
        if media and media.is_file():
            with media.open("rb") as track:
                total = media.stat().st_size
                rng = re.fullmatch(r"bytes=(\d+)-(\d*)",req.request.headers.get("range",""))
                lo = int(rng[1]) if rng else 0
                hi = min(total-1, int(rng[2]) if rng and rng[2] else total-1, lo+2097151 if rng else total-1)
                if lo>hi:
                    return await req.fulfill(status=416,headers={"Content-Range":f"bytes */{total}"})
                track.seek(lo)
                headers={"Accept-Ranges":"bytes","Cache-Control":"no-store"}
                if rng:
                    headers["Content-Range"]=f"bytes {lo}-{hi}/{total}"
                return await req.fulfill(status=206 if rng else 200,headers=headers,
                                         content_type=mime,body=track.read(hi-lo+1))
        return await req.fulfill(status=404)

    async def bridge(source,action,args=None):
        if source["frame"] != page.main_frame or page.url != ORIGIN:
            return {"error":"Хандах эрхгүй."}
        try:
            return {"data":await session.handle(action,args)}
        except Exception as exc:
            return {"error":str(exc)[:350] or "Файл эсвэл тохиргоогоо шалгана уу."}

    await context.route("**/*",route)
    await page.expose_binding("studio",bridge)
    await page.goto(ORIGIN)
    await page.wait_for_selector("#add",timeout=15000)


async def run_editor(test=False):
    from playwright.async_api import async_playwright
    with tempfile.TemporaryDirectory() as tmp:
        session=Session(tmp)
        async with async_playwright() as pw:
            context=await pw.chromium.launch_persistent_context(
                str(Path(tmp)/"profile"), executable_path=creative.browser_path(), headless=test,
                no_viewport=not test, service_workers="block", accept_downloads=False,
                args=["--app=about:blank","--window-size=1440,900","--disable-gpu",
                      "--autoplay-policy=no-user-gesture-required"] if not test else ["--disable-gpu"],
                ignore_default_args=["--enable-automation","--no-startup-window"])
            try:
                page=context.pages[0] if context.pages else await context.new_page()
                if test:
                    await page.set_viewport_size({"width":1440,"height":900})
                async def confirm(dialog):
                    if dialog.type in ("confirm","beforeunload"):
                        ok=session.dialog(messagebox.askyesno,title="RAINY EXPLAIN",
                            message=dialog.message if dialog.type=="confirm" else "Хадгалаагүй өөрчлөлтөө орхиод гарах уу?")
                        await (dialog.accept() if ok else dialog.dismiss())
                    else:
                        await dialog.dismiss()
                page.on("dialog",confirm)
                await mount(context,page,session)
                if test:
                    await page.screenshot(path="studio-screen.png")
                    if creative.runtime.FROZEN:
                        await page.click('[data-tab="ai"]')
                        await page.click("#advancedEngines summary")
                        await page.wait_for_selector("#engines button:enabled")
                        # Skill-first installed editor: exact entry points, not
                        # obsolete fixed engine counts from the previous interface.
                        assert await page.locator('[data-engine="explainer-video"]:enabled').count()==1
                        assert await page.locator('[data-engine="explainer-demo"]:enabled').count()==1
                        assert await page.locator('#type option[value="explainer-video"]').count()==1
                        assert await page.locator('#type option[value="explainer-demo"]').count()==1
                        await page.click('[data-tab="templates"]')
                        assert await page.locator("#templateGrid .templateCard").count()==133
                        assert await page.locator("#templateGrid .templatePreview img").count()==133
                        assert await page.locator(".logo img").get_attribute("src")=="logo.svg"
                        assert await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--mint').trim()")=="#D5F542"
                        await page.click('[data-tab="ai"]')
                        await page.screenshot(path="samples/engines/editor.png")
                        await page.click('[data-tab="script"]')
                        await page.click("#add")
                        await page.wait_for_selector("#scenes .card")
                        await page.keyboard.press("Control+Enter")
                        await page.wait_for_selector("#sampleInfo",timeout=45000)
                        await page.screenshot(path="samples/engines/voice.png")
                        await page.keyboard.press("F1")
                        await page.wait_for_selector("#bindings .row")
                        await page.keyboard.press("Escape")
                        await page.click('[data-tab="script"]')
                    if await page.locator(".card").count()==0:
                        await page.click("#add")
                        await page.wait_for_selector("#scenes .card")
                    await page.click("#copy")
                    assert await page.locator(".card").count()==2
                    await page.click("#undo")
                    assert await page.locator(".card").count()==1
                elif not page.is_closed():
                    await page.wait_for_event("close",timeout=0)
            finally:
                session.stop.set()
                while session.busy:
                    await asyncio.sleep(.1)
                await context.close()
