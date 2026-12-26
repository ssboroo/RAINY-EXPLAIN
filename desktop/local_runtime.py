"""Installed private runtimes are resolved relative to the application, never the project."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit
import http.client

import model_manager

FROZEN = getattr(sys,"frozen",False)
ROOT = (Path(sys.executable).parent if FROZEN else Path(__file__).resolve().parents[1])/"runtime"
if Path(__file__).parent.name=="code2video":
    ROOT=Path(__file__).resolve().parents[1]
CHROME = ROOT/"browser/chrome.exe"
SHELL = ROOT/"shell/chrome-headless-shell.exe"
PYTHON = ROOT/"python/python.exe"
NODE = ROOT/"js/node.exe"
GGUF = ROOT/"ai/qwen.gguf"
LLAMA = ROOT/"ai/llama-completion.exe"
C2V = ROOT/"code2video/local_agent.py"
TOOLS = {"hyperframes": "hyperframes/bin/hyperframes.mjs", "givemotion": "givemotion/src/cli.js"}


def selected_model():
    custom=os.getenv("RAINY_QWEN_GGUF")
    if custom:
        p=Path(custom)
        if p.is_absolute() and p.is_file() and p.suffix.lower()==".gguf":
            with p.open("rb") as f:
                if f.read(4)==b"GGUF":return p
    managed=model_manager.active_path()
    if managed:
        return managed
    if GGUF.is_file():
        with GGUF.open("rb") as f:
            if f.read(4)==b"GGUF":
                return GGUF
    return None


def local_ready():
    model=selected_model()
    return bool(model and (LLAMA.is_file() or (not FROZEN and shutil.which("llama-completion"))))


def api_ready():
    return model_manager.api_config() is not None


def installed_model():
    return local_ready() or api_ready()


def llama_binary():
    if LLAMA.is_file():
        return LLAMA
    found=None if FROZEN else shutil.which("llama-completion")
    if found:
        return Path(found)
    raise FileNotFoundError("llama-completion олдсонгүй.")


def command(kind):
    if kind=="manim" and PYTHON.is_file():
        return [str(PYTHON),"-I","-X","utf8","-m","manim"]
    if kind in TOOLS and NODE.is_file():
        path=ROOT/"js/node_modules"/TOOLS[kind]
        if path.is_file():
            return [str(NODE),str(path)]
    if not FROZEN and kind in ("manim",*TOOLS):
        exe=shutil.which(kind)
        if exe:
            return [exe]
    return []


def environment():
    env=dict(os.environ)
    for name in ("PYTHONPATH","PYTHONHOME","NODE_OPTIONS","NODE_PATH","GIVEMOTION_CHROME_ARGS"):
        env.pop(name,None)
    env.update(HYPERFRAMES_NO_TELEMETRY="1",HYPERFRAMES_NO_UPDATE_CHECK="1",HYPERFRAMES_NO_AUTO_INSTALL="1",
               GIVEMOTION_NO_SKILL_NOTE="1",NO_COLOR="1",PYTHONUTF8="1")
    if SHELL.is_file():
        # Both CLIs use temporary loopback servers. Keep them off system proxies
        # and select the private shell even if system Chrome is installed.
        env.update(CHROME_PATH=str(SHELL), PUPPETEER_EXECUTABLE_PATH=str(SHELL),
                   HYPERFRAMES_BROWSER_PATH=str(SHELL), PRODUCER_HEADLESS_SHELL_PATH=str(SHELL),
                   GIVEMOTION_CHROME=str(SHELL), GIVEMOTION_CHROME_KIND="shell",
                   NO_PROXY="localhost,127.0.0.1,::1", no_proxy="localhost,127.0.0.1,::1")
    if (ROOT/"ffmpeg.exe").is_file():
        paths=[ROOT, NODE.parent, PYTHON.parent]
        if FROZEN:
            system=Path(os.environ["SystemRoot"])
            paths+=[system/"System32",system]
        else:
            paths.append(env.get("PATH",""))
        env["PATH"]=os.pathsep.join(map(str,paths))
        for tool in ("FFMPEG","FFPROBE"):
            path=str(ROOT/(tool.lower()+".exe"))
            env[tool+"_PATH"]=env["HYPERFRAMES_"+tool+"_PATH"]=path
    return env


def execute(cmd, cwd, check, timeout=1800, logname="render.log", output=None):
    """Wait in short intervals and terminate child renderers when the export is cancelled."""
    deadline=time.monotonic()+timeout
    check()
    log_path=cwd/logname
    with log_path.open("wb") as log, subprocess.Popen(
            cmd, cwd=cwd, env=environment(), stdin=subprocess.DEVNULL,
            stdout=output or log, stderr=log) as proc:
        try:
            while proc.poll() is None:
                check()
                if time.monotonic()>deadline:
                    raise TimeoutError("Боловсруулах хугацаа хэтэрлээ.")
                try:
                    proc.wait(.15)
                except subprocess.TimeoutExpired:
                    pass
        except BaseException:
            if os.name=="nt":
                subprocess.run([str(Path(os.environ["SystemRoot"])/"System32/taskkill.exe"),
                                "/PID",str(proc.pid),"/T","/F"],capture_output=True)
            if proc.poll() is None:
                proc.kill()
            raise
    check()
    if proc.returncode:
        tail=log_path.read_text(encoding="utf8",errors="replace")[-1800:]
        raise RuntimeError(f"{Path(cmd[0]).stem} ({proc.returncode}) {tail}")


def _decision(path):
    result=path.read_text(encoding="utf8",errors="replace")
    if "{" not in result:
        raise ValueError("Qwen хариу буцаасангүй.")
    return json.JSONDecoder().raw_decode(result[result.index("{"):])[0]


def _parse_json(text):
    if "{" not in text:
        raise ValueError("Qwen хариу буцаасангүй.")
    return json.JSONDecoder().raw_decode(text[text.index("{"):])[0]


def api_infer(prompt, schema, check, tokens=512, writing=False, coding=False):
    cfg=model_manager.api_config()
    if not cfg:
        raise ValueError("API холболт тохируулаагүй.")
    system=("Return only one valid JSON object. Match scene order. Do not invent text. "
            "Understand Mongolian Cyrillic and common Latinized Mongolian.")
    if writing:
        system="Compose original Mongolian Cyrillic narration. Return only one valid JSON object."
    if coding:
        system=("You write deterministic animation code. Return only one valid JSON object "
                "with engine and code. Understand Mongolian prompts. No icons or clip-art.")
    parsed=urlsplit(cfg["base"])
    path=(parsed.path.rstrip("/") or "")+"/chat/completions"
    payload=json.dumps({
        "model":cfg["model"],
        "temperature":0,
        "max_tokens":tokens,
        "response_format":{"type":"json_object"},
        "messages":[
            {"role":"system","content":system+" Schema: "+json.dumps(schema,ensure_ascii=False)},
            {"role":"user","content":prompt},
        ],
    }).encode()
    headers={"Content-Type":"application/json"}
    if cfg["key"]:
        headers["Authorization"]="Bearer "+cfg["key"]
    check()
    if parsed.scheme=="https":
        conn=http.client.HTTPSConnection(parsed.hostname, parsed.port or 443, timeout=120)
    else:
        conn=http.client.HTTPConnection(parsed.hostname, parsed.port or 80, timeout=120)
    try:
        conn.request("POST", path, payload, headers)
        result=conn.getresponse()
        body=result.read(2_000_000)
        if result.status!=200:
            raise ValueError(f"API HTTP {result.status}")
        data=json.loads(body)
        content=data["choices"][0]["message"]["content"]
        if isinstance(content, list):
            content="".join(part.get("text","") if isinstance(part, dict) else str(part) for part in content)
        return _parse_json(str(content))
    finally:
        conn.close()


def infer(prompt, schema, check, tokens=512,writing=False,coding=False):
    """CPU llama.cpp completion, or a configured OpenAI-compatible endpoint."""
    if local_ready():
        system=("Return only one valid JSON object. Match scene order. Do not invent text. "
                "Understand Mongolian Cyrillic and common Latinized Mongolian.")
        if writing:system="Compose original Mongolian Cyrillic narration. Return only one valid JSON object."
        if coding:system=("You write deterministic animation code. Return only one valid JSON object "
                          "with engine and code. Understand Mongolian prompts. No icons or clip-art.")
        text=(f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n"
              +prompt.replace("<|","< |")+"<|im_end|>\n<|im_start|>assistant\n")
        last_error=None
        model=selected_model()
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)
            (work/"prompt.txt").write_text(text,encoding="utf8")
            (work/"schema.json").write_text(json.dumps(schema),encoding="utf8")
            command=[str(llama_binary()),"-m",str(model),"-f","prompt.txt","-jf","schema.json",
                     "-n",str(tokens),"-c","4096","-t",str(max(1,min(6,(os.cpu_count() or 2)-1))),
                     "--no-conversation","--no-display-prompt","--no-warmup","--no-escape",
                     "--simple-io","--temp","0","--seed","42"]
            timeout=600 if model and model.is_file() and model.stat().st_size>1_500_000_000 else 360
            for attempt in range(2):
                crashed=None
                with (work/"decision.json").open("wb") as out:
                    try:
                        execute(command,work,check,timeout=timeout,logname=f"llama-{attempt}.log",output=out)
                    except RuntimeError as exc:
                        crashed=exc
                try:
                    return _decision(work/"decision.json")
                except (ValueError,json.JSONDecodeError) as exc:
                    last_error=crashed or exc
            raise last_error
    if api_ready():
        return api_infer(prompt, schema, check, tokens, writing, coding)
    raise ValueError("Дотоод загвар олдсонгүй. Загвар татах эсвэл API холбоно уу.")
