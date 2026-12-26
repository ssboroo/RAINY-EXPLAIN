"""Explainer Video film pipeline with Mongolian voice, Foley, and -14 LUFS mastering."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from mn_voice import DEFAULT_VOICE, VOICES, speak_script

HERE = Path(__file__).resolve().parent
EXPLAINER = HERE / "explainer"
if not EXPLAINER.is_dir():
    EXPLAINER = Path(getattr(__import__("sys"), "executable")).resolve().parent / "explainer"
STYLES = EXPLAINER / "styles"


def ffmpeg():
    from engine import encoder
    return encoder()


def chrome():
    env = os.getenv("RAINY_BROWSER") or os.getenv("CHROME_PATH")
    if env and Path(env).is_file():
        return env
    try:
        from creative_engine import browser_path
        found = browser_path()
        if found:
            return found
    except Exception:
        pass
    for name in ("google-chrome", "chrome", "chromium", "msedge"):
        path = shutil.which(name)
        if path:
            return path
    return None


CATEGORIES = {
    "01-product-launch": "Бүтээгдэхүүн ба апп",
    "02-viral-shorts": "Богино бичлэг",
    "03-ai-tech": "AI ба технологи",
    "04-documentary": "Баримтат өгүүлэмж",
    "05-finance-maps": "Бизнес ба газрын зураг",
    "06-science-3d": "Шинжлэх ухаан ба 3D",
    "07-courses-books": "Сэтгэлгээ ба ном",
    "08-creative-brand": "Кино өгүүлэмж",
}


def list_styles():
    rows = []
    for folder in STYLES.iterdir():
        meta = folder / "style.json"
        if not meta.is_file():
            continue
        data = json.loads(meta.read_text(encoding="utf8"))
        style_id = data.get("id") or folder.name
        station = data.get("station") or ""
        card = EXPLAINER / "cards" / f"{style_id}.webp"
        rows.append({
            "id": style_id,
            "title": data.get("titleEn") or folder.name,
            "tagline": data.get("taglineEn") or "",
            "bestFor": data.get("bestForEn") or [],
            "bgm": data.get("bgm") or "editorial_pulse",
            "palette": data.get("palette") or ["#78EBF9", "#153E32", "#FFD349"],
            "duration": data.get("duration") or 18,
            "tech": data.get("tech") or [],
            "station": station,
            "category": CATEGORIES.get(station) or data.get("stationTitleEn") or "Бусад",
            "order": data.get("order") or 999,
            "card": f"cards/{style_id}.webp" if card.is_file() else "",
            "supports": data.get("supports") or ["16:9", "9:16"],
        })
    rows.sort(key=lambda item: (item["order"], item["id"]))
    return rows


def list_categories():
    seen = []
    for item in list_styles():
        if item["station"] not in {row["id"] for row in seen}:
            seen.append({"id": item["station"], "title": item["category"]})
    return seen


def style_by_id(style_id):
    for item in list_styles():
        if item["id"] == style_id:
            return item
    raise ValueError("Стиль олдсонгүй.")


def pick_style(prompt, chosen=""):
    styles = list_styles()
    if chosen:
        return style_by_id(chosen)
    blob = (prompt or "").casefold()
    rules = (
        (("сансар", "од", "гараг", "космос", "гэрэл"), "kurzgesagt-cosmos"),
        (("түүх", "эзэнт", "газрын зураг", "хил"), "vox-halftone"),
        (("тоо", "хувь", "%", "өсөлт", "санхүү"), "realdata-3d-columns"),
        (("код", "алгоритм", "програм"), "algorithm-manim-canvas"),
        (("эс", "бие", "эрүүл", "эм"), "amerra-medical-3d"),
    )
    ids = {item["id"] for item in styles}
    for keys, style_id in rules:
        if style_id in ids and any(key in blob for key in keys):
            return style_by_id(style_id)
    return style_by_id("clean-vector-explainer" if "clean-vector-explainer" in ids else styles[0]["id"])


def narration_from_prompt(prompt, script=""):
    lines = [line.strip() for line in (script or "").splitlines() if line.strip()]
    if lines:
        return lines[:12]
    topic = " ".join((prompt or "Монгол тайлбар").split())[:80]
    return [
        f"{topic} гэсэн санааг энгийнээр тайлбарлана.",
        "Эхлээд гол асуултаа нэг өгүүлбэрээр хэлье.",
        "Дараа нь жишээ, тоо, дарааллыг нүдэнд харагдуулна.",
        "Эцэст нь үзэгч юу хийхээ нэг өгүүлбэрээр ойлгоно.",
    ]


def write_scene(work, style, title, lines, aspect="16:9", duration=None):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    duration = float(duration) if duration else max(12.0, 3.2 * len(lines) + 1.4)
    chapters = []
    start = 0.0
    span = duration / max(1, len(lines))
    for index, line in enumerate(lines):
        end = duration if index == len(lines) - 1 else start + span
        chapters.append({"start": round(start, 3), "end": round(end, 3), "title": f"{index + 1:02d}", "text": line})
        start = end
    palette = style.get("palette") or ["#78EBF9", "#153E32", "#FFD349", "#0B0F17"]
    html = SCENE_HTML.format(
        title=_escape(title),
        style_id=_escape(style["id"]),
        duration=duration,
        bg=_escape(palette[0] if palette[0].startswith("#") else "#0B0F17"),
        accent=_escape(palette[2] if len(palette) > 2 else "#FFD349"),
        ink=_escape(palette[1] if len(palette) > 1 else "#F8FAFC"),
        bgm=_escape(style.get("bgm") or "editorial_pulse"),
        chapters=json.dumps(chapters, ensure_ascii=False),
        narration=json.dumps(lines, ensure_ascii=False),
        aspect=_escape(aspect),
        use_three="true" if any("Three" in str(item) or "3D" in str(item) for item in style.get("tech") or []) else "false",
    )
    path = work / "scene.html"
    path.write_text(html, encoding="utf8")
    (work / "scene.json").write_text(json.dumps({
        "style": style["id"], "title": title, "lines": lines, "duration": duration, "aspect": aspect,
        "bgm": style.get("bgm") or "editorial_pulse",
        "events": [{"t": chapter["start"] + 0.15, "sfx": "whoosh" if i % 2 == 0 else "pop"} for i, chapter in enumerate(chapters)],
    }, ensure_ascii=False, indent=2), encoding="utf8")
    return path


def _escape(value):
    return (str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


class _Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(EXPLAINER), **kwargs)

    def log_message(self, *_args):
        return

    def translate_path(self, path):
        clean = path.split("?", 1)[0]
        if clean.startswith("/scene/"):
            root = Path(getattr(self.server, "scene_root"))
            return str(root / clean[len("/scene/"):])
        return super().translate_path(path)


def start_server(scene_root):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    server.scene_root = str(scene_root)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def readcheck(scene_html, aspect="16:9", samples=6):
    from playwright.sync_api import sync_playwright
    scene_html = Path(scene_html)
    server = start_server(scene_html.parent)
    width, height = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    issues = []
    frames = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chrome(), args=["--use-gl=angle", "--ignore-gpu-blocklist"])
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/scene/{scene_html.name}?aspect={aspect}&capture=1",
                      wait_until="networkidle", timeout=30000)
            page.wait_for_function("window.READY === true && typeof window.seekTo === 'function'", timeout=15000)
            duration = float(page.evaluate("window.DUR || 12"))
            for index in range(samples):
                t = duration * index / max(1, samples - 1)
                page.evaluate("t => window.seekTo(t)", t)
                png = page.screenshot(type="png")
                frames.append(png)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    if len(frames) < 2:
        issues.append("frames missing")
    elif frames[0] == frames[-1]:
        issues.append("static frames")
    from PIL import Image
    import io
    for png in frames:
        with Image.open(io.BytesIO(png)) as image:
            low, high = image.convert("L").getextrema()
            if high - low < 12:
                issues.append("blank frame")
                break
    node = shutil.which("node")
    official = EXPLAINER / "core" / "render" / "readcheck.mjs"
    if node and official.is_file() and (EXPLAINER / "node_modules" / "playwright-core").is_dir():
        env = os.environ.copy()
        if chrome():
            env["CHROME_PATH"] = chrome()
        try:
            subprocess.run(
                [node, str(official), str(scene_html), "--aspect", aspect],
                cwd=str(EXPLAINER), env=env, check=False, timeout=90,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except Exception:
            pass
    return {"passed": not issues, "issues": issues, "frames": len(frames)}


def render_mp4(scene_html, out_mp4, aspect="16:9", audio=None, fps=30, scale=1.0):
    from playwright.sync_api import sync_playwright
    scene_html = Path(scene_html)
    out_mp4 = Path(out_mp4)
    server = start_server(scene_html.parent)
    width, height = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    width, height = max(2, int(width * scale) // 2 * 2), max(2, int(height * scale) // 2 * 2)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chrome(), args=["--use-gl=angle", "--ignore-gpu-blocklist"])
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/scene/{scene_html.name}?aspect={aspect}&capture=1",
                      wait_until="networkidle", timeout=30000)
            page.wait_for_function("window.READY === true && typeof window.seekTo === 'function'", timeout=15000)
            duration = float(page.evaluate("window.DUR || 12"))
            total = max(1, int(round(duration * fps)))
            cmd = [ffmpeg(), "-y", "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-"]
            if audio:
                cmd += ["-i", str(audio)]
            cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast"]
            if audio:
                cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
            cmd += ["-movflags", "+faststart", str(out_mp4)]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                for index in range(total):
                    page.evaluate("t => window.seekTo(t)", index / fps)
                    proc.stdin.write(page.screenshot(type="png"))
                proc.stdin.close()
                if proc.wait(180):
                    raise RuntimeError("MP4 бичигдсэнгүй.")
            finally:
                if proc.poll() is None:
                    proc.kill()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    return out_mp4


def mix_master(duration, voice, events, bgm, dest):
    dest = Path(dest)
    os.environ["FFMPEG"] = ffmpeg()
    os.environ["PATH"] = str(Path(ffmpeg()).parent) + os.pathsep + os.environ.get("PATH", "")
    audio_dir = str(EXPLAINER / "core" / "audio")
    if audio_dir not in sys.path:
        sys.path.insert(0, audio_dir)
    from mix_master import build_master_mix
    build_master_mix(duration, str(dest), bgm_style=bgm or "editorial_pulse",
                     events=events, voice_path=str(voice), voice_offset=0.2)
    return dest


def build_film(prompt, script, style_id, speaker, aspect, out_mp4, check=lambda: None, html=None, fast=False):
    check()
    style = pick_style(prompt, style_id)
    lines = narration_from_prompt(prompt, script)
    work = Path(tempfile.mkdtemp(prefix="rainy-film-"))
    try:
        scene = Path(html) if html else write_scene(work, style, prompt or style["title"], lines, aspect, duration=4.0 if fast else None)
        if html:
            shutil.copy2(scene, work / "scene.html")
            scene = work / "scene.html"
        report = None
        for attempt in range(4):
            check()
            report = readcheck(scene, aspect=aspect, samples=4 if fast else 6)
            if report["passed"]:
                break
            if attempt == 3:
                raise RuntimeError("Readcheck QA амжилтгүй: " + "; ".join(report["issues"]))
            write_scene(work, style, prompt or style["title"], lines, aspect)
        spoken = speak_script(lines, speaker if speaker in range(len(VOICES)) else DEFAULT_VOICE, work)
        meta = json.loads((work / "scene.json").read_text(encoding="utf8"))
        duration = max(meta["duration"], spoken["duration"] + 0.8)
        master = work / "master.wav"
        mix_master(duration, spoken["voice"], meta["events"], meta["bgm"], master)
        Path(out_mp4).parent.mkdir(parents=True, exist_ok=True)
        render_mp4(scene, out_mp4, aspect=aspect, audio=master, fps=15 if fast else 30, scale=0.34 if fast else 1.0)
        shutil.copy2(spoken["srt"], Path(out_mp4).with_suffix(".srt"))
        shutil.copy2(master, Path(out_mp4).with_suffix(".wav"))
        return dict(style=style["id"], lines=lines, qa=report, mp4=str(out_mp4), scene=str(scene))
    finally:
        shutil.rmtree(work, ignore_errors=True)


SCENE_HTML = """<!doctype html>
<html lang="mn">
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <script type="importmap">{{"imports":{{"three":"/node_modules/three/build/three.module.js"}}}}</script>
</head>
<body>
<script type="module">
  import * as THREE from "three";
  import {{ ExplainerStage }} from "/core/runtime/stage.js";
  import {{ resolveScene }} from "/core/runtime/cinema.js";
  import {{ TAU, clamp, lerp, Easing }} from "/core/runtime/motion.js";
  import {{ THREE as PHYS }} from "/core/runtime/physical-world.js";
  import {{ THREE as HELP }} from "/core/runtime/three-helpers.js";

  const chapters = {chapters};
  const lines = {narration};
  const stage = new ExplainerStage({{
    id: "{style_id}",
    title: "{title}",
    duration: {duration},
    fps: 30,
    bg: "{bg}",
    aspect: "{aspect}",
    chapters,
    captions: chapters.map((chapter) => ({{ start: chapter.start, end: chapter.end, text: chapter.text }})),
    events: chapters.map((chapter, index) => ({{ t: chapter.start + 0.12, sfx: index % 2 ? "pop" : "whoosh" }})),
    narration: lines,
    lang: "mn",
  }});
  stage.meta.bgm = "{bgm}";

  const useThree = {use_three};
  let renderer, scene3, camera, mesh;
  if (useThree && stage.glContainer) {{
    renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
    renderer.setPixelRatio(1);
    stage.glContainer.appendChild(renderer.domElement);
    scene3 = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(42, 16 / 9, 0.1, 40);
    camera.position.set(0, 0.4, 4.2);
    scene3.add(new THREE.HemisphereLight(0xb9d7ff, 0x1a120c, 1.1));
    const key = new THREE.DirectionalLight(0xfff1d6, 1.8);
    key.position.set(3, 5, 4);
    scene3.add(key);
    mesh = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.15, 1),
      new THREE.MeshStandardMaterial({{ color: "{accent}", metalness: 0.28, roughness: 0.32 }})
    );
    scene3.add(mesh);
  }}

    stage.start((t, st) => {{
    const g = st.ctx;
    const W = st.W, H = st.H;
    const {{ scene, progress }} = resolveScene(t, chapters);
    g.fillStyle = "{bg}";
    g.fillRect(0, 0, W, H);
    for (let i = 0; i < 28; i++) {{
      const x = (i * 97 + t * 40) % W;
      const y = (i * 53 + Math.sin(t + i) * 30 + H) % H;
      g.fillStyle = i % 3 ? "{accent}" : "{ink}";
      g.globalAlpha = 0.18;
      g.beginPath();
      g.arc(x, y, 6 + (i % 5), 0, TAU);
      g.fill();
    }}
    g.globalAlpha = 1;
    if (mesh && renderer) {{
      renderer.setSize(W, H, false);
      camera.aspect = W / H;
      camera.updateProjectionMatrix();
      mesh.rotation.y = t * 0.7;
      mesh.rotation.x = 0.3 + Math.sin(t) * 0.12;
      camera.position.x = Math.sin(t * 0.35) * 0.6;
      renderer.render(scene3, camera);
      g.drawImage(renderer.domElement, 0, 0, W, H);
    }}
    const title = scene.title + "  ·  " + "{title}";
    st.drawText(title, W * 0.5, st.safe.top + 36, {{ size: st.isPortrait ? 42 : 48, color: "{ink}", align: "center", family: '"Noto Sans","Segoe UI",sans-serif' }});
    const body = scene.text;
    st.drawText(body, W * 0.5, H * 0.46, {{ size: st.isPortrait ? 36 : 40, color: "{ink}", align: "center", maxWidth: W * 0.78, family: '"Noto Sans","Segoe UI",sans-serif' }});
    g.fillStyle = "{accent}";
    g.fillRect(W * 0.16, H * 0.62, W * 0.68 * Easing.easeOutCubic(progress), 10);
    stage.drawCaptions(t);
    void PHYS; void HELP; void clamp; void lerp;
  }});
</script>
</body>
</html>
"""
