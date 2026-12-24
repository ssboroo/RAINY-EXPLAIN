"""Generate editable narration and scene geometry with the selected local GGUF."""
import re
import local_runtime as rt
import objects3d,scene58
from orchestration import route

def topic_style(idea):
    """Select a narrative structure without requiring a manual template choice."""
    rules = (
        (r'программ|software|апп|interface|интерфэйс|saas', 'Show the user problem, workflow, features and practical outcome.'),
        (r'бизнес|санхүү|маркетинг|business|finance|sales', 'Explain the market problem, value proposition, process and measurable outcome. Never invent metrics.'),
        (r'түүх|history|эзэнт|он цаг', 'Use chronological events, context, causes and consequences. Never invent dates.'),
        (r'шинжлэх|science|физик|хими|биологи', 'Explain the phenomenon, mechanism, concrete example and implications.'),
        (r'бүтээгдэхүүн|product|танилцуулга', 'Show the problem, product features, use cases and benefits without unsupported claims.'),
        (r'технологи|technology|сервер|algorithm|хиймэл оюун', 'Explain the system components, data flow, mechanism and practical applications.'),
    )
    return next((style for pattern, style in rules if re.search(pattern, idea, re.I)),
                'Introduce the subject, explain its key concepts through concrete examples and conclude.')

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
                'One concrete sentence per shot, 8-14 words, maximum 140 characters. '+
                topic_style(idea)+' No labels. Do not invent facts, statistics or dates. '
                'Монгол хэлээр бич. Сэдэв: '+idea+' Previous narration: '+' '.join(lines[-3:]))
        for attempt in range(3):
            check()
            try:
                batch=rt.infer(prompt+('' if not attempt else ' Rewrite in fresh Mongolian words. Avoid repeated sentences and foreign words. Vary the concrete examples. Revision '+str(attempt)),schema,check,tokens=900,writing=True)['lines']
                batch=[' '.join(v.split()) for v in batch]
                if len(batch)==n and len(set(batch+lines))==n+len(lines) and all(4<=len(v)<=155 and re.search('[а-яөү]',v,re.I) for v in batch):break
            except (KeyError,ValueError,TypeError,AttributeError):pass
        else:raise ValueError('Зохиол дутуу эсвэл давхардсан байна. Санаагаа тодруулна уу.')
        if len(batch)!=n:raise ValueError('Зохиол дутуу байна.')
        for line in batch:
            line=' '.join(line.split())
            if not 4<=len(line)<=155 or not re.search('[а-яөү]',line,re.I) or line in lines:
                raise ValueError('Зохиол давхардсан эсвэл монгол өгүүлбэр үүссэнгүй. Санаагаа тодруулна уу.')
            lines.append(line)
    return lines

def design(doc,plan,check,progress):
    cache={}
    contexts=scene58.context(doc)
    failed=created=0
    for i,(scene,shot) in enumerate(zip(doc['scenes'],plan)):
        check()
        progress(10+89*i/len(plan))
        if scene.get('picture') or scene.get('parts') or scene.get('model3d','auto')!='auto':
            continue
        text=contexts[i]
        if not scene.get('camera'):shot['camera']=scene58.camera(text,i)
        if not scene.get('visualPrompt') and route(scene)!='rainy-mix':
            if re.search(r'\d+\s*%',text):shot['effect']='chart'
            continue
        if not scene.get('visualPrompt') and re.search(r'\d+\s*хувь',text):
            shot['effect']='chart'
            continue
        if not scene.get('action58'):shot['action58']=scene58.motion(scene['subtitle'])
        previous=(plan[i-1] if plan[i-1].get('parts') else doc['scenes'][i-1]) if i else None
        if not scene.get('visualPrompt') and scene58.carry(scene['subtitle'],previous):
            shot.update(model3d='custom',parts=[list(p) for p in previous['parts']])
            if previous.get('environment'):shot['environment']=previous['environment']
            created+=1
            continue
        landscape=scene58.landscape(text,doc['title'])
        if landscape:
            shot.update(model3d='custom',parts=landscape,environment='forest')
            created+=1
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
