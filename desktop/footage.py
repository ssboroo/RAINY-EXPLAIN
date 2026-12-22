"""Decode silent footage to bounded RGB frames without loading whole clips."""
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
import subprocess as sp
from PIL import Image

def is_video(path):
    return bool(path) and Path(path).suffix.lower() in {'.mp4','.mov','.webm','.mkv'}

def command(path,size,fps=30):
    from engine import encoder
    w,h=size
    return [encoder(),'-nostdin','-v','error','-protocol_whitelist','file,pipe',
            '-f','mov' if Path(path).suffix.lower() in ('.mp4','.mov') else 'matroska',
            '-stream_loop','-1','-i',str(Path(path).resolve()),'-an','-sn','-dn',
            '-vf',f'fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1',
            '-pix_fmt','rgb24','-threads','2','-f','rawvideo']

def unpack(data,size):
    if len(data)!=size[0]*size[1]*3:
        raise ValueError('Видеоны кадрыг уншиж чадсангүй.')
    return Image.frombytes('RGB',size,data)

@lru_cache(6)
def poster(path,size,modified):
    result=sp.run(command(path,size)+['-frames:v','1','pipe:1'],capture_output=True,timeout=15)
    return unpack(result.stdout,size)

@contextmanager
def source(path,size,fps=30):
    if not is_video(path):
        yield None
        return
    with sp.Popen(command(path,size,fps)+['pipe:1'],stdout=sp.PIPE,stderr=sp.DEVNULL) as proc:
        try:
            yield lambda:unpack(proc.stdout.read(size[0]*size[1]*3),size)
        finally:
            proc.kill()

PRESETS={'coffee':'Bob 3D · Кофе','orbit':'Blender · Тойрог',
         'aurora':'HyperFrames · Туйлын туяа','signal':'Motion Canvas · Долгион'}

def resolve_media(path):
    import sys
    if not path or path not in PRESETS:return path
    base=Path(sys.executable).parent/'presets' if getattr(sys,'frozen',False) else Path(__file__).parent/'motion'/'assets'
    file=base/(path+'.mp4')
    if not file.is_file():raise ValueError(PRESETS[path]+' загварын файл олдсонгүй.')
    return str(file)

def preview_frames(path,size):
    """Four seconds of scrub frames, decoded off the UI thread at 8 fps."""
    small=(size[0]//3,size[1]//3)
    args=command(path,small)
    pos=args.index('-vf')+1
    args[pos]=args[pos].replace('fps=30','fps=8')
    result=sp.run(args+['-frames:v','32','pipe:1'],capture_output=True,timeout=25,check=True)
    stride=small[0]*small[1]*3
    return [unpack(result.stdout[n*stride:(n+1)*stride],small) for n in range(32)]
