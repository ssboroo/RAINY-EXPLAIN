"""Strict scene-code contract, sandbox checks, and procedural fallbacks.

AI-generated scenes must be deterministic functions of timestamp ``t``.
Canvas 2D implements ``renderFrame(ctx, t, duration, width, height, scene)``.
Three.js implements ``createThreeScene(THREE, scene, camera, renderer, meta)``
and ``update(t, duration)``. Manim scenes are ordinary Python ``Scene`` classes.
"""
from __future__ import annotations

import ast
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

from PIL import Image

ENGINES = ("canvas", "three", "manim")
MAX_CODE = 24000
SAFE_JS = re.compile(
    r"\b(?:window|document|globalThis|self|top|parent|frames|fetch|XMLHttpRequest|"
    r"WebSocket|EventSource|Worker|SharedWorker|importScripts|eval|Function|"
    r"setTimeout|setInterval|requestAnimationFrame|localStorage|sessionStorage|"
    r"indexedDB|navigator|location|history|process|require|module|exports|Buffer|"
    r"Deno|open|FileReader|Blob|webkitURL|TextureLoader|FileLoader|ImageLoader|"
    r"AudioLoader|FontLoader|XMLHttpRequest)\b"
)
UNSAFE_JS = re.compile(
    r"(?:import\s*\(|export\s+|new\s+Function|Math\.random\s*\(|Date\.now\s*\(|"
    r"performance\.now\s*\(|https?://|file:|\\\\x|__proto__|constructor\s*\[)"
)
MANIM_IMPORTS = {"manim", "math", "numpy", "random"}
MANIM_BLOCK = {
    "os", "sys", "subprocess", "socket", "pathlib", "shutil", "ctypes",
    "importlib", "builtins", "pickle", "http", "urllib", "requests",
}


class SceneCodeError(ValueError):
    """Raised when generated scene code fails a contract or safety check."""


def seed_of(*parts):
    blob = "|".join(str(part) for part in parts).encode("utf8")
    return int(hashlib.sha256(blob).hexdigest()[:8], 16)


def choose_engine(text, layout="", recipe=""):
    blob = f"{text} {layout} {recipe}".casefold()
    if re.search(r"томьёо|тэгшитгэл|геометр|теорем|функц|график|интеграл|матриц|"
                 r"физик|хими|атом|фотон|пифагор|математик|manim", blob):
        return "manim"
    if re.search(r"3d|гурван хэмжээст|сансар|гараг|од|пуужин|бөмбөрцөг|хот|"
                 r"барилга|эргэлт|камер|гэрэлтүүлэг|объект", blob) or str(recipe).startswith("3d"):
        return "three"
    return "canvas"


def _node_syntax(code):
    import shutil
    exe = shutil.which("node") or "node"
    script = "try{new Function(require('fs').readFileSync(0,'utf8'));}catch(e){console.error(e);process.exit(1)}"
    try:
        result = subprocess.run(
            [exe, "-e", script], input=code.encode("utf8"),
            capture_output=True, timeout=8,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SceneCodeError(f"JS syntax check failed: {exc}") from exc
    if result.returncode:
        detail = (result.stderr or result.stdout).decode("utf8", "replace")[-400:]
        raise SceneCodeError("JS syntax: " + detail)


def validate_js(code, engine="canvas"):
    if not isinstance(code, str) or not code.strip():
        raise SceneCodeError("Scene code is empty.")
    if len(code) > MAX_CODE:
        raise SceneCodeError("Scene code is too long.")
    if SAFE_JS.search(code) or UNSAFE_JS.search(code):
        raise SceneCodeError("Scene code uses a blocked global or non-deterministic API.")
    if engine == "canvas" and "function renderFrame" not in code and "renderFrame=" not in code:
        raise SceneCodeError("Canvas scenes must define renderFrame(ctx, t, duration, width, height, scene).")
    if engine == "three":
        if "createThreeScene" not in code or "function update" not in code and "update=" not in code:
            raise SceneCodeError("Three.js scenes must define createThreeScene and update(t, duration).")
    _node_syntax(code)
    return code


def validate_manim(code):
    if not isinstance(code, str) or not code.strip():
        raise SceneCodeError("Manim code is empty.")
    if len(code) > MAX_CODE:
        raise SceneCodeError("Manim code is too long.")
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise SceneCodeError(f"Manim syntax: {exc}") from exc
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module.split(".")[0]] if node.module else []
        else:
            names = []
        for name in names:
            if name in MANIM_BLOCK or name not in MANIM_IMPORTS:
                raise SceneCodeError(f"Manim import blocked: {name}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {
            "eval", "exec", "open", "__import__", "compile", "input",
        }:
            raise SceneCodeError(f"Manim call blocked: {node.func.id}")
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise SceneCodeError("Manim dunder access is blocked.")
    if "class " not in code or "Scene" not in code:
        raise SceneCodeError("Manim code must define a Scene class.")
    return code


