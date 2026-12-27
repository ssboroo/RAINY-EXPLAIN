"""Build the Windows CPU runtime. Downloads happen on the build machine only."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

ROOT = Path("runtime").resolve()
SOURCE = Path(__file__).resolve().parent.parent
QWEN = "https://registry.ollama.ai/v2/library/qwen3/"
LLAMA = "https://github.com/ggml-org/llama.cpp/releases/download/b13608/llama-b13608-bin-win-cpu-x64.zip"
LLAMA_SHA = "0ebd2c0d37b17218c520282cb0365f98d64b43ced0feee1c2ed56839f347a244"
AGENT = "637509294e936b231d220bb555cf74eeedcb9dfd"


def fetch(url, path, digest=None):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"Accept":"application/vnd.docker.distribution.manifest.v2+json"} if "manifests/" in url else {})
            with urllib.request.urlopen(req,timeout=120) as response, path.open("wb") as dest:
                shutil.copyfileobj(response,dest)
            with path.open("rb") as f:
                sha = hashlib.file_digest(f,"sha256").hexdigest()
            print(path.name, path.stat().st_size, sha, flush=True)
            if digest and sha != digest:
                raise ValueError("Unexpected SHA-256 for "+path.name)
            return path
        except OSError:
            if attempt==2:
                raise
            time.sleep(2**attempt)


def run(args, cwd=None, env=None):
    subprocess.run([str(v) for v in args],check=True,cwd=cwd,env=env)


def qwen(tmp):
    ai=ROOT/"ai"
    ai.mkdir()
    manifest=fetch(QWEN+"manifests/0.6b",ai/"manifest.json","7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435")
    layers=json.loads(manifest.read_bytes())["layers"]
    model=next(x for x in layers if x["mediaType"].endswith(".model"))
    license_layer=next(x for x in layers if x["mediaType"].endswith(".license"))
    for layer,filename in ((model,"qwen.gguf"),(license_layer,"Qwen-LICENSE.txt")):
        sha=layer["digest"]
        dest=fetch(QWEN+"blobs/"+sha,ai/filename,sha.removeprefix("sha256:"))
        if dest.stat().st_size!=layer["size"]:
            raise ValueError("Unexpected model layer size")
    if model["size"] != 522_640_096:
        raise ValueError("Expected Qwen3 0.6B")
    with zipfile.ZipFile(fetch(LLAMA,tmp/"llama.zip",LLAMA_SHA)) as archive:
        archive.extractall(tmp/"llama")
    exe=next((tmp/"llama").rglob("llama-completion.exe"))
    for file in exe.parent.iterdir():
        if file.is_file() and (file.suffix.lower()==".dll" or file==exe or "license" in file.name.lower()):
            shutil.copy2(file,ai)
    fetch("https://raw.githubusercontent.com/ggml-org/llama.cpp/b13608/LICENSE",ai/"llama-LICENSE.txt")
    run([ai/exe.name,"--version"])


def javascript(tmp):
    js=ROOT/"js"
    js.mkdir()
    node=Path(shutil.which("node"))
    shutil.copy2(node,js/"node.exe")
    node_version=subprocess.check_output([node,"--version"],text=True).strip()
    fetch(f"https://raw.githubusercontent.com/nodejs/node/{node_version}/LICENSE",js/"Node-LICENSE.txt")
    (js/"package.json").write_text('{"private":true}',encoding="utf8")
    run([shutil.which("npm.cmd"),"install","--no-fund","--no-audit","--ignore-scripts",
         "hyperframes@0.10.61","givemotion@0.1.9","@ffprobe-installer/ffprobe@2.1.2"],cwd=js)
    probe=subprocess.check_output([js/"node.exe","-p","require('@ffprobe-installer/ffprobe').path"],cwd=js,text=True).strip()
    shutil.copy2(probe,ROOT/"ffprobe.exe")
    for module,entry in (("hyperframes","bin/hyperframes.mjs"),("givemotion","src/cli.js")):
        path=js/"node_modules"/module/entry
        if not path.is_file():
            raise FileNotFoundError(path)
    fetch("https://raw.githubusercontent.com/heygen-com/hyperframes/main/LICENSE",js/"HyperFrames-LICENSE.txt")
    run([ROOT/"ffprobe.exe","-version"])


def browser(tmp):
    env={**os.environ,"PLAYWRIGHT_BROWSERS_PATH":str(tmp/"browsers")}
    run([sys.executable,"-m","playwright","install","chromium"],env=env)
    browser=next((tmp/"browsers").rglob("chrome.exe"))
    shutil.copytree(browser.parent,ROOT/"browser")
    # The editor needs a visible browser, the CLI renderers need headless CDP.
    shell=next((tmp/"browsers").rglob("chrome-headless-shell.exe"))
    shutil.copytree(shell.parent,ROOT/"shell")
    fetch("https://raw.githubusercontent.com/chromium/chromium/main/LICENSE",ROOT/"Chromium-LICENSE.txt")


def python_tools(tmp):
    home=ROOT/"python"
    home.mkdir()
    archive=fetch("https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip",tmp/"python.zip")
    with zipfile.ZipFile(archive) as z:
        z.extractall(home)
    (home/"python311._pth").write_text("python311.zip\n.\nLib/site-packages\n../code2video\nimport site\n")
    run([sys.executable,"-m","pip","install","--disable-pip-version-check","--no-compile",
         "--target",home/"Lib/site-packages","manim==0.19.0","numpy<2.3","psutil","setuptools<81"])
    cli=home/"python.exe"
    run([cli,"-I","-m","manim","--version"])
    files=ROOT/"code2video"
    files.mkdir()
    for name in ["LICENSE","src/agent.py","src/utils.py","prompts/stage1.py","prompts/stage2.py",
                 "prompts/stage3.py","prompts/base_class.py"]:
        fetch(f"https://raw.githubusercontent.com/showlab/Code2Video/{AGENT}/{name}",files/Path(name).name)
    (files/"UPSTREAM.txt").write_text("https://github.com/showlab/Code2Video/tree/"+AGENT+
            "\nRAINY uses the local outline, storyboard and code stages with constrained Qwen and Manim.\n")


EXPLAINER = "59c67820c7d50dedc981f2fb9fe688d1c129d707"

def explainer(tmp):
    # Pin all upstream code, styles, full skill/reference files and license.
    root=ROOT/"explainer-video"
    checkout=tmp/"explainer-checkout"
    run(["git","init",checkout])
    run(["git","-C",checkout,"fetch","--depth","1","https://github.com/doorlessai/explainer-video.git",EXPLAINER])
    run(["git","-C",checkout,"checkout","--detach",EXPLAINER])
    shutil.copytree(checkout,root,ignore=shutil.ignore_patterns(".git"))
    run([shutil.which("npm.cmd"),"ci","--ignore-scripts","--no-fund","--no-audit"],cwd=root)
    if len(list((root/"styles").glob("*/style.json")))!=133:
        raise ValueError("Expected 133 Explainer Video styles")
    if not (root/"skills/explainer-video/SKILL.md").is_file():
        raise ValueError("Missing Explainer Video skill")

def main():
    if not sys.platform.startswith("win") or sys.version_info[:2]!=(3,11):
        raise SystemExit("Use Windows x64 with Python 3.11")
    import imageio_ffmpeg
    ROOT.mkdir(exist_ok=True)
    shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), ROOT/"ffmpeg.exe")
    with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor(max_workers=5) as pool:
        tasks={pool.submit(fn, Path(temp)):fn.__name__ for fn in (qwen,javascript,browser,python_tools,explainer)}
        failures=[]
        for task in as_completed(tasks):
            try:
                task.result()
                print("Verified",tasks[task],flush=True)
            except Exception as exc:
                failures.append(exc)
                print("::error::"+tasks[task]+" "+str(exc),flush=True)
        if failures:
            raise failures[0]
    print("Bundle bytes",sum(f.stat().st_size for f in ROOT.rglob("*") if f.is_file()))


if __name__=="__main__":
    main()
