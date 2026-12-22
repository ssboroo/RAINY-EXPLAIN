"""Local desktop bindings. No listening socket, remote page or model-supplied script."""
import asyncio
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
from engine import VOICES, DEFAULT_VOICE, FORMATS, assemble, check_lines, mix_audio, render
from glyphs import MASKS
from studio import storyboard

ORIGIN = "https://rainy.invalid/"
AUDIO = (".wav", ".mp3", ".m4a", ".flac", ".ogg")
PICTURES = (".png", ".jpg", ".jpeg", ".webp")
DEMO = ["Нарны аймгийн зургаа дахь гараг бол Санчир.",
        "Түүний цагираг мөс, чулуулгаас бүрддэг.",
        "Гараг нарыг тойрохдоо бараг 30 жил зарцуулдаг.",
        "Түүний дагуул Титан өтгөн агаар мандалтай.",
        "Санчирыг дурангаар ажиглаарай."]


def fresh(title, lines):
    return dict(title=title, size=list(next(iter(FORMATS.values()))), voice=DEFAULT_VOICE, speed=100,
                volume=14, music="", fade=12, captions=True, scenes=creative.heuristic_plan(title, lines))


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
                         ("volume", range(41)), ("fade", (0,6,12,24))):
        value = doc.get(key, clean[key])
        if type(value) is not int or value not in choices:
            raise ValueError("Төслийн тохиргоо буруу байна.")
        clean[key] = value
    if tuple(doc["size"]) not in FORMATS.values():
        raise ValueError("Видеоны хэмжээ буруу байна.")
    clean.update(size=doc["size"], captions=bool(doc.get("captions",True)), music=doc.get("music",""))
    for i, scene in enumerate(plan):
        scene["subtitle"] = lines[i]
        scene["icon"] = clean["scenes"][i]["icon"]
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
    if data.get("voice",0) >= len(VOICES):
        data["voice"] = DEFAULT_VOICE
    return normalize(data)


