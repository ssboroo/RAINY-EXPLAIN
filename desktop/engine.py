"""Windows desktop renderer. One line per scene. No classroom server."""
import asyncio, os, shutil, subprocess as sp, tempfile, wave, sys
from pathlib import Path
from functools import lru_cache
from PIL import Image
from scenes import main_scene
from narration import spoken, master
from movie import stamp

if sys.platform=='win32':
    os.environ.setdefault('FONT',str(Path(os.environ['WINDIR'])/'Fonts'/'arialbd.ttf'))

VOICES=['Монгол · Дотоод','Есүй · Онлайн','Бат · Онлайн','Өөрийн бичлэг']
STYLES={'Автомат':'auto','Нарны аймаг':'solar','Ургамал':'plant','Үгийн зураглал':'map','Эргэлдэх шоо':'cube','Гол санаа':'focus'}

@lru_cache
def encoder():
    if os.getenv('STUDIO_TEST_FFMPEG') and not getattr(sys,'frozen',False):return shutil.which('ffmpeg')
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def local_wav(line,file):
    base=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/'speech'
    exe=base/'espeak-ng.exe'
    if not exe.exists():raise RuntimeError('Дотоод дууны багц олдсонгүй.')
    data=sp.check_output([str(exe),'--path=.', '-v','mn','-s','145','-g','3','--stdout','--stdin'],
           cwd=base,input=spoken(line).encode('utf8'),timeout=60,stderr=sp.DEVNULL)
    file.write_bytes(data)

def audio(folder,i,line,voice,speed,record):
    raw=folder/f'raw{i}.wav'
    if voice==0:local_wav(line,raw)
    elif voice in (1,2):
        import edge_tts
        raw=raw.with_suffix('.mp3')
        name=['','mn-MN-YesuiNeural','mn-MN-BataaNeural'][voice]
        try:asyncio.run(asyncio.wait_for(edge_tts.Communicate(spoken(line),name).save(str(raw)),65))
        except Exception as exc:raise RuntimeError('Онлайн дууны үйлчилгээ холбогдсонгүй. Дотоод дууг сонгож дахин оролдоно уу.') from exc
    else:
        raw=Path(record)
        if not raw.is_file():raise ValueError(f'{i+1}-р хэсгийн бичлэгийг сонгоно уу.')
        raw=raw.resolve()
    dest=folder/f'dub{i}.wav'
    master([raw],dest,speed,encoder())
    return dest

def check_lines(text):
    lines=[l.strip() for l in text.splitlines() if l.strip()]
    if not 1<=len(lines)<=60:raise ValueError('1–60 мөр бичнэ үү.')
    for i,line in enumerate(lines):
        if len(line)>155 or not any(ch.isalnum() for ch in line):
            raise ValueError(f'{i+1}-р мөрийг шалгана уу. Нэг мөрөнд 155 хүртэл тэмдэгт бичнэ.')
    return lines

def scene(title,lines,i,style):
    return main_scene(title,lines[i],i,len(lines),style)

def render(target,title,lines,style,voice,speed,records,progress=lambda x:None,cancel=lambda:False):
    target=Path(target)
    ff=encoder()
    n=len(lines)
    fps=24
    def check():
        if cancel():raise InterruptedError()
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        root=Path(tmp)
        elapsed=0
        subs=[]
        parts=[]
        prev=None
        for i,line in enumerate(lines):
            check()
            wav=audio(root,i,line,voice,speed,records.get(i,''))
            with wave.open(str(wav),'rb') as w:
                frames=round((w.getnframes()/w.getframerate()+.42)*fps)
            start=elapsed
            elapsed+=frames
            subs.append(f'{i+1}\n{stamp(start/fps)} --> {stamp(elapsed/fps)}\n{line}\n\n')
            out=root/f'{i}.mp4'
            draw=scene(title,lines,i,style)
            cmd=[ff,'-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-',
                '-i',str(wav),'-af','apad','-t',str(frames/fps),'-c:v','libx264','-preset','veryfast','-crf','18',
                '-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',str(out)]
            with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=sp.DEVNULL) as proc:
                try:
                    for f in range(frames):
                        check()
                        t=f/frames
                        im=draw(t,1-(1-min(1,5*t))**3)
                        if prev is not None and f<8:im=Image.blend(prev,im,(f+1)/8)
                        proc.stdin.write(im.tobytes())
                        if f%6==0:progress(98*(i+t)/n)
                    prev=im
                    proc.stdin.close()
                    if proc.wait(120):raise RuntimeError('Видео бичихэд алдаа гарлаа.')
                except BaseException:
                    proc.kill()
                    raise
            parts.append(f"file '{i}.mp4'")
        check()
        (root/'parts.txt').write_text('\n'.join(parts),encoding='ascii')
        sp.run([ff,'-loglevel','error','-nostdin','-f','concat','-i','parts.txt','-c','copy','-movflags','+faststart','final.mp4'],
            cwd=root,timeout=180,check=True,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
        (root/'final.srt').write_text(''.join(subs),encoding='utf-8-sig')
        check()
        os.replace(root/'final.mp4',target)
        os.replace(root/'final.srt',target.with_suffix('.srt'))
        progress(100)
