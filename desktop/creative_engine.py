"""Plan declarative scenes and run the same Canvas timeline in the editor and encoder."""
import base64
import http.client
import io
import json
import os
import re
import shutil
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from frames import NUM, plan as layout
from mongolian import understand
from scene_code import attach_procedural, validate_scene, SceneCodeError
import local_runtime as runtime

WEB = Path(__file__).with_name("web")
MODEL = "qwen3:4b-instruct"
EFFECTS = {
    "coffee": "Кофе", "orbit": "Сансар", "chart": "Тоо баримт", "phone": "Гар утас",
    "route": "Хүргэлт", "product": "Бүтээгдэхүүн", "flow": "Дараалал",
    "waves": "Долгион", "particles": "Гэрэл", "action": "Уриалга",
}
COLORS = ["#ffad65", "#71e5d1", "#bea5ff", "#83baff", "#f897a8"]
LAYOUTS = ("intro", "metric", "timeline", "compare", "process", "story", "diagram", "action", "phone", "route", "orbit", "product", "waves")
MOODS = ("calm", "bright", "serious", "warm", "urgent")


def validate_plan(plan, expected):
    scenes = plan.get("scenes") if isinstance(plan, dict) else None
    if not isinstance(scenes, list) or len(scenes) != expected or not 1 <= expected <= 60:
        raise ValueError("Үзэгдлийн тоо таарахгүй байна.")
    result = []
    for item in scenes:
        if not isinstance(item, dict):
            raise ValueError("Үзэгдэл буруу байна.")
        accent = str(item.get("accent", ""))
        effect = str(item.get("effect", ""))
        scene = dict(
            title=str(item.get("title", ""))[:110], subtitle=str(item.get("subtitle", ""))[:240],
            effect=effect if effect in EFFECTS else "particles",
            accent=accent if re.fullmatch(r"#[0-9a-fA-F]{6}", accent) else "#72f0d2",
        )
        layout_name = str(item.get("layout", ""))
        if layout_name in LAYOUTS:
            scene["layout"] = layout_name
        mood = str(item.get("mood", ""))
        if mood in MOODS:
            scene["mood"] = mood
        for key in ("metric", "year", "template", "recipe"):
            value = item.get(key)
            if isinstance(value, str) and value.strip():
                scene[key] = value.strip()[:80]
        steps = item.get("steps")
        if isinstance(steps, list):
            scene["steps"] = [str(step)[:40] for step in steps[:4] if str(step).strip()]
        engine = str(item.get("engine", ""))
        code = item.get("sceneCode", "")
        if engine in ("canvas", "three") and isinstance(code, str) and code.strip():
            try:
                validate_scene(engine, code)
                scene["engine"] = engine
                scene["sceneCode"] = code
                if item.get("codeSource") in ("ai", "procedural"):
                    scene["codeSource"] = item["codeSource"]
            except SceneCodeError:
                pass
        manim = item.get("manimCode", "")
        if isinstance(manim, str) and manim.strip():
            try:
                validate_scene("manim", manim)
                scene["manimCode"] = manim
            except SceneCodeError:
                pass
        result.append(scene)
    return result


def heuristic_plan(idea, lines):
    scenes = []
    for i, line in enumerate(lines):
        understood = understand(idea, line, i, len(lines))
        effect = understood["effect"]
        title = understood["title"]
        if i and effect == "phone":
            title = " ".join(understood["text"].split()[:2]).strip(".,!?")
        if i and effect == "route" and "хүргэ" in understood["text"].casefold():
            title = "Хүргэлт"
        scenes.append(dict(
            title=title[:80], subtitle=line, effect=effect,
            accent=COLORS[i % len(COLORS)], layout=understood["layout"], mood=understood["mood"],
            metric=understood["metric"], year=understood["year"], steps=understood["steps"],
            recipe=recipe_for(understood["layout"], effect, i, len(lines), line),
        ))
    return attach_procedural(idea, scenes)


