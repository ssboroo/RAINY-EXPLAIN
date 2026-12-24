"""Route shots by content, using a single 30fps clock and one continuous soundtrack."""
import re
import tempfile
import wave
from itertools import groupby
from pathlib import Path
from engine import encoder,render,mix_audio,install
from director import MODES
import local_runtime as rt

ENGINES=(*MODES,'motion-canvas','manim','hyperframes','givemotion','code2video')

def route(scene):
    if scene.get('picture'):
        return 'rainy-2d'
    if scene.get('model3d','auto')!='auto':
        return 'rainy-3d'
    text=' '.join(str(scene.get(key) or '') for key in ('subtitle','title','visualPrompt')).casefold()
    if re.search(r'теорем|томьёо|алгоритм|функц|тэгшитгэл',text):return 'code2video'
    if re.search(r'график|геометр|диаграм|координат',text):return 'manim'
    if re.search(r'хямдрал|урамшуулал|купон',text):return 'hyperframes'
    if re.search(r'захиал|татаж ав|бүртгүүл',text):return 'givemotion'
    if re.search(r'\d+\s*%|алхам|дараалал',text):return 'motion-canvas'
    if re.search(r'он цаг|түүхэн дараалал|timeline|chronology|үйл явдлын дараалал',text):return 'hyperframes'
    if re.search(r'системийн бүтэц|өгөгдлийн урсгал|архитектур|workflow|architecture|data flow',text):return 'motion-canvas'
    if re.search(r'интерфэйс|хэрэглэгчийн дэлгэц|software demo|dashboard',text):return 'hyperframes'
    if re.search(r'механизм|молекул|атомын бүтэц|exploded view|3d model',text):return 'rainy-3d'
    return 'rainy-mix'

def render_group(kind,path,doc,prepared,check,progress):
    if kind not in MODES and kind!='motion-canvas':
        from interchange import external_render
        external_render(kind,path,doc,prepared,check,progress)
        return
    scenes=doc['scenes']
    def stopping():
        check()
        return False
    render(path,doc['title'],[s['subtitle'] for s in scenes],'auto',doc['voice'],doc['speed'],{},
           progress,stopping,size=doc['size'],transition=doc['fade'],captions=doc['captions'],
           pictures={i:s['picture'] for i,s in enumerate(scenes) if s.get('picture')},
           canvas_plan=scenes,prepared=prepared,director_mode=MODES.get(kind,0),motion=kind=='motion-canvas')

def combine(target,doc,prepared,check,progress):
    folder,lengths=prepared
    total=sum(lengths)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        work=Path(temp)
        files=[]
        elapsed=0
        with wave.open(str(folder/'dub.wav'),'rb') as source:
            for k,(kind,indexes) in enumerate(groupby(range(len(lengths)),key=lambda i:doc['scenes'][i].get('renderer') or 'rainy-mix')):
                check()
                if kind not in ENGINES:raise ValueError('Хөдөлгүүрийн сонголт буруу байна.')
                ids=list(indexes)
                frames=[lengths[i] for i in ids]
                count=sum(frames)
                subset=dict(doc,scenes=[dict(doc['scenes'][i],filmIndex=i,filmCount=len(lengths)) for i in ids],music='',volume=0)
                sub=work/str(k)
                sub.mkdir()
                with wave.open(str(sub/'dub.wav'),'wb') as audio:
                    audio.setparams(source.getparams())
                    audio.writeframes(source.readframes(count*1600))
                (sub/'dub.srt').touch()
                dest=work/f'shot{k}.mp4'
                def update(percent):
                    progress(24+68*(elapsed+count*percent/100)/total)
                render_group(kind,dest,subset,(sub,frames),check,update)
                # Explicit durations prevent AAC priming and container rounding from shifting cuts.
                files.append(f"file '{dest.name}'\nduration {count/30:.9f}\n")
                elapsed+=count
        (work/'list.txt').write_text(''.join(files),encoding='ascii')
        track=mix_audio(folder,lengths,doc['music'],doc['volume'])
        final=work/'final.mp4'
        rt.execute([encoder(),'-v','error','-f','concat','-safe','1','-i','list.txt','-i',str(track.resolve()),
                    '-map','0:v:0','-map','1:a:0','-vf','fps=30,setpts=N/(30*TB)','-t',str(total/30),
                    '-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-preset','fast','-c:a','aac',
                    '-ar','48000','-b:a','256k','-movflags','+faststart',str(final)],work,check)
        check()
        # Cached tracks must remain available after exporting.
        import shutil
        pairs=[]
        for ext in ('.wav','.srt'):
            copy=work/('full'+ext)
            shutil.copyfile(folder/('dub'+ext),copy)
            pairs.append((copy,target.with_suffix(ext)))
        install(pairs+[(final,target)],work)
        progress(100)
