import wave,os
from pathlib import Path
from scenes import main_scene
from narration import synthesize
import json, subprocess as sp, tempfile, math, io

def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'

def run(*args):
    return sp.check_output(args,timeout=900)

def render(folder,title,lines,style='lesson',preset='auto'):
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)
        files=synthesize(path,lines,style,preset)
        fps=24
        subtitles=[]
        parts=[]
        cues=[]
        elapsed=0
        for i,line in enumerate(lines):
            wav=files[i] if files else None
            if files:
                with wave.open(str(wav),'rb') as stream:
                    seconds=stream.getnframes()/stream.getframerate()+.42
            else:seconds=max(4,len(line)/12)
            if not 0<seconds<=90:raise ValueError('Invalid audio duration')
            frames=math.ceil(seconds*fps)
            subtitles.append(f'{i+1}\n{stamp(elapsed)} --> {stamp(elapsed+frames/fps)}\n{line}\n\n')
            elapsed+=frames/fps
            cues.append(round(elapsed,3))
            output=path/f'{i}.mp4'
            args=['-i',wav,'-af','apad','-c:a','aac','-b:a','160k'] if files else []
            with sp.Popen(['ffmpeg','-loglevel','error','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','-',*args,
                '-t',str(frames/fps),'-c:v','libx264','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',output],stdin=sp.PIPE) as proc:
                scene=main_scene(title,line,i,len(lines))
                timeline=([(1-(1-min(1,5*f/frames))**3,) for f in range(frames)] if os.getenv('RAINY_WINDOWS') else json.loads(run('node','static/scene.mjs',str(frames))))
                for f,(enter,*_) in enumerate(timeline):
                    img=scene(f/frames,enter)
                    buf=io.BytesIO()
                    img.save(buf,format='JPEG',quality=91)
                    proc.stdin.write(buf.getvalue())
                proc.stdin.close()
                if proc.wait(timeout=120): raise RuntimeError('encode')
            parts.append(f"file '{i}.mp4'")

        listing=path/'list.txt'
        listing.write_text('\n'.join(parts))
        run('ffmpeg','-loglevel','error','-y','-f','concat','-i',listing,'-c','copy','-movflags','+faststart',folder/'lesson.mp4')
        if files:
            run('ffmpeg','-loglevel','error','-y','-i',folder/'lesson.mp4','-vn','-c:a','copy','-movflags','+faststart',folder/'lesson.m4a')
        (folder/'lesson.srt').write_text(''.join(subtitles),encoding='utf-8')
        (folder/'cues.json').write_text(json.dumps(cues))
