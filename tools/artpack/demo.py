from pathlib import Path
import sys
sys.path[:0]=['.','desktop','commercial']
from artdirector import paint
from engine import render,OFFLINE_VOICE
from creative_engine import heuristic_plan

root=Path('samples').resolve()
root.mkdir(exist_ok=True)
lines=['Өглөөний нар Хөвсгөл нуурын мандалд тусна.',
       'Говийн элсэн манхан дунд тэмээ алхан одлоо.',
       'Шөнө болоход Монголын талд одод түгнэ.']
title='Монголын нэг өдөр'
job=dict(lines=lines,width=1920,height=1080,ids=[0,1,2],title=title,previous=['']+lines[:-1],look='film',seed=835)
paint(job,root,lambda:None,print,Path('cli/sd-cli.exe').resolve(),Path('models/dream.safetensors').resolve())
plan=heuristic_plan(title,lines)
for i,item in enumerate(plan):
    item.update(aiArt=True,visualPrompt=lines[i],camera=[[0,0,0,101],[100,35,-10,112]] if i!=1 else [[0,-45,0,113],[100,25,0,102]])
render(root/'Rainy-Cinema.mp4',title,lines,'auto',OFFLINE_VOICE,100,{},size=(1920,1080),
       pictures={i:str(root/f'{i}.png') for i in range(3)},canvas_plan=plan,transition=14)
