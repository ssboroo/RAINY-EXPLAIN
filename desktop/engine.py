"""Windows desktop renderer. One line per scene."""
import asyncio, os, shutil, subprocess as sp, tempfile, wave, sys
from pathlib import Path
from functools import lru_cache
from PIL import Image
from neural import PACK, synthesize
from languages import EXTRA,ONLINE,OFFLINE
from narration import spoken, master
def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'

if sys.platform=='win32':
    os.environ.setdefault('FONT',str(Path(os.environ['WINDIR'])/'Fonts'/'arialbd.ttf'))

VOICES=['Монгол · Дотоод','Есүй · Онлайн','Бат · Онлайн','Өөрийн бичлэг']
if (PACK/'mn.onnx').is_file() and (PACK/'voice.json').is_file():
    VOICES.extend(f'Монгол AI  ·  {i:02d}' for i in range(1,79))
DEFAULT_VOICE=70 if len(VOICES)>70 else 0
if DEFAULT_VOICE:VOICES[70]='Монгол AI 67 · Санал болгох'
VOICE_IDS=list(range(len(VOICES)))+list(range(82,82+len(EXTRA)))
VOICES.extend(EXTRA)
from frames import STYLES
@lru_cache
def encoder():
    if os.getenv('STUDIO_TEST_FFMPEG') and not getattr(sys,'frozen',False):return shutil.which('ffmpeg')
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def local_wav(line,file,language="mn"):
    base=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/'speech'
    exe=base/'espeak-ng.exe'
    if not exe.exists():raise RuntimeError('Дотоод дууны багц олдсонгүй.')
    data=sp.check_output([str(exe),'--path=.', '-v',language,'-s','145','-g','3','--stdout','--stdin'],
           cwd=base,input=(spoken(line) if language=='mn' else line).encode('utf8'),timeout=60,stderr=sp.DEVNULL)
    file.write_bytes(data)

def audio(folder,i,line,voice,speed,record,profile=None):
    if profile and (voice==3 or voice in ONLINE):
        raise ValueError('Хадгалсан хоолойд дотоод уншигч сонгоно уу.')
    raw=folder/f'raw{i}.wav'
    if voice in OFFLINE:local_wav(line,raw,OFFLINE[voice])
    elif 4<=voice<82:synthesize(line,voice-4,raw)
    elif voice in ONLINE:
        import edge_tts
        raw=raw.with_suffix('.mp3')
        name=ONLINE[voice]
        try:asyncio.run(asyncio.wait_for(edge_tts.Communicate(spoken(line) if voice in (1,2) else line,name).save(str(raw)),65))
        except Exception as exc:raise RuntimeError('Онлайн дууны үйлчилгээ холбогдсонгүй. Дотоод дууг сонгож дахин оролдоно уу.') from exc
    else:
        raw=Path(record)
        if not raw.is_file():raise ValueError(f'{i+1}-р хэсгийн бичлэгийг сонгоно уу.')
        raw=raw.resolve()
    if profile:
        from voice_clone import transfer
        converted=folder/f'converted{i}.wav'
        transfer(raw,converted,profile,encoder())
        raw=converted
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


from frames import compose, FORMATS
from footage import source, resolve_media
FPS=30

def assemble(folder,lines,voice,speed,records,progress,check,scene_voices=None,profile=None):
    durations=[]
    captions=[]
    elapsed=0
    track=folder/'dub.wav'
    with wave.open(str(track),'wb') as mix:
        mix.setparams((1,2,48000,0,'NONE',''))
        for i,line in enumerate(lines):
            check()
            part=audio(folder,i,line,(scene_voices or {}).get(i,voice),speed,records.get(i,''),profile)
            with wave.open(str(part),'rb') as w:
                count=w.getnframes()
                frames=(count+1599)//1600+10
                mix.writeframes(w.readframes(count))
                mix.writeframes(bytes(2*(1600*frames-count)))
            start=elapsed
            elapsed+=frames
            durations.append(frames)
            captions.append(f'{i+1}\n{stamp(start/FPS)} --> {stamp(elapsed/FPS)}\n{line}\n\n')
            progress(24*(i+1)/len(lines))
    (folder/'dub.srt').write_text(''.join(captions),encoding='utf-8-sig')
    return durations