def recipe_for(layout, effect, index, total, text=""):
    blob = str(text or "")
    if re.search(r"цаасан онгоц|онгоц|нис|пуужин|сансар|бөмбөлөг|шувуу|гэр|морь|уул|тал|байгаль|хот", blob):
        return "story-parallax"
    if re.search(r"дэлхий|сүлжээ|холбоо", blob):
        return "3d-globe"
    if layout == "metric" or re.search(r"өсөлт|орлого|багана", blob):
        return "3d-city-bars" if index % 2 else "liquid-fill"
    if layout in ("timeline", "process"):
        return "motion-timeline"
    if layout == "diagram" or effect == "orbit" or re.search(r"атом|од|хиймэл оюун|мэдрэл", blob):
        return "3d-science"
    if layout in ("phone", "product"):
        return "3d-product"
    if layout in ("intro", "action") or index == 0:
        return "3d-kinetic" if index % 2 == 0 else "kinetic-type"
    if layout == "compare":
        return "editorial-split"
    if layout == "story":
        return "story-parallax"
    return ("3d-globe", "3d-product", "3d-kinetic")[index % 3]


def _ollama_up():
    try:
        ollama("/api/tags", timeout=1)
        return True
    except (OSError, ValueError, KeyError, http.client.HTTPException):
        return False


def ollama(path, payload=None, timeout=3, port=11434):
    # Direct loopback only. No environment proxy, redirects, tools or model-generated code.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request("POST" if payload else "GET", path,
                     json.dumps(payload).encode() if payload else None, {"Content-Type": "application/json"})
        result = conn.getresponse()
        if result.status != 200:
            raise ValueError(f"Ollama HTTP {result.status}")
        return json.loads(result.read(2_000_000))
    finally:
        conn.close()


def local_plan(idea, lines, endpoint="http://127.0.0.1:11434/api/generate", model=MODEL, check=lambda: None):
    url = urlsplit(endpoint)
    if (url.scheme != "http" or url.hostname not in ("localhost", "127.0.0.1")
            or url.username is not None or url.path != "/api/generate" or url.query or url.fragment or model != MODEL):
        raise ValueError("Зөвхөн дотоод Qwen сервер зөвшөөрнө.")
    scenes = heuristic_plan(idea, lines)
    # Keep the model's job small and leave all text, numbers and narration intact.
    for start in range(0, len(lines), 6):
        check()
        group = scenes[start:start+6]
        item = {"type": "object", "additionalProperties": False,
                "properties": {"effect": {"type": "string", "enum": list(EFFECTS)},
                               "accent": {"type": "string", "enum": COLORS},
                               "layout": {"type": "string", "enum": list(LAYOUTS)},
                               "mood": {"type": "string", "enum": list(MOODS)}},
                "required": ["effect", "accent"]}
        schema = {"type": "object", "properties": {"scenes": {
            "type": "array", "minItems": len(group), "maxItems": len(group), "items": item}},
            "required": ["scenes"], "additionalProperties": False}
        prompt = (
            "Монгол кирилл болон латин үсгээр бичсэн тайлбарыг ойлго. "
            "Жил (1206 он) ба тоо хэмжээг (20%, 3 сая) ялга. "
            "Харьцуулалт, алхам, он цаг, зүйрлэлийг тань. "
            "Choose a fitting visual effect, layout, mood and color per Mongolian caption, in order. "
            "Use chart only for quantities and percentages, never for historical years. "
            "Keep scene order. Return JSON only.\n"
            "Жишээ: {\"effect\":\"chart\",\"accent\":\"#ffad65\",\"layout\":\"metric\",\"mood\":\"serious\"} тоон өсөлтөд. "
            "{\"effect\":\"flow\",\"accent\":\"#83baff\",\"layout\":\"timeline\",\"mood\":\"serious\"} 1206 он гэх мэт түүхэнд. "
            "{\"effect\":\"coffee\",\"accent\":\"#ffad65\",\"layout\":\"product\",\"mood\":\"warm\"} кофены өгүүлбэрт.\n" +
            json.dumps({"topic": idea, "hints": group}, ensure_ascii=False)
        )
        if runtime.installed_model():
            prompt += "\nUse the format "+json.dumps({"scenes":[{"effect":"coffee","accent":COLORS[0],"layout":"product","mood":"warm"}]})
            prompt += "\nAllowed effects: "+",".join(EFFECTS)+". Colors: "+",".join(COLORS)
            prompt += ". Layouts: "+",".join(LAYOUTS)+". Moods: "+",".join(MOODS)
            decisions = runtime.infer(prompt, schema, check)["scenes"]
        elif not runtime.FROZEN:
            try:
                body = ollama(url.path, {"model": model, "prompt": prompt, "stream": False,
                           "format": schema, "options": {"temperature": 0, "num_predict": 512}},
                           timeout=90, port=url.port or 11434)
                decisions = json.loads(body["response"])["scenes"]
            except (OSError, ValueError, KeyError, http.client.HTTPException, json.JSONDecodeError):
                return scenes
        else:
            return scenes
        check()
        if len(decisions) != len(group):
            raise ValueError("Qwen хариуг шалгана уу.")
        for scene, result in zip(group, decisions):
            if result["effect"] not in EFFECTS or result["accent"] not in COLORS:
                raise ValueError("Qwen загварын сонголт буруу байна.")
            if scene["effect"] != "chart":
                scene["effect"] = result["effect"]
            scene["accent"] = result["accent"]
            if result.get("layout") in LAYOUTS and scene.get("layout") not in ("metric", "timeline"):
                scene["layout"] = result["layout"]
            if result.get("mood") in MOODS:
                scene["mood"] = result["mood"]
    from ai_director import direct_scenes
    try:
        return direct_scenes(idea, scenes, check=check, render=False)
    except InterruptedError:
        raise
    except Exception:
        return attach_procedural(idea, scenes)


