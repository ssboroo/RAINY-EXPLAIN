"""Exchange native, editable source projects. Never execute imported or LLM-generated code."""
import html
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
import local_runtime as runtime
from engine import encoder, install, mix_audio

MANIM = Path(__file__).with_name('lesson.py').read_text(encoding='utf8')

MOTION = '''import {makeScene2D, Txt} from '@motion-canvas/2d';
import {createRef, waitFor} from '@motion-canvas/core';
import movie from './timeline.json';

export default makeScene2D(function* (view) {
  view.fill('#0b1121');
  const width = movie.size[0] * .85;
  for (const s of movie.scenes) {
    const title = createRef<Txt>();
    const caption = createRef<Txt>();
    view.add(new Txt({ref:title, text:s.title || s.subtitle, fill:s.accent,
      fontSize:width/12, width, textWrap:true, textAlign:'center', y:-100, opacity:0}));
    if (movie.captions) view.add(new Txt({ref:caption, text:s.subtitle, fill:'white', width, textWrap:true,
      fontSize:width/35, textAlign:'center', y:movie.size[1]*.28}));
    const duration = s.frames/30;
    const entrance = Math.min(.45, duration/2);
    yield* title().opacity(1, entrance);
    yield* waitFor(duration-entrance);
    title().remove();
    if (movie.captions) caption().remove();
  }
});
'''


