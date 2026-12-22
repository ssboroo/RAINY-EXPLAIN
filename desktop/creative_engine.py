"""Offline HTML Canvas scene renderer and local Qwen/Ollama planner.

The planner returns declarative JSON, never executable model-produced code.
The Canvas renderer can work with no model at all.
"""
from pathlib import Path
import json
import os
import subprocess
import urllib.request

SUPPORTED_ENGINES = {
    "canvas": "HTML Canvas + JavaScript (offline)",
    "manim": "Manim Community (optional local adapter)",
    "motion-canvas": "Motion Canvas (optional local adapter)",
    "hyperframes": "HyperFrames (optional local adapter)",
    "givemotion": "GiveMotion (optional local adapter)",
    "code2video": "Code2Video (optional local adapter)",
}

def plan_prompt(idea, lines):
    return (
        "You are a video art director. Output ONLY a JSON object with a 'scenes' array. "
        "Each scene has 'title', 'subtitle', 'accent' hex color and 'effect' "
        "(one of: particles, chart, orbit, waves). Keep the original facts. "
        "Never include JavaScript or HTML. Provide exactly one scene per line. "
        "Answer in the original language.\n"
        + json.dumps({"idea": idea, "lines": lines}, ensure_ascii=False)
    )

def validate_plan(plan, expected):
    if not isinstance(plan, dict) or not isinstance(plan.get("scenes"), list):
        raise ValueError("AI төлөвлөгөөний бүтэц буруу.")
    if len(plan["scenes"]) != expected or expected > 60:
        raise ValueError("Үзэгдлийн тоо таарахгүй байна.")
    result=[]
    for item in plan["scenes"]:
        if not isinstance(item,dict):
            raise ValueError("Үзэгдэл буруу байна.")
        title=str(item.get("title", ""))[:110]
        subtitle=str(item.get("subtitle", ""))[:240]
        effect=item.get("effect", "particles")
        accent=item.get("accent", "#72f0d2")
        if not isinstance(accent,str) or len(accent)!=7 or accent[0]!="#" or any(c not in "0123456789abcdefABCDEF" for c in accent[1:]):
            accent="#72f0d2"
        if effect not in ("particles", "chart", "orbit", "waves"):
            effect="particles"
        result.append({"title": title,"subtitle":subtitle,"effect":effect,"accent":accent})
    return result

def local_plan(idea, lines, endpoint="http://127.0.0.1:11434/api/generate",
               model="qwen2.5-coder:0.5b"):
    if not endpoint.startswith(("http://127.0.0.1:", "http://localhost:")):
        raise ValueError("Зөвхөн локал AI сервер зөвшөөрнө.")
    payload=json.dumps({"model":model,"prompt":plan_prompt(idea,lines),
                        "stream":False,"format":"json"}).encode()
    request=urllib.request.Request(endpoint,data=payload,
                                   headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=180) as response:
        body=json.loads(response.read(2_000_000).decode())
    return validate_plan(json.loads(body["response"]),len(lines))

def heuristic_plan(idea, lines):
    effects=("particles","waves","orbit","chart")
    return [{"title": idea[:110] if i==0 else line[:65],
             "subtitle":line[:240], "effect":effects[i%len(effects)],
             "accent":("#72f0d2","#8eabff","#f8b86a","#b98dfc")[i%4]}
            for i,line in enumerate(lines)]

def export_canvas_html(output, idea, lines, plan=None):
    """Creates a standalone playable HTML file; no network or remote scripts."""
    scenes=validate_plan({"scenes":plan},len(lines)) if plan else heuristic_plan(idea,lines)
    template=Path(__file__).with_name("canvas_player.html").read_text(encoding="utf8")
    data=json.dumps(scenes,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e")
    rendered=template.replace("__RAINY_SCENES__",data)
    path=Path(output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(rendered,encoding="utf8")
    return path

def render_canvas_mp4(html, output, ffmpeg, browser=None):
    """Optional adapter entry point. Requires an installed local browser renderer.

    No fake MP4 is produced when the renderer is absent. Full integration pending.
    """
    raise NotImplementedError("Canvas → MP4 шаардлагатай локал кадр бичигч хараахан холбогдоогүй.")

def engine_status():
    import importlib.util, shutil
    return {
        "canvas": True,
        "manim": importlib.util.find_spec("manim") is not None,
        "motion-canvas": bool(shutil.which("node")),
        "hyperframes": False,
        "givemotion": False,
        "code2video": False,
        "local_qwen": bool(shutil.which("ollama")) or bool(os.getenv("RAINY_LOCAL_LLM")),
    }
