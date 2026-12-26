"""Exercise real optional tools with generated media in the adapter CI job."""
from pathlib import Path
import subprocess
import tempfile

from engine import assemble
from interchange import projects, external_render
from workspace import fresh, read_project


def verify():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        lines = ["Өглөөний кофе.", "Хямдрал 20%."]
        doc = fresh("Кофе", lines)
        doc["size"] = [640,360]
        wave = root/"tone.wav"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=440:duration=0.8",wave],check=True)
        from engine import RECORD_VOICE
        lengths = assemble(root,lines,RECORD_VOICE,100,{0:wave,1:wave},lambda n:None,lambda:None)
        for key,value in projects(doc,lengths).items():
            target = root/key
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_text(value,encoding="utf8")
        data = read_project(root/"Code2Video"/"storyboard.json")
        assert [s["subtitle"] for s in data["scenes"]] == lines
        html = (root/"HyperFrames"/"index.html").read_text(encoding="utf8")
        assert "Өглөөний кофе." in html and "Хямдрал 20%." in html
        assert 'lang="mn"' in html and "Noto Sans" in html
        from templates import apply, catalog
        assert any(item["id"]=="blindtech-atom" for item in catalog())
        applied = apply("history-timeline")
        timed = projects(applied, [24]*len(applied["scenes"]))
        assert "1206" in timed["HyperFrames/index.html"]
        external_render("manim",root/"test.mp4",doc,(root,lengths),lambda:None,print)
        subprocess.run(["ffmpeg","-v","error","-i",root/"test.mp4","-map","0:v","-map","0:a",
                        "-f","null","-"],check=True)
        subprocess.run(["npm","install","--no-audit","--no-fund"],cwd=root/"MotionCanvas",check=True)
        subprocess.run(["npx","--no-install","vite","build"],cwd=root/"MotionCanvas",check=True)


if __name__=="__main__":
    verify()
