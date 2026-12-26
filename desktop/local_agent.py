"""Local Code2Video backend with constrained Manim drawing instructions."""
from pathlib import Path
import json
import shutil

from agent_core import TeachingVideoAgent, base_class
from local_runtime import infer, installed_model

MOTIFS = ("orbit","chain","bars","pulse","triangle","grid","wave")
ENTRANCES = ("grow","draw","fade")
SCHEMA = {"type":"object","properties":{
    "visual":{"type":"string","enum":list(MOTIFS)},
    "entrance":{"type":"string","enum":list(ENTRANCES)}},
    "required":["visual","entrance"],"additionalProperties":False}


def choose_code(prompt,max_tokens):
    details=prompt.partition("- Title:")[2][:540]
    if not installed_model():
        text=details.casefold()
        mode="bars" if any(k in text for k in ("%","тоо","kpi","өсөлт")) else "orbit" if any(k in text for k in ("сансар","атом","од")) else "chain"
        return f'lesson({MOTIFS.index(mode)}, {ENTRANCES.index("draw")})', {}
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
    # Preserve the user's narration with Code2Video's existing-script path.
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
        doc["scenes"][i]["instruction"]=allowed[result.removeprefix(base_class.strip()).strip()]
    (work/"timeline.json").write_text(json.dumps(doc,ensure_ascii=False),encoding="utf8")
    shutil.copyfile(Path(__file__).with_name("lesson.py"), work/"rainy.py")


if __name__=="__main__":
    generate(Path.cwd())
