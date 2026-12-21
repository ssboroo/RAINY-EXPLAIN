from pathlib import Path
from scenes import main_scene
from narration import synthesize
import json, subprocess as sp, tempfile, math
from PIL import Image

def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'

def run(*args):
    return sp.check_output(args,timeout=900)

def render(folder,title,lines,speaker=None,speed=100,studio=None):
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)
        studio=studio or [{} for _ in lines]
        files=synthesize(path,[s.get('speech') or line for s,line in zip(studio,lines)],speaker,speed)
        previous=None
        fps=24
        subtitles=[]
        parts=[]
        cues=[]
        elapsed=0
        for i,line in enumerate(lines):
            wav=files[i] if files else None
            seconds=float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav))+.5 if files else max(4,len(line)/12)
            if not 0<seconds<=90:raise ValueError('Invalid audio duration')
            frames=math.ceil(seconds*fps)
            subtitles.append(f'{i+1}\n{stamp(elapsed)} --> {stamp(elapsed+frames/fps)}\n{line}\n\n')
            elapsed+=frames/fps
            cues.append(round(elapsed,3))
            output=path/f'{i}.mp4'
            args=['-i',wav,'-af','apad','-c:a','aac','-b:a','160k'] if files else []
            with sp.Popen(['ffmpeg','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate',str(fps),'-i','-',*args,
                '-t',str(frames/fps),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',output],stdin=sp.PIPE) as proc:
                scene=main_scene(title,line,i,len(lines),studio[i].get('style','auto'))
                timeline=json.loads(run('node','static/scene.mjs',str(frames)))
                for f,(enter,*_) in enumerate(timeline):
                    img=scene(f/frames,enter)
                    if previous is not None and f<8:
                        u=(f+1)/8
                        img=Image.blend(previous,img,u*u*(3-2*u))
                    proc.stdin.write(img.tobytes())
                previous=img
                proc.stdin.close()
                if proc.wait(timeout=120): raise RuntimeError('encode')
            parts.append(f"file '{i}.mp4'")

        listing=path/'list.txt'
        listing.write_text('\n'.join(parts))
        run('ffmpeg','-loglevel','error','-y','-f','concat','-i',listing,'-c','copy','-movflags','+faststart',folder/'lesson.mp4')
        (folder/'lesson.srt').write_text(''.join(subtitles),encoding='utf-8')
        (folder/'cues.json').write_text(json.dumps(cues))
