"""Local Code2Video backend. AI writes Manim when a model is available."""
from pathlib import Path
import json
import shutil

from agent_core import TeachingVideoAgent, base_class
from local_runtime import infer, installed_model
from scene_code import SceneCodeError, procedural_manim, validate_manim

MOTIFS = ("orbit","chain","bars","pulse","triangle","grid","wave")
ENTRANCES = ("grow","draw","fade")
SCHEMA = {"type":"object","properties":{
    "visual":{"type":"string","enum":list(MOTIFS)},
    "entrance":{"type":"string","enum":list(ENTRANCES)}},
    "required":["visual","entrance"],"additionalProperties":False}
CODE_SCHEMA = {"type":"object","additionalProperties":False,
               "properties":{"engine":{"type":"string"},"code":{"type":"string"}},
               "required":["code"]}


def choose_code(prompt,max_tokens):
    details=prompt.partition("- Title:")[2][:540]
    if not installed_model():
        text=details.casefold()
        mode="bars" if any(k in text for k in ("%","тоо","kpi","өсөлт")) else "orbit" if any(k in text for k in ("сансар","атом","од")) else "chain"
        return f'lesson({MOTIFS.index(mode)}, {ENTRANCES.index("draw")})', {}
    error=""
    for attempt in range(3):
        try:
            decision=infer(
                "Write a complete Manim Scene for this Mongolian lesson. "
                "Return JSON {\"engine\":\"manim\",\"code\":\"from manim import *\\nclass RainyScene(Scene):\\n    def construct(self):\\n        ...\"}. "
                "Import only manim and math. No filesystem or network. "
                + (("Fix this error: "+error) if error else "")
                + "\n"+details,
                CODE_SCHEMA, lambda: None, tokens=1600, coding=True)
            code=validate_manim(decision["code"])
            Path("generated_manim.py").write_text(code, encoding="utf8")
            return "lesson(0, 0)", {"manim": code}
        except (SceneCodeError, KeyError, ValueError, TypeError) as exc:
            error=str(exc)[:400]
    decision=infer("Монгол хичээлийг Manim-аар дүрсэл. Visual болон entrance сонго. "
                   "Illustrate this Mongolian lesson in Manim. Select a visual and entrance. "
                   "Use orbit for astronomy or atoms, bars for numbers and KPI, chain for steps and timelines. "
                   "Do not treat historical years as chart values. "
                   f"Visuals {MOTIFS}. Entrances {ENTRANCES}. "
                   'Output JSON {"visual":"chain","entrance":"draw"}.\n'+details,
                   SCHEMA,lambda:None)
    mode=decision["visual"]
    transition=decision["entrance"]
    return f'lesson({MOTIFS.index(mode)}, {ENTRANCES.index(transition)})', {}


def generate(work):
    doc=json.loads((work/"timeline.json").read_text(encoding="utf8"))
    # Prefer stored or freshly generated Manim when every scene already has code.
    generated=[]
    for scene in doc["scenes"]:
        code=scene.get("manimCode") or ""
        if code:
            try:
                generated.append(validate_manim(code))
                continue
            except SceneCodeError:
                pass
        generated.append("")
    if all(generated):
        (work/"rainy.py").write_text("\n\n".join(generated), encoding="utf8")
        (work/"timeline.json").write_text(json.dumps(doc,ensure_ascii=False),encoding="utf8")
        return
    agent=TeachingVideoAgent()
    agent.learning_topic=doc["title"]
    agent.output_dir=work
    agent.use_assets=False
    agent.section_codes={}
    agent.max_code_token_length=512
    agent.max_regenerate_tries=1
    agent.token_usage={"prompt_tokens":0,"completion_tokens":0,"total_tokens":0}
    agent.API=choose_code
    agent.generate_outline()
    sections=agent.generate_storyboard()
    if len(sections)!=len(doc["scenes"]):
        raise ValueError("Invalid storyboard")
    allowed={f"lesson({i}, {j})":[i,j] for i in range(len(MOTIFS)) for j in range(len(ENTRANCES))}
    for i,section in enumerate(sections):
        if section.id!=f"section_{i+1}":
            raise ValueError("Invalid section")
        result=agent.generate_section_code(section).strip()
        key=result.removeprefix(base_class.strip()).strip()
        if key in allowed:
            doc["scenes"][i]["instruction"]=allowed[key]
        else:
            doc["scenes"][i]["manimCode"]=procedural_manim(doc["scenes"][i], doc["title"])
            doc["scenes"][i]["instruction"]=[0, 0]
    (work/"timeline.json").write_text(json.dumps(doc,ensure_ascii=False),encoding="utf8")
    if (work/"generated_manim.py").is_file() and installed_model():
        shutil.copyfile(work/"generated_manim.py", work/"rainy.py")
    else:
        shutil.copyfile(Path(__file__).with_name("lesson.py"), work/"rainy.py")


if __name__=="__main__":
    generate(Path.cwd())