def validate_scene(engine, code):
    engine = engine if engine in ENGINES else "canvas"
    if engine == "manim":
        return engine, validate_manim(code)
    return engine, validate_js(code, engine)


def frame_stats(png):
    with Image.open(io.BytesIO(png)) as image:
        gray = image.convert("L")
        extrema = gray.getextrema()
        hist = gray.histogram()
        unique = sum(1 for value in hist if value)
        pixels = list(gray.get_flattened_data() if hasattr(gray, "get_flattened_data") else gray.getdata())
        size = image.size
    span = extrema[1] - extrema[0]
    mean = sum(pixels) / max(1, len(pixels))
    variance = sum((value - mean) ** 2 for value in pixels[::17]) / max(1, len(pixels[::17]))
    return dict(span=span, unique=unique, variance=variance, size=size)


def verify_frames(frames):
    if len(frames) < 2:
        raise SceneCodeError("Need at least two frames to verify motion.")
    stats = [frame_stats(frame) for frame in frames]
    if any(item["span"] < 12 or item["unique"] < 6 or item["variance"] < 8 for item in stats):
        raise SceneCodeError("Rendered frame is blank or nearly uniform.")
    if frames[0] == frames[-1]:
        raise SceneCodeError("Rendered frames are static.")
    return stats


def _palette(scene):
    accent = scene.get("accent") if isinstance(scene.get("accent"), str) else "#71e5d1"
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
        accent = "#71e5d1"
    return accent


