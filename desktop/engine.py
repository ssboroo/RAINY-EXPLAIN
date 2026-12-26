"""Windows desktop renderer. One line per scene."""
import contextlib, os, shutil, subprocess as sp, tempfile, wave, sys
from pathlib import Path
from functools import lru_cache
from PIL import Image
from neural import NEURAL_LABELS, synthesize
from narration import master
from sonur import LABELS
def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'

if sys.platform=='win32':
    os.environ.setdefault('FONT',str(Path(os.environ['WINDIR'])/'Fonts'/'arialbd.ttf'))

VOICES=[*NEURAL_LABELS,*LABELS,'Өөрийн бичлэг']
DEFAULT_VOICE=0
RECORD_VOICE=len(VOICES)-1
OFFLINE_VOICE=2
from frames import STYLES
@lru_cache
def encoder():
    if getattr(sys,'frozen',False):
        from local_runtime import ROOT
        return str(ROOT/'ffmpeg.exe')
    if os.getenv('STUDIO_TEST_FFMPEG'):return shutil.which('ffmpeg')
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def audio(folder,i,line,voice,speed,record,profile='neutral',pitch=0):
    raw=folder/f'raw{i}.wav'
    if voice==RECORD_VOICE:
        raw=Path(record)
        if not raw.is_file():raise ValueError(f'{i+1}-р хэсгийн бичлэгийг сонгоно уу.')
        raw=raw.resolve()
    elif 0<=voice<RECORD_VOICE:
        synthesize(line,voice,raw,profile)
    else:
        raise ValueError('Rainy хоолой сонгоно уу.')
    dest=folder/f'dub{i}.wav'
    try:
        master([raw],dest,speed,encoder(),pitch,profile)
    except (wave.Error,ValueError,sp.CalledProcessError) as exc:
        if voice!=RECORD_VOICE:raise
        raise ValueError('Бичлэгийн формат, чанга сул болон уртыг шалгана уу. 65 секунд хүртэлх бичлэг сонгоорой.') from exc
    return dest

def check_lines(text):
    lines=[l.strip() for l in text.splitlines() if l.strip()]
    if not 1<=len(lines)<=60:raise ValueError('1–60 мөр бичнэ үү.')
    for i,line in enumerate(lines):
        if len(line)>155 or not any(ch.isalnum() for ch in line):
            raise ValueError(f'{i+1}-р мөрийг шалгана уу. Нэг мөрөнд 155 хүртэл тэмдэгт бичнэ.')
    return lines


from frames import compose, FORMATS
FPS=30

def assemble(folder,lines,voice,speed,records,progress,check,clip_provider=None,pause=10):
    durations=[]
    captions=[]
    elapsed=0
    track=folder/'dub.wav'
    with wave.open(str(track),'wb') as mix:
        channels=2
        mix.setparams((channels,2,48000,0,'NONE',''))
        for i,line in enumerate(lines):
            check()
            part=clip_provider(i) if clip_provider else audio(folder,i,line,voice,speed,records.get(i,''))
            with wave.open(str(part),'rb') as w:
                count=w.getnframes()
                frames=(count+1599)//1600+pause
                data=w.readframes(count)
                if w.getnchannels()==1:
                    data=b''.join(data[j:j+2]*channels for j in range(0,len(data),2))
                mix.writeframes(data)
                mix.writeframes(bytes(2*channels*(1600*frames-count)))
            start=elapsed
            elapsed+=frames
            durations.append(frames)
            captions.append(f'{i+1}\n{stamp(start/FPS)} --> {stamp(elapsed/FPS)}\n{line}\n\n')
            progress(24*(i+1)/len(lines))
    (folder/'dub.srt').write_text(''.join(captions),encoding='utf-8-sig')
    return durations

