"""Build the public sample pack. No connection to the live database or keys."""
from pathlib import Path
import base64
import io
import json
import random
import re
import sys
from scenes import main_scene
from subjects import math_cards, vocabulary

def questions(rows):
    return [dict(line=line,game=[q,answer,a,b]) for line,q,answer,a,b in rows]

samples=[
    ('Тооны арлууд','Нэмэх, хасах, үржүүлэх',math_cards('4 + 5, 7 × 3, 9 − 2, 6 × 8, 23 + 19')),
    ('Үсгийн эвлүүлэг','Монгол үгээ зөв бичье',questions([
        ('Бид номын санд суув.','Бид ____ санд суув.','номын','номийн','номин'),
        ('Нар уулын цаана жаргав.','Нар ____ цаана жаргав.','уулын','уулийн','уулан'),
        ('Тэр хичээлээ давтлаа.','Тэр ____ давтлаа.','хичээлээ','хичэлээ','хичээлэ'),
        ('Миний дэвтэр цэвэрхэн.','____ дэвтэр цэвэрхэн.','Миний','Минийй','Минийг')])),
    ('Цаг хугацааны аялал','Монголын түүх',questions([
        ('1206 онд Их Монгол Улс байгуулагдав.','Их Монгол Улс хэдэн онд байгуулагдсан бэ?','1206','1227','1162'),
        ('1911 онд Монгол Улс тусгаар тогтнолоо сэргээн тунхаглав.','Тусгаар тогтнолоо сэргээн тунхагласан он аль вэ?','1911','1924','1992'),
        ('1924 онд анхны Үндсэн хуулийг батлав.','Анхны Үндсэн хуулийг хэдэн онд баталсан бэ?','1924','1921','1911'),
        ('1992 онд шинэ Үндсэн хуулийг батлав.','Шинэ Үндсэн хуулийг хэдэн онд баталсан бэ?','1992','1990','1996')])),
    ('Үгийн хос','Англи үг',vocabulary('sun — нар\nwater — ус\nmountain — уул\ntree — мод\nbook — ном\ncloud — үүл')),
    ('Сорилын цаг','Хувь ба тооцоо',questions([
        ('80-ын 25% нь 20.','80-ын дөрөвний нэг хэд вэ?','20','25','40'),
        ('60 минутын 50% нь 30 минут.','Хагас цаг хэдэн минут вэ?','30','15','45'),
        ('200-ын 10% нь 20.','200 төгрөгийн 10% хэд вэ?','20','2','10'),
        ('100-аас 75 нь 75%.','100 сурагчийн 75 нь ирсэн бол хэдэн хувь нь ирээгүй вэ?','25%','75%','15%')])),
    ('Туршилтын өрөө','Усны эргэлт',questions([
        ('Нарны дулаанаар ус ууршина.','Ердийн даралтад цэвэр ус хэдэн хэмд буцлах вэ?','100 °C','50 °C','0 °C'),
        ('Усны уур хөрөхөд жижиг дуслууд үүснэ.','Усны уур шингэн болохыг юу гэдэг вэ?','Шингэрэх','Хайлах','Уурших'),
        ('Бороо нь шингэн усны дуслаас тогтоно.','Ердийн даралтад 20 °C хэмтэй цэвэр ус ямар төлөвтэй вэ?','Шингэн','Хатуу','Хий'),
        ('Ус гол мөрнөөр урсаж, нуурт цутгана.','Ердийн даралтад мөс хэдэн хэмд хайлах вэ?','0 °C','20 °C','100 °C')]))
]

def build(target):
    def read(name):return Path(name).read_text(encoding='utf8')
    def code(name):
        source=re.sub('^import .*$', '',read('static/'+name+'.js'),flags=re.M)
        return source.replace('export function','function')
    lessons=[]
    for mode,(name,title,cards) in enumerate(samples):
        frames=[]
        questions=[]
        for idx,c in enumerate(cards):
            frame=main_scene(title,c['line'],idx,len(cards))(.84,1)
            buf=io.BytesIO()
            frame.resize((960,540)).save(buf,'JPEG',quality=86)
            frames.append(base64.b64encode(buf.getvalue()).decode('ascii'))
            q,right,*wrong=c['game']
            choices=[right,*wrong]
            random.shuffle(choices)
            questions.append(dict(game=[q,'',right],practice=[q,*choices]))
        lessons.append(dict(mode=mode,title=title,name=name,frames=frames,cards=questions,marks=dict(game=0)))
    html="""<!doctype html><html lang="mn"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>RAINY EXPLAIN · Тоглоомын сан</title><style>"""+read('static/style.css')+"""
.features .cover{padding:0;overflow:hidden}.cover img{width:100%;display:block}.cover div{padding:20px}
.cover button{margin:0;width:100%}.cover h2{font-size:21px}
</style><header><strong>◈　ТОГЛООД СУР</strong><span>RAINY EXPLAIN</span></header>
<main><div id="notice"></div><div id="root"></div></main><script>
/*"""+read('Game.LICENSE')+'*/\n'+read('static/ga-kernel.js')+';\n'+code('game')+code('activities')+code('arcade')+"""
const pack="""+json.dumps(lessons,ensure_ascii=False)+"""
const root=document.getElementById('root')
function show(html){root.innerHTML=html;scrollTo(0,0)}
function menu(){
 show('<section class="hero"><small>RAINY EXPLAIN　 /　 ДАДЛАГА</small><h1>Тоглоомын сан</h1><p>Зургаан хичээлээс сонгоорой. Интернэт шаардахгүй. Оноо ангийн дүнд орохгүй.</p></section><div class="features"></div>')
 pack.forEach(lesson=>{
   const card=document.createElement('section')
   card.className='cover'
   card.innerHTML='<img alt="" src="data:image/jpeg;base64,'+lesson.frames[0]+'"><div><small>'+lesson.cards.length+' ҮЕ</small><h2>'+lesson.name+'</h2><p>'+lesson.title+'</p><button>Нээх →</button></div>'
   card.querySelector('button').onclick=()=>openGame(lesson)
   $('.features').append(card)
 })
}
function openGame(lesson){
 show('<button id="home">← Тоглоомын сан</button><section class="hero"><small>'+lesson.title+'</small><h1>'+lesson.name+'</h1></section><section id="video" hidden></section>')
 $('#home').onclick=menu
 const api=async path=>{
   const index=Number(path.split('/').pop())
   const bytes=Uint8Array.from(atob(lesson.frames[index]),c=>c.charCodeAt(0))
   return new Blob([bytes],{type:'image/jpeg'})
 }
 mountGames({lesson,teacher:false,show,api,offline:true,back:()=>openGame(lesson)})
}
menu()
</script></html>"""
    Path(target).write_text(html,encoding='utf8')

if __name__=='__main__':build(sys.argv[1])