def browser_path():
    if runtime.CHROME.is_file():
        return str(runtime.CHROME)
    if runtime.FROZEN:
        raise FileNotFoundError("Chromium дутуу байна. Офлайн суулгацыг дахин ажиллуулна уу.")
    paths = [os.getenv("RAINY_BROWSER"), shutil.which("msedge"), shutil.which("chrome")]
    for root in ["PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"]:
        if os.getenv(root):
            paths.extend(Path(os.environ[root]) / p for p in (
                "Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"))
    paths.extend([shutil.which("chromium"), shutil.which("google-chrome")])
    return next((str(p) for p in paths if p and Path(p).is_file()), None)


def engine_status():
    import model_manager
    bundled=runtime.local_ready()
    remote=runtime.api_ready()
    models=None
    if not bundled and not remote and not runtime.FROZEN:
        try:
            models=ollama("/api/tags",timeout=1)["models"]
        except (OSError,ValueError,KeyError,http.client.HTTPException):
            pass
    status={kind:bool(runtime.command(kind)) for kind in ("manim","hyperframes","givemotion")}
    if runtime.FROZEN and not runtime.SHELL.is_file():
        status["hyperframes"]=status["givemotion"]=False
    browser=bool(browser_path())
    from director import MODES
    ready=browser and all((WEB/p).is_file() for p in ("objects.zip","scene.js","runtime.js"))
    status.update(dict.fromkeys(MODES,ready))
    catalog=model_manager.snapshot()
    status.update({"canvas":True, "browser":browser,
                   "motion-canvas":browser and (WEB/"motion-render.js").is_file(),
                   "code2video":runtime.C2V.is_file() and status["manim"],
                   "ollama":models is not None,"bundled_qwen":False,
                   "local_qwen":bundled or remote or any(m.get("name")==MODEL for m in models or []),
                   "llama":runtime.LLAMA.is_file() or (not runtime.FROZEN and bool(shutil.which("llama-completion"))),
                   "models":catalog})
    return status


def picture_data(path):
    from media_assets import still
    return "data:image/png;base64," + base64.b64encode(still(path)).decode()


