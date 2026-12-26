"""Adapt the pinned Code2Video agent to run without cloud SDKs."""
import ast
import shutil
from pathlib import Path


def prepare(dst):
    names={"generate_outline","generate_storyboard","generate_section_code","_request_api_and_track_tokens"}
    src=ast.parse((dst/"agent.py").read_text(encoding="utf8"))
    classes={n.name:n for n in src.body if isinstance(n,ast.ClassDef)}
    agent=classes["TeachingVideoAgent"]
    agent.body=[n for n in agent.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in agent.body}==names
    utils=ast.parse((dst/"utils.py").read_text(encoding="utf8"))
    nodes=[n for n in utils.body if isinstance(n,ast.FunctionDef) and n.name in
           ("replace_base_class","extract_json_from_markdown")]
    nodes.extend([classes["Section"],classes["TeachingOutline"],agent])
    out="""# Adapted from showlab/Code2Video. See LICENSE and UPSTREAM.txt.
import json, re
from dataclasses import dataclass
from typing import List, Dict, Any
from stage1 import get_prompt1_outline
from stage2 import get_prompt2_storyboard
from stage3 import get_prompt3_code, get_regenerate_note
from base_class import base_class
"""
    (dst/"agent_core.py").write_text(out+"\n\n".join(ast.unparse(n) for n in nodes)+"\n",encoding="utf8")
    for file in ["local_agent.py","local_runtime.py","lesson.py","model_manager.py","scene_code.py"]:
        shutil.copy2(Path(__file__).resolve().parents[1]/"desktop"/file,dst/file)


if __name__=="__main__":
    prepare(Path("runtime/code2video"))