def mix_audio(folder, lengths, music, volume):
    track = folder/'dub.wav'
    if not music or not volume:
        return track
    if not Path(music).is_file():
        raise ValueError('Хөгжмийн файл олдсонгүй.')
    seconds = sum(lengths)/FPS
    graph = (f'[1:a]atrim=duration={seconds},aresample=48000,volume={volume/100},afade=t=in:d=0.7,'
             f'afade=t=out:st={max(0,seconds-1)}:d=1[bg];[0:a]asplit=2[voice][key];'
             '[bg][key]sidechaincompress=threshold=0.025:ratio=7:attack=20:release=450[bed];'
             '[voice][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92:level=false:latency=1[mix]')
    result = folder/('mixed-'+os.urandom(6).hex()+'.wav')
    sp.run([encoder(),'-v','error','-nostdin','-y','-i',str(track),'-stream_loop','-1',
            '-i',str(Path(music).resolve()),'-filter_complex',graph,'-map','[mix]',
            '-ar','48000','-ac','2','-c:a','pcm_s16le',str(result)],check=True,timeout=300)
    return result


def install(files,root):
    changed=[]
    try:
        for src,dest in files:
            backup=root/('previous'+dest.suffix)
            if dest.exists():
                if not dest.is_file():raise ValueError('Хадгалах замыг шалгана уу.')
                os.replace(dest,backup)
            changed.append((backup,dest))
            os.replace(src,dest)
    except Exception:
        for backup,dest in reversed(changed):
            if backup.exists():os.replace(backup,dest)
            else:dest.unlink(missing_ok=True)
        raise

def render(target,title,lines,style,voice,speed,records,progress=lambda x:None,cancel=lambda:False,
           size=(1920,1080),pictures=None,music=None,volume=14,overrides=None,transition=12,
           canvas_plan=None,prepared=None,captions=True,motion=False,director_mode=0):
    target=Path(target).resolve()
    pictures=pictures or {}
    def check():
        if cancel():raise InterruptedError()
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        root=Path(tmp)
        if prepared is None:
            lengths=assemble(root,lines,voice,speed,records,progress,check)
        else:
            folder,lengths=prepared
            for name in ('dub.wav','dub.srt'):
                shutil.copyfile(folder/name,root/name)
            progress(24)
        total=sum(lengths)
        files=[(root/'dub.wav',target.with_suffix('.wav')),(root/'dub.srt',target.with_suffix('.srt'))]
        check()
        if target.suffix.lower()=='.wav':
            install(files,root);progress(100);return
        w,h=size
        track=mix_audio(root,lengths,music,volume)
        check()
        context=contextlib.nullcontext()
        if director_mode:
            from director import motion_frames
            context=motion_frames(title,lines,lengths,director_mode,pictures,size,transition,canvas_plan,captions)
            source=['-f','image2pipe','-vcodec','png']
        elif canvas_plan is not None:
            from creative_engine import timeline,canvas_frames
            context=canvas_frames(timeline(title,lines,canvas_plan,lengths,size,transition,pictures,captions),motion=motion)
            source=['-f','image2pipe','-vcodec','png']
        else:
            source=['-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}']
        cmd=[encoder(),'-loglevel','error',*source,'-r',str(FPS),'-i','-','-i',str(track)]
        cmd+=['-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','14','-threads','5','-pix_fmt','yuv420p',
              '-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',str(root/'final.mp4')]
        prev=None
        done=0
        with context as canvas, sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=sp.DEVNULL) as proc:
            try:
                for i,frames in enumerate(lengths):
                    check()
                    draw=None if canvas else compose(title,lines,i,(overrides or {}).get(i,style),size,pictures.get(i))
                    for f in range(frames):
                        check()
                        if canvas:
                            proc.stdin.write(canvas(done))
                        else:
                            t=f/frames
                            im=draw(t,1-(1-min(1,5*t))**3)
                            if prev is not None and f<transition:
                                u=(f+1)/transition
                                im=Image.blend(prev,im,u*u*(3-2*u))
                            proc.stdin.write(im.tobytes())
                        done+=1
                        if f%6==0:progress(24+74*done/total)
                    if not canvas:prev=im
                proc.stdin.close()
                if proc.wait(180):raise RuntimeError('Видео бичихэд алдаа гарлаа.')
            except BaseException:
                proc.kill()
                raise
        check()
        install(files+[(root/'final.mp4',target)],root)
        progress(100)