def install(files,root):
    changed=[]
    try:
        for src,dest in files:
            backup=root/f'previous-{len(changed)}{dest.suffix}'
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
           size=(1920,1080),pictures=None,music=None,volume=14,overrides=None,transition=12,batch=False,scene_voices=None,theme=None,worlds=None,caption=None,looks=None,fps=30,score=None,profile=None):
    target=Path(target).resolve()
    pictures=pictures or {}
    def check():
        if cancel():raise InterruptedError()
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        root=Path(tmp)
        lengths=assemble(root,lines,voice,speed,records,progress,check,scene_voices,profile)
        files=[(root/'dub.wav',target.with_suffix('.wav')),(root/'dub.srt',target.with_suffix('.srt'))]
        check()
        if target.suffix.lower()=='.wav':
            install(files,root);progress(100);return
        if fps not in (30,60):raise ValueError('30 эсвэл 60 кадр сонгоно уу.')
        if score and not music and volume:
            from creative import music as compose_music
            music=root/'score.wav'
            compose_music(music,title+' '.join(lines),score)
        videos=video_targets(target,size,batch)
        for index,(output_size,dest) in enumerate(videos.items()):
            check()
            output=root/f'video-{index}.mp4'
            def report(fraction):
                progress(24+74*(index+fraction)/len(videos))
            encode_video(root,output,output_size,title,lines,style,lengths,pictures,
                         music,volume,overrides,transition,check,report,theme,worlds,caption,looks,fps)
            files.append((output,dest))
            report(1)
        check()
        install(files,root)
        progress(100)


def video_targets(target,size,batch):
    videos={size:target}
    if batch:
        for w,h in FORMATS.values():
            if (w,h)!=size:
                videos[w,h]=target.with_name(f'{target.stem}-{w}x{h}.mp4')
    return videos


def encode_video(root,output,size,title,lines,style,lengths,pictures,
                 music,volume,overrides,transition,check,progress,theme,worlds,caption,looks,fps):
    lengths=[n*(fps//30) for n in lengths]
    transition*=fps//30
    total=sum(lengths)
    w,h=size
    cmd=[encoder(),'-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(root/'dub.wav')]
    if music and volume:
        if not Path(music).is_file():raise ValueError('Хөгжмийн файл олдсонгүй.')
        graph=(f'[2:a]atrim=duration={total/fps},aresample=48000,volume={volume/100},afade=t=in:d=0.7,'
               f'afade=t=out:st={max(0,total/fps-1)}:d=1[bg];[1:a]asplit=2[voice][key];'
               '[bg][key]sidechaincompress=threshold=0.025:ratio=7:attack=20:release=450[bed];'
               '[voice][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92:level=false:latency=1[mix]')
        cmd+=['-stream_loop','-1','-i',str(Path(music).resolve()),'-filter_complex',graph,'-map','0:v','-map','[mix]']
    cmd+=['-c:v','libx264','-preset','fast','-crf','14' if fps==60 else '16','-threads','5','-pix_fmt','yuv420p',
          '-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart',str(output)]
    prev=None
    done=0
    with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=sp.DEVNULL) as proc:
        try:
            for i,frames in enumerate(lengths):
                check()
                with source(resolve_media(pictures.get(i)),size,fps) as read_frame:
                    look=(looks or {}).get(i,{})
                    draw=compose(title,lines,i,(overrides or {}).get(i,style),size,pictures.get(i),read_frame,
                                 look.get('theme',theme),(worlds or {}).get(i),frames/fps,look.get('caption',caption))
                    for f in range(frames):
                        check()
                        t=f/frames
                        im=draw(t,1-(1-min(1,5*t))**3)
                        if prev is not None and f<transition:
                            u=(f+1)/transition
                            im=Image.blend(prev,im,u*u*(3-2*u))
                        proc.stdin.write(im.tobytes())
                        done+=1
                        if f%6==0:progress(done/total)
                    prev=im
            proc.stdin.close()
            if proc.wait(180):raise RuntimeError('Видео бичихэд алдаа гарлаа.')
        except BaseException:
            proc.kill()
            raise
