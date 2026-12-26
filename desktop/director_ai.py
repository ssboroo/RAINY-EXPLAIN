"""Template-guided director sized for Qwen3-1.7B and the 133 Explainer styles."""
from __future__ import annotations

import re

import local_runtime as runtime
from film import list_styles, narration_from_prompt, pick_style, write_scene

STYLE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "style": {"type": "string"},
        "title": {"type": "string"},
        "lines": {
            "type": "array",
            "minItems": 3,
            "maxItems": 6,
            "items": {"type": "string"},
        },
    },
    "required": ["style", "lines"],
}


def _ids():
    return [item["id"] for item in list_styles()]


def compact_prompt(prompt, script, chosen, styles):
    ids = ",".join(styles)
    return (
        "JSON only. No HTML. No markdown.\n"
        "Understand the Mongolian prompt. Pick one style id from the allowed list.\n"
        "Write 3-6 short Mongolian Cyrillic narration lines, max 90 characters each.\n"
        "Keep facts and numbers. Do not invent English voiceover.\n"
        f"Allowed styles: {ids}\n"
        f"User style: {chosen or 'auto'}\n"
        f"Prompt: {prompt}\n"
        f"Script: {script}\n"
        'Return {"style":"kurzgesagt-cosmos","title":"...","lines":["...","...","..."]}'
    )


def plan_film(prompt, script="", chosen="", check=lambda: None):
    styles = _ids()
    style = pick_style(prompt, chosen if chosen and chosen != "auto" else "")
    lines = narration_from_prompt(prompt, script)
    title = " ".join((prompt or style["title"]).split())[:80]
    if runtime.installed_model():
        try:
            result = runtime.infer(
                compact_prompt(prompt, script, chosen, styles),
                STYLE_SCHEMA, check, tokens=420, writing=True,
            )
            picked = str(result.get("style") or "")
            if (not chosen or chosen == "auto") and picked in styles:
                style = pick_style(prompt, picked)
            cleaned = []
            for line in result.get("lines") or []:
                text = " ".join(str(line).split())[:120]
                if text and re.search(r"[А-Яа-яӨөҮүЁё]", text):
                    cleaned.append(text)
            if len(cleaned) >= 3:
                lines = cleaned[:6]
            if result.get("title"):
                title = str(result["title"])[:80]
        except InterruptedError:
            raise
        except Exception:
            pass
    return dict(style=style, title=title, lines=lines, auto=not chosen or chosen == "auto")


def write_directed_scene(work, plan, aspect="16:9"):
    return write_scene(work, plan["style"], plan["title"], plan["lines"], aspect)
