"""Local scene artwork and a renderer-independent compositing pass."""
import base64
from functools import lru_cache
import io
import re
from pathlib import Path

from PIL import Image, ImageOps
from glyphs import MASKS
import local_runtime as runtime

PICTURES=(".png",".jpg",".jpeg",".webp",".bmp",".svg")
CLIPS=(".mp4",".mov",".mkv",".webm",".gif")
LAYERS=PICTURES+CLIPS


def svg_bitmap(path):
    # Never navigate to imported markup or put it in the editor DOM.
    if path.stat().st_size>8*1024*1024:
        raise ValueError("SVG файлыг 8 МБ-аас бага болгоно уу.")
    src=path.read_text(encoding="utf-8-sig")
    if (not re.search(r"<svg\b",src,re.I) or
        re.search(r"<!ENTITY|<!DOCTYPE|<(?:[\w.-]+:)?(?:script|foreignObject|iframe|animate\w*|set)\b|\son\w+\s*=|@import|(?:href|src)\s*=\s*['\"]\s*(?!#)|url\(\s*['\"]?(?:https?:|//|file:)",src,re.I)):
        raise ValueError("Скрипт, гадаад холбоосгүй статик SVG сонгоно уу.")
    from creative_engine import browser_path
    from playwright.sync_api import sync_playwright, Error
    url="data:image/svg+xml;base64,"+base64.b64encode(src.encode()).decode()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=browser_path(),args=["--disable-gpu"])
            try:
                page=browser.new_page(offline=True,service_workers="block")
                page.set_content("""<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:">""")
                encoded=page.evaluate("""async url=>{
                  const im=new Image(); im.src=url; await im.decode();
                  const k=1920/Math.max(1,im.naturalWidth,im.naturalHeight);
                  const c=document.createElement('canvas');
                  c.width=Math.max(1,Math.round(im.naturalWidth*k));
                  c.height=Math.max(1,Math.round(im.naturalHeight*k));
                  c.getContext('2d').drawImage(im,0,0,c.width,c.height);
                  return c.toDataURL('image/png').split(',')[1];
                }""",url)
            finally:
                browser.close()
        return base64.b64decode(encoded)
    except Error as exc:
        raise ValueError("SVG дүрсийг уншиж чадсангүй. Статик SVG эсвэл PNG ашиглана уу.") from exc


@lru_cache(maxsize=10)
def bitmap(name,modified,size):
    path=Path(name)
    if path.suffix.lower()==".svg":
        return svg_bitmap(path)
    with Image.open(path) as im:
        im.thumbnail((1920,1920), Image.Resampling.LANCZOS)
        out=io.BytesIO()
        ImageOps.exif_transpose(im).convert("RGBA").save(out,format="PNG")
        return out.getvalue()


def still(path):
    path=Path(path)
    meta=path.stat()
    return bitmap(str(path),meta.st_mtime_ns,meta.st_size)


def layer_settings(scene):
    result={}
    for field,default,low,high in (("anchor",2,0,8),("scale",24,10,100),("opacity",100,10,100)):
        value=scene.get(field,default)
        if type(value) is not int or not low<=value<=high:
            raise ValueError("Давхаргын байрлал, хэмжээ эсвэл тодролыг шалгана уу.")
        result[field]=value
    asset=scene.get("asset","")
    symbol=scene.get("symbol","")
    if (not isinstance(asset,str) or not isinstance(symbol,str) or
        (asset and (Path(asset).suffix.lower() not in LAYERS or symbol)) or
        (symbol and symbol not in MASKS)):
        raise ValueError("Давхаргын эх файлыг шалгана уу.")
    return dict(result,asset=asset,symbol=symbol)


def proxy(path,dest,check):
    from engine import encoder
    # A muted, local VP8 proxy works even on Chromium builds without H.264.
    runtime.execute([encoder(),"-loglevel","error","-nostdin","-y","-protocol_whitelist","file",
                     "-i",str(path),"-t","90","-an","-map","0:v:0","-vf",
                     "fps=24,scale=640:640:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",
                     "-pix_fmt","yuv420p","-c:v","libvpx","-deadline","realtime","-cpu-used","6",
                     "-b:v","1M","-g","12",str(dest)],dest.parent,check,timeout=240,logname="proxy.log")