def procedural_canvas(scene, idea=""):
    accent = _palette(scene)
    seed = seed_of(idea, scene.get("subtitle", ""), scene.get("title", ""), scene.get("effect", ""))
    title = json.dumps(str(scene.get("title") or scene.get("subtitle") or idea)[:80], ensure_ascii=False)
    subtitle = json.dumps(str(scene.get("subtitle") or "")[:155], ensure_ascii=False)
    metric = json.dumps(str(scene.get("metric") or ""), ensure_ascii=False)
    mood = json.dumps(str(scene.get("mood") or "calm"))
    return f"""function rnd(i){{const x=Math.sin((i+1)*12.9898+{seed})*43758.5453;return x-Math.floor(x);}}
function renderFrame(ctx,t,duration,width,height,scene){{
  const u=duration>0?Math.max(0,Math.min(1,t/duration)):0;
  const accent=(scene&&scene.accent)||{json.dumps(accent)};
  const night={str(bool(re.search(r'шөн|сансар|од|орой', str(scene.get('subtitle',''))+idea))).lower()};
  const g=ctx.createLinearGradient(0,0,width,height);
  g.addColorStop(0,night?'#07101f':'#102033');
  g.addColorStop(1,night?'#1a1030':'#1b3148');
  ctx.fillStyle=g;ctx.fillRect(0,0,width,height);
  for(let i=0;i<90;i++){{
    const x=((rnd(i)*width)+u*width*0.08*(i%5-2)+width)%width;
    const y=((rnd(i+40)*height)+Math.sin(u*6.28+i)*18+height)%height;
    const r=1.2+rnd(i+9)*3.4;
    ctx.globalAlpha=0.25+0.55*rnd(i+3);
    ctx.fillStyle=i%7?accent:'#fff6d8';
    ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();
  }}
  ctx.globalAlpha=1;
  const cx=width*0.5, cy=height*0.46;
  ctx.save();ctx.translate(cx,cy);ctx.rotate(-0.18+u*0.5);
  for(let k=0;k<4;k++){{
    ctx.beginPath();ctx.arc(0,0,70+k*38+10*Math.sin(u*6.28+k),0,Math.PI*2);
    ctx.strokeStyle=accent+(k%2?'aa':'55');ctx.lineWidth=3;ctx.stroke();
  }}
  ctx.restore();
  const bars=5;
  for(let b=0;b<bars;b++){{
    const h=(0.12+0.28*rnd(b+20))*(0.35+0.65*Math.min(1,u*1.4+b*0.08))*height;
    const x=width*0.18+b*width*0.13;
    ctx.fillStyle=b===Math.floor(u*bars)%bars?accent:'#d7e6ff88';
    ctx.fillRect(x,height*0.72-h,width*0.08,h);
  }}
  ctx.fillStyle='#f7fbff';
  ctx.font='700 '+Math.round(width*0.038)+'px sans-serif';
  ctx.textAlign='center';
  ctx.fillText({title},width*0.5,height*0.16);
  ctx.font='500 '+Math.round(width*0.022)+'px sans-serif';
  ctx.fillStyle='#d5e4f7';
  ctx.fillText({subtitle},width*0.5,height*0.86);
  const mark={metric};
  if(mark){{ctx.fillStyle=accent;ctx.font='800 '+Math.round(width*0.07)+'px sans-serif';ctx.fillText(mark,width*0.5,height*0.5);}}
  void {mood};
}}
"""


def procedural_three(scene, idea=""):
    accent = _palette(scene)
    seed = seed_of("3d", idea, scene.get("subtitle", ""), scene.get("title", ""))
    return f"""let world=null;
function rnd(i){{const x=Math.sin((i+1)*78.233+{seed})*23421.631;return x-Math.floor(x);}}
function createThreeScene(THREE,scene,camera,renderer,meta){{
  const accent=new THREE.Color((meta&&meta.accent)||{json.dumps(accent)});
  scene.background=new THREE.Color(0x050814);
  scene.fog=new THREE.FogExp2(0x050814,0.045);
  scene.add(new THREE.HemisphereLight(0xb9d7ff,0x1a120c,0.85));
  const key=new THREE.DirectionalLight(0xfff1d6,2.2);key.position.set(4,7,5);scene.add(key);
  const fill=new THREE.DirectionalLight(0x7eb6ff,0.8);fill.position.set(-5,2,3);scene.add(fill);
  const rim=new THREE.PointLight(accent,2.4,18);rim.position.set(0,2.4,2);scene.add(rim);
  const geo=new THREE.BufferGeometry();
  const pos=new Float32Array(420*3);
  for(let i=0;i<420;i++){{pos[i*3]=(rnd(i)-0.5)*28;pos[i*3+1]=(rnd(i+20)-0.5)*16;pos[i*3+2]=(rnd(i+40)-0.5)*28;}}
  geo.setAttribute('position',new THREE.BufferAttribute(pos,3));
  scene.add(new THREE.Points(geo,new THREE.PointsMaterial({{color:0xfff4d2,size:0.05}})));
  const core=new THREE.Mesh(new THREE.IcosahedronGeometry(1.15,1),new THREE.MeshStandardMaterial({{color:accent,metalness:0.35,roughness:0.28,emissive:accent,emissiveIntensity:0.18}}));
  scene.add(core);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(2.05,0.045,12,80),new THREE.MeshStandardMaterial({{color:0xffe6b0,metalness:0.6,roughness:0.2}}));
  ring.rotation.x=1.1;scene.add(ring);
  const orbs=[];
  for(let i=0;i<6;i++){{
    const mesh=new THREE.Mesh(new THREE.SphereGeometry(0.16+rnd(i)*0.12,18,14),new THREE.MeshStandardMaterial({{color:i%2?accent:0xffc48a,emissive:accent,emissiveIntensity:0.25}}));
    scene.add(mesh);orbs.push(mesh);
  }}
  camera.position.set(0,1.4,6.2);camera.lookAt(0,0,0);
  world={{scene,camera,renderer,core,ring,orbs,rim}};
}}
function update(t,duration){{
  if(!world)return;
  const u=duration>0?t/duration:0;
  world.core.rotation.y=u*Math.PI*2;
  world.core.rotation.x=0.3+Math.sin(u*Math.PI*2)*0.15;
  world.ring.rotation.z=u*Math.PI*1.4;
  world.orbs.forEach((mesh,i)=>{{
    const a=u*Math.PI*2+i*1.047;
    mesh.position.set(Math.cos(a)*2.3,Math.sin(a*1.3)*0.55,Math.sin(a)*2.3);
  }});
  world.camera.position.x=Math.sin(u*Math.PI*2)*1.3;
  world.camera.position.z=6.1-u*0.7;
  world.camera.lookAt(0,0,0);
  world.rim.intensity=2.1+Math.sin(u*12)*0.4;
}}
"""


