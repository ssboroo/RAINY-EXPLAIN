"""Lesson → constrained rule graph → Game-Anything native project."""
import html, json, os, subprocess, tempfile, shutil
from pathlib import Path
from collections import deque
import httpx
from pydantic import BaseModel, Field, StringConstraints, model_validator
from typing import Annotated

Label=Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=36,pattern=r"^[А-Яа-яЁёӨөҮү][А-Яа-яЁёӨөҮү 0-9-]{0,35}$")]
Index=Annotated[int,Field(ge=0,le=3)]
Amount=Annotated[int,Field(ge=1,le=3)]

class Rule(BaseModel):
    name:Label
    source:Index
    target:Index
    cost:Amount
    gain:Amount

class Plan(BaseModel):
    title:Label
    mission:Annotated[str,StringConstraints(strip_whitespace=True,min_length=2,max_length=140)]
    resources:list[Label]=Field(min_length=4,max_length=4)
    actions:list[Rule]=Field(min_length=4,max_length=6)
    goal:Amount

    @model_validator(mode='after')
    def sensible(self):
        if len(set(self.resources))!=4 or len({a.name for a in self.actions})!=len(self.actions):
            raise ValueError('Use different names')
        if any(a.source==a.target for a in self.actions):
            raise ValueError('No self loops')
        if not any(c in 'ӨөҮү' or 'А'<=c<='я' for c in self.mission):
            raise ValueError('Use Mongolian')
        return self

def solve(plan):
    initial=(9,0,0,0)
    queue=deque([(initial,[])])
    seen={initial}
    while queue:
        state,path=queue.popleft()
        if state[3]>=plan.goal:
            if len(set(path))<2:break
            return path
        if len(path)>=12:continue
        for i,a in enumerate(plan.actions):
            if state[a.source]<a.cost:continue
            after=list(state)
            after[a.source]-=a.cost
            after[a.target]=min(9,after[a.target]+a.gain)
            if tuple(after) not in seen:
                seen.add(tuple(after))
                queue.append((tuple(after),path+[i]))
    raise ValueError('Need a solvable chain of at least two actions')

def design(brief):
    water='усны эргэлт' in brief.split(' · ')[0].casefold()
    prompt="""Чи монгол сургуулийн багш. Хичээлийн сэдвээр шинэ тоглоом зохио.
Зөвхөн монгол кириллээр бич. Товч гарчиг, зорилго, хичээлээс авсан дөрвөн ялгаатай нэр томьёо, үйлдлүүд зохио.
Нөөцийн дугаар 0, 1, 2, 3. Нэрийн өмнө дугаар бүү бич. Эхлээд 0 дугаартай нөөц 9 ширхэг байна.
3 дугаартай нөөцийг зорилтот тоонд хүргэвэл хожно. Нэг үйлдэл source нөөцөөс cost ширхгийг зарцуулж target нөөцөөс gain ширхгийг өгнө.
0→1, 1→2, 2→3 хувирал болон нэмэлт салаа зам эсвэл буцаан хувиргах үйлдэл оруул. 0→3 шууд гарц бүү оруул.
Үйлдэл бүр өөр нэртэй байна. Хичээлийн агуулга, багшийн санааг ашигла. Бусдын тоглоом, дүрийг бүү хуул.
"""+brief
    if water:
        prompt+='\nНөөцийн дараалал Ус, Уур, Үүл, Бороо. Ууршуулах, хөргөх, бороо оруулах, голд цутгах гэсэн үйл явцаар эргэлдэнэ.'
    for attempt in range(3):
        response=httpx.post(os.getenv('OLLAMA_URL','http://127.0.0.1:11434').rstrip('/')+'/api/generate',
            json=dict(model=os.environ['OLLAMA_MODEL'],prompt=prompt,format=Plan.model_json_schema(),
                      stream=False,think=False,options=dict(num_ctx=8192,num_predict=1300,temperature=.55)),
            trust_env=False,timeout=360)
        response.raise_for_status()
        try:
            plan=Plan.model_validate_json(response.json()['response'])
            if water:
                # Align model quantities with the same reviewed vocabulary as topic_cards.
                names={(0,1):'Ууршуулах',(1,2):'Хөргөх',(2,3):'Бороо оруулах',(3,0):'Ус цуглуулах',
                       (2,1):'Үүл сарниулах',(1,0):'Шингэрүүлэх'}
                if not all(edge in [(a.source,a.target) for a in plan.actions] for edge in [(0,1),(1,2),(2,3)]):
                    raise ValueError('Missing phase')
                rules={(a.source,a.target):a for a in plan.actions if (a.source,a.target) in names}
                rules.setdefault((3,0),Rule(name=names[3,0],source=3,target=0,cost=1,gain=1))
                plan=Plan(title='Усны эргэлт',mission='Усыг ууршуулж, уурыг хөргөн үүл үүсгээд бороо оруулаарай.',
                          resources=['Ус','Уур','Үүл','Бороо'],goal=plan.goal,
                          actions=[a.model_copy(update={'name':names[k]}) for k,a in rules.items()])
            else:
                plan.mission=f'«{plan.resources[3]}» нөөцийг {plan.goal} нэгжид хүргээрэй.'
            solve(plan)
            return plan
        except (KeyError,ValueError):
            prompt+='\nДахин оролд. 0→1, 1→2, 2→3, 3→0 гэсэн дөрвөн үйлдэл ашигла. Зарцуулалт 1, гарц 1, зорилго 2.'
    raise ValueError('No playable design')

