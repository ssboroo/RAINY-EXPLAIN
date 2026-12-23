"""Generate editable narration and scene geometry with the selected local GGUF."""
import re
import local_runtime as rt
import objects3d
from orchestration import route

def narrate(idea,check):
    if not rt.installed_model():
        raise ValueError('Дотоод загвар олдсонгүй. Ярих текстээ оруулна уу.')
    if not 1<=len(idea.strip())<=500:
        raise ValueError('1–500 тэмдэгттэй санаа оруулна уу.')
    minutes=re.search(r'(\d+)\s*(?:минут|min)',idea,re.I)
    count=min(24,max(4,int(minutes[1])*8)) if minutes else 6
    lines=[]
    for start in range(0,count,4):
        check()
        n=min(4,count-start)
        schema={'type':'object','properties':{'lines':{'type':'array','minItems':n,
                 'maxItems':n,'items':{'type':'string'}}},'required':['lines'],'additionalProperties':False}
        prompt=(f'Write original spoken Mongolian Cyrillic narration for shots {start+1}-{start+n} of {count}. '
                'One concrete sentence per shot, 8-14 words, maximum 140 characters. '
                'Introduce the topic, explain through examples, finish with a conclusion. No labels. '
                'Монгол хэлээр бич. Сэдэв: '+idea+' Previous narration: '+' '.join(lines[-3:]))
        batch=rt.infer(prompt,schema,check,tokens=900,writing=True)['lines']
        if len(batch)!=n:raise ValueError('Зохиол дутуу байна.')
        for line in batch:
            line=' '.join(line.split())
            if not 4<=len(line)<=155 or not re.search('[а-яөү]',line,re.I) or line in lines:
                raise ValueError('Зохиол давхардсан эсвэл монгол өгүүлбэр үүссэнгүй. Санаагаа тодруулна уу.')
            lines.append(line)
    return lines

def design(doc,plan,check,progress):
    cache={}
    failed=created=0
    for i,(scene,shot) in enumerate(zip(doc['scenes'],plan)):
        check()
        progress(10+89*i/len(plan))
        if scene.get('picture') or scene.get('parts') or scene.get('model3d','auto')!='auto':
            continue
        text=scene.get('visualPrompt') or scene['subtitle']
        if not scene.get('visualPrompt') and route(scene)!='rainy-mix':
            if re.search(r'\d+\s*%',text):shot['effect']='chart'
            continue
        if not scene.get('visualPrompt') and re.search(r'\d+\s*хувь',text):
            shot['effect']='chart'
            continue
        prompt=(text+' | Context: '+doc['title'])[:320]
        try:
            if prompt not in cache:
                try:
                    parts=objects3d.generate(prompt,check)
                except (ValueError,KeyError,TypeError):
                    check()
                    parts=objects3d.sculpt(prompt,check)
                # Remove coincident solids that would flicker during rotation.
                unique={tuple(p[:1]+p[2:]):p for p in parts}
                if parts[0][0]!='loft' and not (len(parts)==1 and parts[0][0]=='profile') and (len(unique)<3 or len({tuple(p[2:5]) for p in parts})<2):
                    raise ValueError('Degenerate geometry')
                cache[prompt]=list(unique.values())
            shot.update(model3d='custom',parts=cache[prompt])
            created+=1
        except InterruptedError:
            raise
        except (ValueError,KeyError,RuntimeError,OSError,TypeError,OverflowError):
            check()
            failed+=1
            key=objects3d.preset(text)
            if key:shot.update(model3d=key,parts=[])
    return dict(created=created,failed=failed)