def timeline(idea, lines, plan=None, lengths=None, size=(1280, 720), transition=12,
             pictures=None, captions=True):
    scenes = validate_plan({"scenes": plan}, len(lines)) if plan is not None else heuristic_plan(idea, lines)
    if lengths is None:
        lengths = [max(60, round(len(line.split()) * 13 + 22)) for line in lines]
    if len(lengths) != len(scenes) or not all(type(n) is int and n > 0 for n in lengths):
        raise ValueError("Кадрын тоо буруу байна.")
    for i, scene in enumerate(scenes):
        scene.update(frames=lengths[i], subtitle=lines[i])
        if not scene.get("recipe"):
            scene["recipe"]=recipe_for(scene.get("layout",""), scene.get("effect",""), i, len(scenes), lines[i])
        if plan:
            for extra in ('camera','vectors','aiArt','visualPrompt','action58','model3d','parts',
                          'layout','mood','metric','year','steps','template','recipe',
                          'engine','sceneCode','codeSource','manimCode','seed'):
                if extra in plan[i]:scene[extra]=plan[i][extra]
        if not scene.get("sceneCode"):
            filled=attach_procedural(idea,[scene])[0]
            scene.update(engine=filled["engine"], sceneCode=filled["sceneCode"],
                         codeSource=filled["codeSource"], seed=filled.get("seed"))
            if filled.get("manimCode"):
                scene["manimCode"]=filled["manimCode"]
        if pictures and pictures.get(i):
            scene["photo"] = picture_data(pictures[i])
            from media_assets import still
            with Image.open(io.BytesIO(still(pictures[i]))) as image:
                scene["aspect"] = image.width/image.height
    return dict(scenes=scenes, size=size, fade=transition, captions=captions)


def export_canvas_html(output, idea, lines, plan=None, **options):
    movie = timeline(idea, lines, plan, **options)
    template = Path(__file__).with_name("canvas_player.html").read_text(encoding="utf8")
    motion = WEB / "motion.js"
    parts = [WEB / name for name in ("vendor/three.min.js", "scene3d.js", "story_scene.js", "generative.js", "motion.js", "draw.js")]
    code = "\n".join(path.read_text(encoding="utf8") for path in parts if path.exists())
    data = json.dumps(movie, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
    rendered = template.replace("__DRAW__", code.replace("</script", "<\\/script")).replace("__RAINY_SCENES__", data)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(rendered, encoding="utf8")
    return path


@contextmanager
def canvas_frames(movie, motion=False):
    """Never navigate to user HTML. Load our own local scripts and pass data separately."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=browser_path(), args=["--use-gl=angle","--use-angle=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        try:
            page = browser.new_page(offline=True)
            if motion:
                # Motion Canvas resolves local image URLs against a non-opaque origin.
                page.route('https://rainy.invalid/',lambda route:route.fulfill(content_type='text/html',body='<canvas></canvas>'))
                page.goto('https://rainy.invalid/')
            else:
                page.set_content('<canvas></canvas>')
            for name in (("motion-render.js",) if motion else ("vendor/three.min.js", "scene3d.js", "story_scene.js", "generative.js", "motion.js", "draw.js")):
                if (WEB / name).is_file():
                    page.add_script_tag(path=WEB / name)
            player = "motionPlayer" if motion else "Rainy.player"
            page.evaluate("async m => {window.draw = await "+player+"(document.querySelector('canvas'), m)}", movie)

            def frame(n):
                data = page.evaluate("async n=>{await draw(n); return document.querySelector('canvas').toDataURL('image/png').split(',')[1]}", n)
                return base64.b64decode(data)
            yield frame
        finally:
            browser.close()


def pull_model(progress,check):
    """Explicit download action, separate from offline planning. No project data is sent."""
    import model_manager
    if runtime.FROZEN or runtime.api_ready() or not _ollama_up():
        return model_manager.download("qwen3-1.7b", progress, check)
    conn = http.client.HTTPConnection("127.0.0.1",11434,timeout=35)
    try:
        check()
        conn.request("POST","/api/pull",json.dumps({"model":MODEL,"stream":True}),
                     {"Content-Type":"application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("Ollama загварыг татаж чадсангүй.")
        while True:
            check()
            line = response.readline(65536)
            if not line:
                raise ValueError("Загварын таталт тасарлаа.")
            event = json.loads(line)
            if event.get("error"):
                raise ValueError("Ollama · " + str(event["error"])[:200])
            if event.get("status") == "success":
                return True
            if event.get("total",0) > 1_000_000:
                progress(min(99,event.get("completed",0)*100/event["total"]))
    finally:
        conn.close()