def audio_key(doc):
    def stamp(name):
        p = Path(name)
        if not name or not p.is_file():
            raise ValueError("Үзэгдэл бүрд дууны бичлэг оруулна уу.")
        return name, p.stat().st_mtime_ns, p.stat().st_size
    return (doc["voice"],doc["speed"],tuple((s["subtitle"],stamp(s["record"]) if doc["voice"]==3 else None)
                                           for s in doc["scenes"]))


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
        self.stop = threading.Event()
        self.progress = 0
        self.busy = False
        self.cached = None
        self.track = None
        self.version = 0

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
        doc = normalize(doc)
        for name in [doc["music"], *(s[k] for s in doc["scenes"] for k in ("picture","record"))]:
            if name and (str(name).startswith(("//","\\")) or str(Path(name).resolve()) not in self.allowed):
                raise ValueError("Медиа файлаа дахин сонгоно уу.")
        return doc

    def prepare(self, doc, preview):
        key = audio_key(doc)
        lines = [s["subtitle"] for s in doc["scenes"]]
        if not self.cached or self.cached[0] != key:
            folder = Path(tempfile.mkdtemp(dir=self.root))
            try:
                lengths = assemble(folder,lines,doc["voice"],doc["speed"],
                                   {i:s["record"] for i,s in enumerate(doc["scenes"])},
                                   lambda n:self.progress_to(n*(3.8 if preview else 1)),self.check)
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

    def export(self, doc, path, kind):
        scenes = doc["scenes"]
        lines = [s["subtitle"] for s in scenes]
        photos = {i:s["picture"] for i,s in enumerate(scenes) if s["picture"]}
        opts = dict(pictures=photos,size=doc["size"],transition=doc["fade"],captions=doc["captions"])
        if kind == "html":
            lengths = self.cached[2] if self.cached and self.cached[0] == audio_key(doc) else None
            creative.export_canvas_html(path,doc["title"],lines,scenes,lengths=lengths,**opts)
        else:
            prepared = self.prepare(doc,False)
            if kind in ("manim","hyperframes","givemotion","code2video"):
                from interchange import external_render
                external_render(kind,path,doc,prepared,self.check,self.progress_to)
            elif kind == "zip":
                from interchange import export_projects
                export_projects(path,doc,prepared,self.check)
            else:
                render(path,doc["title"],lines,"auto",doc["voice"],doc["speed"],{},
                       self.progress_to,self.stop.is_set,canvas_plan=scenes,prepared=prepared,motion=(kind=="motion-canvas"),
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
                    "photo":("Зураг", "*.jpg *.jpeg *.webp *.png")}
        name = self.dialog(fd.askopenfilename,filetypes=[patterns.get(kind,("Дуу","*.wav *.mp3 *.m4a *.ogg *.flac"))])
        if not name:
            return
        if kind in ("open","code2"):
            doc = read_project(Path(name))
            self.permit(doc["music"], AUDIO)
            for scene in doc["scenes"]:
                self.permit(scene.get("picture"),PICTURES)
                self.permit(scene.get("record"),AUDIO)
            return doc
        self.permit(name,PICTURES if kind=="photo" else AUDIO)
        return name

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
        if action=="init":
            return dict(doc=fresh("Санчир гараг",DEMO), voices=VOICES, effects=creative.EFFECTS,
                        sizes=FORMATS, icons={k:"data:image/png;base64,"+v for k,v in MASKS.items()})
        if action=="status":
            return await asyncio.to_thread(creative.engine_status)
        if action=="progress":
            return self.progress
        if action=="cancel":
            self.stop.set()
            return
        if action=="suggest":
            return creative.heuristic_plan(args["title"],args["lines"])
        if action=="new":
            title,text,_=storyboard(args["title"],args["script"])
            return fresh(title,text.splitlines())
        if action=="image":
            if str(args).startswith(("//","\\")) or str(Path(args).resolve()) not in self.allowed or Path(args).suffix.lower() not in PICTURES:
                raise ValueError("Зургийг сонгоно уу.")
            return await asyncio.to_thread(creative.picture_data,args)
        if self.busy:
            raise ValueError("Боловсруулж байна.")
        if action in ("open","code2","record","music","photo"):
            return self.open(action)
        self.stop.clear()
        self.progress = 0
        self.busy = True
        try:
            if action=="pull":
                return await asyncio.to_thread(creative.pull_model,self.progress_to,self.check)
            doc = self.validate(args["doc"])
            if action=="plan":
                lines=[s["subtitle"] for s in doc["scenes"]]
                try:
                    plan=await asyncio.to_thread(creative.local_plan,doc["title"],lines,check=self.check)
                    return dict(scenes=plan,model=True)
                except InterruptedError:
                    raise
                except (OSError,RuntimeError,ValueError,TypeError,KeyError,http.client.HTTPException):
                    self.check()
                    return dict(scenes=creative.heuristic_plan(doc["title"],lines),model=False)
            kind = args.get("kind")
            if action=="export":
                path = self.destination("mp4" if kind in ("manim","hyperframes","givemotion","code2video","motion-canvas") else kind,doc)
                if not path:
                    return
                if kind=="rainy":
                    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                        part=Path(tmp)/"doc.json"
                        part.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf8")
                        os.replace(part,path)
                    return path.name
            if ((action=="prepare" or (action=="export" and kind!="html")) and doc["voice"] in (1,2)
                    and (not self.cached or self.cached[0]!=audio_key(doc))):
                if not self.dialog(messagebox.askyesno,title="Онлайн дуу",
                                   message="Ярианы текстийг Microsoft руу илгээх үү?"):
                    return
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
        if key in ("index.html","editor.js","editor.css","draw.js","motion.js"):
            path = creative.WEB/key
            if key=="motion.js" and not path.exists():
                return await req.fulfill(content_type="application/javascript",body="")
            return await req.fulfill(path=str(path))
        if key == f"mix/{session.version}.wav" and session.track:
            with session.track.open("rb") as track:
                total = session.track.stat().st_size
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
                                         content_type="audio/wav",body=track.read(hi-lo+1))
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
    await page.wait_for_selector("#scenes .card",timeout=15000)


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
                        await page.wait_for_selector("#engines button:enabled")
                        assert await page.locator("#engines button:enabled").count()==5
                        assert await page.locator("#type option").count()==9
                        await page.screenshot(path="samples/engines/editor.png")
                        await page.click('[data-tab="script"]')
                    await page.click("#copy")
                    assert await page.locator(".card").count()==len(DEMO)+1
                    await page.click("#undo")
                    assert await page.locator(".card").count()==len(DEMO)
                elif not page.is_closed():
                    await page.wait_for_event("close",timeout=0)
            finally:
                session.stop.set()
                while session.busy:
                    await asyncio.sleep(.1)
                await context.close()