def procedural_manim(scene, idea=""):
    title = json.dumps(str(scene.get("title") or idea or "RAINY")[:60], ensure_ascii=False)
    subtitle = json.dumps(str(scene.get("subtitle") or "")[:120], ensure_ascii=False)
    accent = _palette(scene)
    return f"""from manim import Scene, Text, Circle, Square, Line, VGroup, FadeIn, Create, UP, DOWN, config
import math

class RainyScene(Scene):
    def construct(self):
        title = Text({title}, font_size=36, color="{accent}")
        caption = Text({subtitle}, font_size=24, color="#f4f7ff")
        ring = Circle(radius=1.5, color="{accent}")
        box = Square(side_length=1.1, color="#ffe6b0")
        axis = Line([-3, -1.6, 0], [3, -1.6, 0], color="#83baff")
        group = VGroup(ring, box, axis)
        self.play(FadeIn(title.to_edge(UP)), Create(group), FadeIn(caption.to_edge(DOWN)))
        self.play(box.animate.rotate(math.pi/3), ring.animate.scale(1.12))
        self.wait(0.4)
"""


def procedural_code(scene, idea="", engine=None):
    engine = engine or choose_engine(
        f"{idea} {scene.get('subtitle', '')} {scene.get('title', '')}",
        scene.get("layout", ""), scene.get("recipe", ""),
    )
    if engine == "three":
        return engine, procedural_three(scene, idea)
    if engine == "manim":
        # Preview still needs a deterministic canvas/three program.
        preview = "three" if choose_engine(str(scene.get("subtitle", "")), scene.get("layout", ""), scene.get("recipe", "")) == "three" else "canvas"
        return preview, (procedural_three if preview == "three" else procedural_canvas)(scene, idea)
    return "canvas", procedural_canvas(scene, idea)


def attach_procedural(idea, scenes):
    result = []
    for index, scene in enumerate(scenes):
        item = dict(scene)
        engine, code = procedural_code(item, idea)
        item.update(engine=engine, sceneCode=code, codeSource="procedural", seed=seed_of(idea, index, item.get("subtitle", "")))
        if choose_engine(f"{idea} {item.get('subtitle', '')}", item.get("layout", ""), item.get("recipe", "")) == "manim":
            item["manimCode"] = procedural_manim(item, idea)
        result.append(item)
    return result