def composition(movie, give):
    from glyphs import MASKS
    from frames import subjects
    w,h = movie["size"]
    short = min(w,h)
    total = sum(s["frames"] for s in movie["scenes"])/30
    opening = ('<main data-sequence>' if give else
               f'<main data-composition-id="main" data-no-timeline data-start="0" data-duration="{total}" data-width="{w}" data-height="{h}">')
    # Use only local assets. A luminance mask turns the packaged monochrome
    # Tabler glyphs into transparent, accent-coloured illustrations.
    out = [f'<!doctype html><html lang="mn" data-width="{w}" data-height="{h}" data-fps="30">',
           f'<head><meta charset="utf-8"><style>body,main{{width:{w}px;height:{h}px;margin:0;overflow:hidden}}',
           f'section{{font-size:{short}px;position:absolute;inset:0;font-family:"Noto Sans","Segoe UI",Arial,sans-serif;overflow:hidden;',
           'background:radial-gradient(ellipse at 72% 42%,var(--tint),transparent 56%),linear-gradient(135deg,#080f21,#15273e);color:white}',
           'section.kinetic,section.editorial{background:#f3ead7;color:#1b2433}',
           'section.split{background:#10243f;color:#f7f1e4}',
           'section.liquid{background:linear-gradient(180deg,#08343a,#04161c)}',
           'section.bars,section.orbit{background:#050814}',
           'section.bento{background:#0b1220}',
           'section.timeline{background:#10160f}',
           'section.kinetic h1,section.editorial h1,section.liquid h1,section.bars h1,section.orbit h1,section.bento h1,section.timeline h1{left:8%;width:84%;top:16%;text-align:center;transform:none}',
           'section.kinetic .seal,section.liquid .seal,section.bars .seal,section.orbit .seal{left:50%;top:52%}',
           'section.bento .seal{left:50%;top:58%;width:.7em;height:.42em;border-radius:.04em}',
           'h1,p,small,.seal{position:absolute;margin:0;overflow-wrap:anywhere}',
           'h1{line-height:1.12;text-wrap:balance;letter-spacing:-.025em;top:47%;left:7%;width:43%;transform:translateY(-50%)}',
           'small{top:8%;left:7%;font-weight:bold;font-size:.031em;letter-spacing:.12em;color:var(--ink)}',
           'p{left:7%;width:86%;bottom:6%;font-size:.037em;line-height:1.26;color:#deebff;text-align:center;text-wrap:balance}',
           '.seal{width:.46em;height:.46em;top:47%;left:73%;transform:translate(-50%,-50%);',
           'border-radius:50%;background:linear-gradient(130deg,var(--tint),#061429);outline:.002em solid var(--ink);box-shadow:0 .04em .12em #0005,inset 0 .02em .08em var(--tint)}',
           '.seal i{position:absolute;inset:23%;background:var(--ink);mask-size:contain;mask-mode:luminance}',
           '.seal:after{content:"";position:absolute;inset:-9%;border-radius:50%;border:.008em solid transparent;',
           'border-top-color:var(--ink);border-right-color:var(--ink);animation:turn var(--duration) linear both}',
           '.seal:before{content:"";position:absolute;inset:-22%;border-radius:50%;border:.002em dashed var(--ink);opacity:.46;animation:turn var(--duration) linear reverse both}'
           'section:after{content:"";position:absolute;bottom:2.5%;left:7%;width:86%;height:.004em;background:var(--ink);transform-origin:left;animation:trace var(--duration) linear both}'
           '@keyframes trace{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
           'strong{font-size:.099em;position:absolute;inset:0;display:grid;place-items:center;color:var(--ink)}'
           '@keyframes turn{from{transform:rotate(-120deg)}to{transform:rotate(160deg)}}',
           '@keyframes rise{from{transform:translateY(.4em);opacity:0}to{transform:none;opacity:1}}',
           'h1 span{display:block;animation:rise .48s both}',
           '@media(max-aspect-ratio:6/5){h1{top:62%;width:86%;text-align:center}',
           '.seal{left:50%;top:30%;width:.34em;height:.34em}p{bottom:6%;font-size:.032em}}',
           '</style></head><body>',opening]
    start=0
    for i,s in enumerate(movie["scenes"]):
        duration=s["frames"]/30
        attrs=('class="scene" data-camera="push 1.04"' if give else
               f'class="clip" data-start="{start/30}" data-track-index="0"')
        motion='data-enter="fade-up 0.45"' if give else ""
        key=(subjects(s["subtitle"]) or subjects(movie["title"]) or ["bulb"])[0]
        key={"coffee":"coffee","phone":"device-mobile","route":"map-pin","orbit":"world",
             "action":"speakerphone","waves":"music"}.get(s["effect"],key)
        image="data:image/png;base64,"+MASKS[key]
        title=s["title"] or s["subtitle"]
        size=min(.106, (1.95 if w>h*1.2 else 2.3)/max(1,len(title))**.85)
        import re
        value=re.search(r'[0-9]+(?:[.,][0-9]+)?\s*%',s['subtitle'])
        year=s.get("year") or ""
        layout=s.get("layout") or ""
        if year and layout=="timeline":
            art=f'<strong>{html.escape(year)}</strong>'
        elif value:
            art=f'<strong>{html.escape(value.group())}</strong>'
        elif layout=="compare":
            art='<strong>Өмнө · Дараа</strong>'
        elif layout=="process":
            steps=s.get("steps") or ["01","02","03"]
            art='<strong>'+html.escape(" → ".join(str(x)[:12] for x in steps[:3]))+'</strong>'
        else:
            art=f'<i style="mask-image:url({image})"></i>'
        caption=f'<p>{html.escape(s["subtitle"])}</p>' if movie.get("captions",True) else ""
        accent=s["accent"]
        recipe=s.get("recipe") or ""
        kind={"kinetic-type":"kinetic","editorial-story":"editorial","hook-core-payoff":"kinetic",
              "editorial-split":"split","before-after":"split","liquid-fill":"liquid","bars-3d":"bars",
              "3d-orbit":"orbit","3d-showcase":"orbit","3d-card-stack":"orbit","focus-week":"orbit",
              "bento-grid":"bento","saas-showcase":"bento","motion-timeline":"timeline","three-step":"timeline"}.get(recipe,"")
        if kind:
            attrs = attrs.replace('class="clip"', f'class="clip {kind}"').replace('class="scene"', f'class="scene {kind}"')
            attrs += f' data-recipe="{html.escape(recipe)}"'
        out.append(f'<section id="s{i}" {attrs} data-duration="{duration}" '
                   f'style="--ink:{accent};--tint:{accent}29;--duration:{duration}s">'
                   f'<small>{i+1:02d} / {len(movie["scenes"]):02d}</small>'
                   f'<div class="seal">{art}</div>'
                   f'<h1 style="font-size:{size:.4f}em"><span {motion}>{html.escape(title)}</span></h1>'
                   f'{caption}</section>')
        start+=s["frames"]
    out.append('</main></body></html>')
    return '\n'.join(out)