def composite(source,target,scenes,lengths,size,check):
    """Overlay original, muted media at integer scene boundaries and keep the mastered AAC."""
    from engine import encoder,install
    root=source.parent
    w,h=size
    cmd=[encoder(),"-v","error","-nostdin","-filter_complex_threads","2","-i",str(source)]
    filters=[]
    base="0:v"
    first=0
    k=0
    for main,n in zip(scenes,lengths):
      for scene in [*main.get("underlays",[]),main]:
        check()
        settings=layer_settings(scene)
        asset=settings["asset"]
        symbol=settings["symbol"]
        if asset or symbol:
            k+=1
            p=root/f"layer{k}.png"
            is_clip=bool(asset and Path(asset).suffix.lower() in CLIPS)
            if symbol:
                with Image.open(io.BytesIO(base64.b64decode(MASKS[symbol]))) as mask:
                    glyph=Image.new("RGBA",mask.size,main["accent"])
                    glyph.putalpha(mask.convert("L"))
                    glyph.save(p)
            elif is_clip:
                clip=Path(asset).resolve()
                p=root/f"layer{k}.mp4"
                from engine import encoder
                runtime.execute([encoder(),"-v","error","-nostdin","-y","-stream_loop","-1",
                                 "-ss",str(scene.get("trimMs",0)/1000),"-i",str(clip),
                                 "-an","-vf","fps=30","-frames:v",str(n),"-c:v","libx264",
                                 "-pix_fmt","yuv420p",str(p)],root,check,timeout=120,logname=f"layer{k}.log")
            else:
                p.write_bytes(still(asset))
            if not is_clip:
                # A single PNG can report a zero-length stream on Windows. Hold
                # the scaled bitmap explicitly instead of relying on framesync EOF.
                cmd+=["-framerate","30"]
            cmd+=["-threads","1","-protocol_whitelist","file","-i",str(p)]
            scale=settings["scale"]
            bw,bh=max(2,w*scale//200*2),max(2,h*scale//200*2)
            row,col=divmod(settings["anchor"],3)
            margin=min(w,h)*min(4,(100-scale)/2)/100
            x=["%.2f"%margin,"(W-w)/2",f"W-w-{margin:.2f}"][col]
            y=["%.2f"%margin,"(H-h)/2",f"H-h-{margin:.2f}"][row]
            end=scene.get("endAnchor",-1)
            if end>=0:
                t=f"((n-{first})/{max(1,n-1)})"
                t=[t,f"({t}*{t}*(3-2*{t}))",f"({t}*{t})",f"(1-(1-{t})*(1-{t}))",f"(1-cos(PI*{t}))/2"][scene.get("ease",1)]
                for axis,delta in [('x',end%3-col),('y',end//3-row)]:
                    if axis=='x':x+=f"+(W-w-{2*margin})*({delta}/2)*{t}"
                    else:y+=f"+(H-h-{2*margin})*({delta}/2)*{t}"
            opacity=settings["opacity"]/100
            clock="" if is_clip else f"loop=loop=-1:size=1:start=0,trim=end_frame={n},"
            stamp=f"PTS-STARTPTS+{first}/30/TB" if is_clip else f"N+{first}"
            visible=(f"gte(t,{first}/30)*lt(t,{first+n}/30)" if is_clip
                     else f"between(n,{first},{first+n-1})")
            repeat=":eof_action=repeat" if is_clip else ""
            filters.append(f"[{k}:v]scale={bw}:{bh}:force_original_aspect_ratio=decrease:flags=lanczos,"
                           f"setsar=1,format=rgba,colorchannelmixer=aa={opacity},"
                           f"{clock}settb=1/30,setpts={stamp}[img{k}]")
            filters.append(f"[{base}][img{k}]overlay=x={x}:y={y}:enable='{visible}'{repeat}[v{k}]")
            base=f"v{k}"
      first+=n
    graph=root/"layers.txt"
    graph.write_text(";\n".join(filters),encoding="ascii")
    cmd+=["-filter_complex_script",str(graph),"-map",f"[{base}]","-map","0:a:0",
          "-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p",
          "-c:a","copy","-movflags","+faststart",str(root/"composite.mp4")]
    runtime.execute(cmd,root,check,logname="composite.log")
    check()
    install([(source.with_suffix(ext),target.with_suffix(ext)) for ext in (".wav",".srt")]+
            [(root/"composite.mp4",target)],root)
