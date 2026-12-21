from shapes import geometry, water
import os, json, subprocess as sp, tempfile, math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import io,textwrap

def run(*args):
    return sp.check_output(args,timeout=900)

def render(folder,title,lines):
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)
        voice=os.getenv('BORODUB_WORKER')
        fallback=os.getenv('ESPEAK_BIN')
        if voice:
            script=path/'script.json'
            script.write_text(json.dumps([dict(id=i,text=s) for i,s in enumerate(lines)]))
            run(os.getenv('BORODUB_PYTHON','python'),voice,'synthesize-batch',os.getenv('VOICE_ENGINE','oron'),
                script,path,os.environ['VOICE_MODEL'],'--speaker',os.getenv('SPEAKER','female'))
        elif fallback:
            for i,line in enumerate(lines):
                words=line.replace('×',' үржих ').replace('−',' хасах ').replace('+',' нэмэх ').replace('=',' тэнцүү ')
                sp.run([fallback,'-v','mn','-s','145','-w',path/f'line_{i:05d}.wav','--stdin'],
                       input=words.encode(),check=True,timeout=30)
            voice=True
        font=lambda n:ImageFont.truetype(os.getenv("FONT","DejaVuSans-Bold.ttf"),n)
        cycle='усны эргэлт' in title.casefold()
        parts=[]
        cues=[]
        elapsed=0
        for i,line in enumerate(lines):
            wav=path/f'line_{i:05d}.wav'
            seconds=float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav))+.5 if voice else max(4,len(line)/12)
            if not 0<seconds<=90:raise ValueError('Invalid audio duration')
            frames=math.ceil(seconds*15)
            elapsed+=frames/15
            cues.append(round(elapsed,3))
            output=path/f'{i}.mp4'
            args=['-i',wav,'-af','apad','-c:a','aac'] if voice else []
            with sp.Popen(['ffmpeg','-loglevel','error','-f','image2pipe','-framerate','15','-vcodec','mjpeg','-i','-',*args,
                '-t',str(frames/15),'-c:v','libx264','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',output],stdin=sp.PIPE) as proc:
                accent=['#72f6c8','#ffc864','#aab7ff'][i%3]
                base=Image.new('RGB',(1920,1080),'#111d39')
                pen=ImageDraw.Draw(base)
                pen.text((110,85),'RAINY   /   ТОГЛООД СУР',accent,font(34))
                pen.text((110,165),title,'white',font(min(62,int(1650*50/font(50).getlength(title)))))
                for j in range(1,5) if not cycle and i%2==0 else []:
                    pen.circle((1540,590),j*90,outline='#304064',width=4)
                if not cycle and i%2==0:pen.text((1540,590),str(i+1).zfill(2),accent,font(124),anchor='mm')
                body=textwrap.fill(line,30)
                size=54
                while max(font(size).getlength(x) for x in body.splitlines())>1010: size-=1
                timeline=json.loads(run('node','static/scene.mjs',str(frames)))
                for f,(enter,*points) in enumerate(timeline):
                    img=base.copy()
                    pen=ImageDraw.Draw(img)
                    pen.multiline_text((110,360+(1-enter)*80),body,(int(255*enter),)*3,font(size),spacing=18)
                    if cycle:water(pen,f/frames,i%4)
                    elif i%2:geometry(pen,f/frames,accent)
                    for j,pt in enumerate(points if not cycle and i%2==0 else []):
                        pen.circle(tuple(pt),14+j*3,fill=accent)
                    pen.rectangle((0,1060,1920*(i+(f+1)/frames)/len(lines),1080),fill=accent)
                    buf=io.BytesIO()
                    img.save(buf,format='JPEG',quality=91)
                    proc.stdin.write(buf.getvalue())
                proc.stdin.close()
                if proc.wait(timeout=120): raise RuntimeError('encode')
            parts.append(f"file '{i}.mp4'")

        listing=path/'list.txt'
        listing.write_text('\n'.join(parts))
        run('ffmpeg','-loglevel','error','-y','-f','concat','-i',listing,'-c','copy','-movflags','+faststart',folder/'lesson.mp4')
        (folder/'cues.json').write_text(json.dumps(cues))