def standalone(data):
    js=Path('static/native.js').read_text().replace('export function play','function play')
    css=Path('static/native.css').read_text()
    params=json.dumps(data,ensure_ascii=True).replace('<',r'\u003c')
    return ('<!doctype html><html lang="mn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>'+html.escape(data['title'])+'</title><style>body{margin:0;background:#0a1529}'+css+
        '</style><main id="board"></main><script>'+js+'\nplay(document.querySelector("#board"),'+params+')</script></html>')

def generate(brief,designer=design):
    cli=str(Path(os.environ['GA_CLI']).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        env={k:os.environ[k] for k in ('PATH','PLAYWRIGHT_BROWSERS_PATH','LANG') if k in os.environ}
        env.update(HOME=tmp,GA_LESSONS_DISABLED='1',CI='1')
        def ga(*args):
            return subprocess.run(['node',cli,*args],cwd=tmp,env=env,timeout=150,
                capture_output=True,text=True,check=True)
        name='rainy-lesson'
        ga('start',name,'RAINY • '+brief,'--mode','native')
        ga('next',name)
        folder=Path(tmp)/name
        plan=designer(brief)
        path=solve(plan)
        data=dict(**plan.model_dump(),limit=len(path)+3)
        def update(file,**changes):
            p=folder/file
            p.write_text(json.dumps(dict(json.loads(p.read_text()),**changes),ensure_ascii=False))
        request=json.loads((folder/'requirements.json').read_text())['userWords']
        update('requirements.json',frozen=True,requirements=[dict(id='R1',source='user',text=request,quote=request,check=dict(kind='play'))])
        steps=[dict(click='#action'+str(i),expect='Алхам '+str(n+1)) for n,i in enumerate(path)]
        steps[-1]['expect']='Яллаа!'
        steps.append(dict(click='#retry',expect='Эхлэхэд бэлэн'))
        update('ga.json',title=plan.title,genre='puzzle',entry='game/index.html',engine='2d',
            platforms=['desktop','phone'],orientation='any',viewport=dict(width=1280,height=720),
            knowledgeGoal=plan.mission,license=dict(code='MIT',file='LICENSE'),play=dict(mode='finite',steps=steps))
        (folder/'game').mkdir(exist_ok=True)
        (folder/'game/index.html').write_text(standalone(data))
        (folder/'RUN.md').write_text('Open game/index.html. Use the conversion buttons to reach the target within the turn limit. Дахих resets the puzzle.')
        shutil.copyfile('Native.LICENSE',folder/'LICENSE')
        ga('verify',name,'--profile','portfolio','--level','basic')
        ga('next',name)
        return data