def projects(doc, lengths):
    scenes = [dict(title=s["title"],subtitle=s["subtitle"],accent=s["accent"],
                   effect=s["effect"],frames=n,layout=s.get("layout",""),
                   metric=s.get("metric",""),year=s.get("year",""),
                   steps=s.get("steps",[]),recipe=s.get("recipe",""),
                   template=s.get("template","")) for s,n in zip(doc["scenes"],lengths)]
    movie = dict(title=doc["title"],size=doc["size"],captions=doc["captions"],fps=30,scenes=scenes)
    storyboard = dict(topic=doc["title"],sections=[
        dict(id=f"section_{i+1}", title=s["title"], lecture_lines=[s["subtitle"]],animations=[s["effect"]])
        for i,s in enumerate(scenes)])
    data = json.dumps(movie,ensure_ascii=False,indent=2)
    return {"timeline.json":data, "HyperFrames/index.html":composition(movie,False),
            "GiveMotion/index.html":composition(movie,True),
            "Manim/timeline.json":data,"Manim/rainy.py":MANIM,
            "Code2Video/storyboard.json":json.dumps(storyboard,ensure_ascii=False,indent=2),
            "Code2Video/outline.json":json.dumps(dict(topic=doc["title"],target_audience="general",
                sections=[{"title":s["title"],"id":s["id"]} for s in storyboard["sections"]]),ensure_ascii=False),
            "Code2Video/long_video_topics_list.json":json.dumps([doc["title"]],ensure_ascii=False),
            "MotionCanvas/src/timeline.json":data,"MotionCanvas/src/scene.ts":MOTION,
            "MotionCanvas/src/project.ts":"import {makeProject} from '@motion-canvas/core';\n"
                "import scene from './scene?scene';\nexport default makeProject({scenes:[scene]});\n",
            "MotionCanvas/vite.config.ts":"import {defineConfig} from 'vite';\n"
                "import motionCanvas from '@motion-canvas/vite-plugin';\n"
                "export default defineConfig({plugins:[motionCanvas()]});\n",
            "MotionCanvas/package.json":json.dumps({"private":True,"scripts":{"start":"vite"},
                "dependencies":{**{"@motion-canvas/"+k:"3.17.2" for k in ["core","2d","ui","vite-plugin"]},
                                "vite":"^5.4.21","typescript":"^5.2.2"}},indent=2),
            "README.txt":"""Хавтас бүрд засварлах эх төсөл бий. Үндсэн дүрслэлийг Canvas MP4 сонголтоор гаргана.
Эдгээр загвар ярианы хугацаа, бичвэр, өнгийг ашиглана. Зураг, хөгжим, Canvas эффект тусдаа үлдэнэ.
HyperFrames хавтас дотор hyperframes render
GiveMotion хавтас дотор givemotion render index.html -o video.mp4
Manim хавтас дотор manim render rainy.py Rainy
MotionCanvas дотор npm install дараа нь npm start. Хэмжээг timeline.json дагуу тааруулж 30 fps сонгоно.
Code2Video дотор storyboard.json болон сэдвийн жагсаалт бий. Гадаад агент автоматаар ажиллахгүй.
Ярианы dub.wav болон dub.srt файлыг төсөлдөө тусад нь нэмнэ.
"""}


def export_projects(path, doc, prepared, check):
    folder,lengths=prepared
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        pending=Path(tmp)/"projects.zip"
        with zipfile.ZipFile(pending,"w",zipfile.ZIP_DEFLATED) as archive:
            for name,source in projects(doc,lengths).items():
                check()
                archive.writestr(name,source)
            for name in ("dub.srt","dub.wav"):
                archive.write(folder/name,name)
        check()
        os.replace(pending,path)


def external_render(kind, target, doc, prepared, check, progress):
    """Only our templates, in a fresh directory, through installed optional tools."""
    renderer="manim" if kind=="code2video" else kind
    tool=runtime.command(renderer)
    if not tool:
        raise ValueError(kind+" суулгаагүй байна.")
    folder,lengths=prepared
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        root=Path(tmp)
        name={"manim":"Manim","hyperframes":"HyperFrames","givemotion":"GiveMotion","code2video":"Code2Video"}[kind]
        for key,source in projects(doc,lengths).items():
            if key.startswith(name+"/"):
                (root/Path(key).name).write_text(source,encoding="utf8")
        if kind=="code2video":
            (root/"timeline.json").write_text(projects(doc,lengths)["timeline.json"], encoding="utf8")
            progress(28)
            runtime.execute([str(runtime.PYTHON),"-I","-X","utf8",str(runtime.C2V)],root,check,
                            logname="agent.log")
        args={"manim":["render","--disable_caching","--silent","-o","clip.mp4","rainy.py","Rainy"],
              "hyperframes":["render","--workers","1","--output","clip.mp4"],
              "givemotion":["render","index.html","--workers","1","--capture","screenshot","-o","clip.mp4"]}[renderer]
        cmd=[*tool,*args]
        if os.name=="nt" and tool[0].lower().endswith((".cmd",".bat")):
            cmd=["cmd.exe","/d","/c",*cmd]
        progress(30)
        runtime.execute(cmd,root,check)
        clip=next(root.rglob("clip.mp4"),None)
        if not clip:
            raise ValueError(name+" · "+(root/"render.log").read_text(encoding="utf8",errors="replace")[-270:])
        check()
        progress(83)
        audio=mix_audio(folder,lengths,doc["music"],doc["volume"])
        seconds=sum(lengths)/30
        w,h=doc["size"]
        runtime.execute([encoder(),"-v","error","-i",str(clip),"-i",str(audio),"-map","0:v:0","-map","1:a:0",
                        "-vf",f"fps=30,scale={w}:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration={seconds}","-r","30","-t",str(seconds),
                        "-c:v","libx264","-crf","14","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart",
                        str(root/"final.mp4")],root,check,timeout=900,logname="mux.log")
        files=[]
        for ext in (".wav",".srt"):
            src=root/("dub"+ext)
            shutil.copyfile(folder/src.name,src)
            files.append((src,target.with_suffix(ext)))
        check()
        install(files+[(root/"final.mp4",target)],root)
