"""Offline scene scripts. JSON is data only and never evaluated as code."""
import json
from pathlib import Path
from engine import render,check_lines,DEFAULT_VOICE,VOICE_IDS,FORMATS,STYLES
from footage import PRESETS
from languages import OFFLINE

ASPECTS={name.split()[0]:size for name,size in FORMATS.items()}
VOICES={code:index for index,code in OFFLINE.items()}
VOICES['mn-ai']=DEFAULT_VOICE

def compile_script(path):
    path=Path(path).resolve()
    doc=json.loads(path.read_text(encoding='utf-8-sig'))
    title=doc['title'].strip()
    scenes=doc['scenes']
    if not 1<=len(title)<=80 or not isinstance(scenes,list) or not 1<=len(scenes)<=60:
        raise ValueError('Гарчиг болон үзэгдлийн тоог шалгана уу.')
    def local(filename,extensions):
        file=(path.parent/filename).resolve()
        if not file.is_relative_to(path.parent) or file.suffix.lower() not in extensions or not file.is_file():
            raise ValueError(f'Эх файлыг шалгана уу. {filename}')
        return str(file)
    lines,media,styles,voices,records=[],{},{},{},{}
    for i,scene in enumerate(scenes):
        line=scene['text'].strip()
        if len(check_lines(line))!=1:raise ValueError('Нэг үзэгдэлд нэг мөр бичнэ үү.')
        lines.append(line)
        mode=scene.get('style','auto')
        if mode not in STYLES.values():raise ValueError(mode)
        styles[i]=mode
        if 'record' in scene:
            records[i]=local(scene['record'],{'.wav','.mp3','.m4a','.ogg','.flac'})
            voices[i]=3
        else:
            code=scene.get('voice',doc.get('voice','mn-ai'))
            if code not in VOICES or VOICES[code] not in VOICE_IDS:raise ValueError(code)
            voices[i]=VOICES[code]
        if 'media' in scene:
            item=scene['media']
            media[i]=item if item in PRESETS else local(item,{'.mp4','.mov','.mkv','.webm','.png','.jpg','.jpeg','.webp','.svg'})
    volume=doc.get('volume',14)
    speed=doc.get('speed',100)
    if volume not in range(41) or speed not in range(75,131,5):raise ValueError('Дууны тохиргоог шалгана уу.')
    from themes import THEMES,recommendations
    if doc.get('smart'):
        from director import direct,speaker
        modes,assets=direct(title,lines)
        for i,scene in enumerate(scenes):
            if 'style' not in scene and 'media' not in scene:
                styles[i]=modes[i]
                if i in assets:media[i]=assets[i]
            if 'voice' not in scene and 'voice' not in doc and 'record' not in scene:
                voices[i]=speaker(lines[i])
    from world_plan import story,check
    worlds={}
    if doc.get('world3d') or 'world' in styles.values() or any('world' in s for s in scenes):
        generated=story(title,lines)
        for i,scene in enumerate(scenes):
            if 'world' in scene or styles[i]=='world' or (doc.get('world3d') and 'style' not in scene):
                worlds[i]=check(scene.get('world',generated[i]))
                styles[i]='world'
                if 'media' not in scene:media.pop(i,None)
    name=doc.get('theme') or recommendations(title,' '.join(lines))[0]
    from captions import validate as subtitle
    caption=subtitle(doc.get('caption'))
    looks={i:dict(theme=THEMES[scene.get('theme',name)],caption=subtitle({**caption,**scene.get('caption',{})}))
           for i,scene in enumerate(scenes) if 'theme' in scene or 'caption' in scene}
    return dict(profile=doc.get("profile"),fps=doc.get("fps",30),score=doc.get("score"),looks=looks,caption=caption,worlds=worlds,theme=THEMES[name],title=title,lines=lines,style='auto',voice=DEFAULT_VOICE,scene_voices=voices,
                speed=speed,records=records,size=ASPECTS[doc.get('aspect','16:9')],pictures=media,
                overrides=styles,volume=volume,music=local(doc['music'],{'.mp3','.wav','.m4a','.ogg','.flac'}) if doc.get('music') else None)

def run(args):
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--render',type=Path,required=True)
    parser.add_argument('output',type=Path)
    parser.add_argument('--all',action='store_true')
    opt=parser.parse_args(args)
    out=opt.output.resolve()
    if out.suffix.lower()!='.mp4':raise ValueError('MP4 өргөтгөл сонгоно уу.')
    params=compile_script(opt.render)
    from engine import video_targets
    for file in [*video_targets(out,params['size'],opt.all).values(),out.with_suffix('.srt'),out.with_suffix('.wav')]:
        if file.exists():raise FileExistsError(str(file))
    out.parent.mkdir(parents=True,exist_ok=True)
    render(out,**params,batch=opt.all)
