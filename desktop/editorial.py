"""Text-driven motion layouts. Display figures and statements from the script only."""
import re,math
from PIL import ImageDraw


LAYOUTS={'Урилга':'invite','Асуулт':'question','Эшлэл':'quote','Жагсаалт':'list',
         'Харьцуулалт':'compare','Мэдээ':'news','Үнэ, санал':'offer','Подкаст':'audio',
         'Харилцан яриа':'chat','Кино гарчиг':'cinema','Хуанли':'calendar','Дижитал':'digital'}
RULES=[
 ('invite',r'урилга|урьж байна|хурим|хүндэт зоч|invitation|wedding|приглаша|mariage|hochzeit'),
 ('question',r'[?？]|яагаад|хэрхэн|how to|почему|comment faire|warum'),
 ('quote',r'[“«]|хэлсэн байдаг|эшлэл|ишлэл|quote|цитат|citation'),
 ('compare',r'эсрэг|харьцуул|\bvs\.?\s|versus|сравнен|→|↔'),
 ('calendar',r'\d{1,2}:\d{2}|\d+\s*сарын|\d{4}[-./]\d{1,2}[-./]\d{1,2}|хуваарь|schedule|календар'),
 ('news',r'шуурхай|мэдээлж байна|мэдээ|breaking|news|новости|actualités|nachrichten'),
 ('offer',r'үнэ|хямдрал|төгрөг|₮|[$€₽]|price|discount|sale|скидк|prix|precio|rabatt'),
 ('audio',r'подкаст|хөгжим|дуу хоолой|podcast|music|музык|musique'),
 ('chat',r'мессеж|харилцан яриа|чат|message|chat|диалог'),
 ('list',r'жагсаалт|найрлага|орц\b|checklist|ingredients|список|[,，].+[,，]'),
 ('cinema',r'кино|адал явдал|үлгэр|нэгэн цагт|film|trailer|cinema|once upon|сказка'),
 ('digital',r'программ|код бич|хиймэл оюун|дижитал|технолог|software|digital|\bai\b|технология')]
def match(text):
    return next((key for key,rx in RULES if re.search(rx,text,re.I)),None)

def animate(mode,title,line,i,size,base,theme,put,icon,keys,number):
    w,h=size
    cx,cy=w//2,round(h*.427)
    dark,mid,accent,_=theme
    ink='#f8f7f1'
    pad=round(w*.077)
    span=w-2*pad
    wide=w>h
    headline=' '.join(line.split()[:7]).rstrip('.,')
    chunks=[s.strip() for s in re.split(r'[,，;•]|\s+[-–—]\s+',line) if s.strip()]
    def draw(t,enter):
        im=base.copy()
        d=ImageDraw.Draw(im,'RGBA')
        u=1-max(0,1-3*t)**3
        def label(text,x,y,fs,width=span,color=ink,rows=2,anchor='mm'):
            put(d,x,y,text,fs,width,color,anchor,rows)
        def shape(key,x,y,r,color=accent):
            x,y=round(x-r/2),round(y-r/2)
            im.paste(color,(x,y,x+r,y+r),icon(key,r))
        def box(x,y,a,b,color,r=24,edge=None):
            d.rounded_rectangle((x-a/2,y-b/2,x+a/2,y+b/2),r,fill=color,outline=edge,width=3)
        if mode=='invite':
            for j in (0,12):
                d.rounded_rectangle((pad+j,cy-337+j,w-pad-j,cy+337-j),72,outline=accent+('bb' if not j else '55'),width=3)
            for j in range(22):
                a=j*2.4
                x=cx+span*.41*math.cos(a);y=cy+265*math.sin(a)
                r=3+3*math.sin(t*7+j)
                d.polygon([(x,y-2*r),(x+r,y),(x,y+2*r),(x-r,y)],accent)
            for k in (-1,1):
                d.ellipse((cx+k*21-38,cy-230,cx+k*21+38,cy-154),outline=accent,width=5)
            label(title,cx,cy-12+22*(1-u),101,span*.74,ink)
            d.line((cx-160*u,cy+147,cx+160*u,cy+147),accent,3)
            label(headline,cx,cy+206,34,span*.8,accent)
        elif mode=='question':
            d.ellipse((cx-115,cy-320,cx+115,cy-90),fill=accent)
            label('?',cx,cy-205+15*math.sin(6*t),166,200,dark)
            label(line,cx,cy+103+45*(1-u),91,span,ink,3)
        elif mode=='quote':
            label('“',cx,cy-190,268,245,accent)
            label(line.strip('“”«»'),cx,cy+22+32*(1-u),83,span,ink,3)
            d.line((cx-80*u,cy+222,cx+80*u,cy+222),accent,4)
            label(title,cx,cy+285,32,span,accent)
        elif mode=='list':
            items=chunks[:4] or [line]
            label(title,pad,cy-269,61,span,accent,1,'lm')
            for j,part in enumerate(items):
                y=cy-137+126*j
                x=cx+105*(max(0,1-4*t+j*.43)**3)
                box(x,y,span,107,dark+'e0',21,accent+'69')
                label(f'{j+1:02}',x-span/2+72,y,43,106,accent)
                label(part,x-span/2+153,y,47,span-197,ink,1,'lm')
        elif mode=='compare':
            pair=re.split(r'\s*(?:\bvs\.?\s|versus|эсрэг|→|↔|\s—\s)\s*',line,maxsplit=1,flags=re.I)
            if len(pair)<2 or not all(pair):pair=[title,line]
            for j,part in enumerate(pair):
                x=cx+(-1 if not j else 1)*(span*.251+60*(1-u))
                box(x,cy,span*.466,514,accent if j else dark,45,accent)
                col=dark if j else accent
                shape(keys[j],x,cy-97,141,col)
                label(part,x,cy+96,60,span*.395,col,3)
            box(cx,cy,90,90,ink,45)
            label('↔',cx,cy,55,83,dark)
        elif mode=='news':
            for j in range(5):
                a=round(w*(.57+.1*j-.12*t))
                d.polygon([(a,0),(a+60,0),(a-370,h),(a-430,h)],accent+'21')
            shape('world',w-pad-154,cy-127,295,accent)
            box(pad+span*.28,cy-139,span*.56,98,accent,5)
            label(title,pad+27,cy-139,46,span*.56-52,dark,1,'lm')
            box(cx,cy+83,span,292,dark+'f0',5)
            label(line,pad+38,cy+82,70,span-80,ink,3,'lm')
            d.line((pad,cy+237,pad+span*u,cy+237),accent,10)
        elif mode=='offer':
            badge=number[0] if number else headline
            for j in range(18):
                a=j*math.pi/9+t*.27
                d.line((cx+259*math.cos(a),cy+259*math.sin(a),cx+311*math.cos(a),cy+311*math.sin(a)),accent+'88',6)
            box(cx,cy,span*.84,378,accent,52)
            for x in (cx-span*.42,cx+span*.42):d.circle((x,cy),42,dark)
            label(title,cx,cy-106,40,span*.68,dark,1)
            label(badge,cx,cy+30+26*(1-u),154,span*.68,dark,1)
        elif mode=='audio':
            for j in range(63):
                x=pad+span*j/62
                a=12+(1+math.cos((j-31)*.096))*65*(1+.63*math.sin(j*.7+t*13))
                box(x,cy-62,span/90,2*a,accent if j/62<t else ink+'9f',6)
            label(title,cx,cy+226,71)
        elif mode=='chat':
            for j,part in enumerate([title,line]):
                x=cx+(-1 if j==0 else 1)*span*.07
                y=cy-161+j*303+54*max(0,1-4*t+j*.54)**3
                box(x,y,span*.83,247,accent if j else dark,58,accent)
                label(part,x,y,58,span*.71,dark if j else ink,3)
        elif mode=='cinema':
            for j in range(95):
                x=(j*547+t*60)%w;y=(j*313-t*76)%h
                d.circle((x,y),1.8+(j%5)*.55,accent+'85')
            for side in (-1,1):
                y=cy+side*180
                d.line((cx-span*.42*u,y,cx+span*.42*u,y),accent,3)
            label(title,cx,cy,round(112+16*t),span*.88)
            label(headline,cx,cy+245,33,span,accent)
        elif mode=='calendar':
            box(cx,cy,span*.85,531,ink,44)
            box(cx,cy-172,span*.85,187,accent,44)
            for x in (cx-span*.27,cx+span*.27):box(x,cy-257,35,105,dark,17)
            label(title,cx,cy-162,56,span*.74,dark,1)
            label(line,cx,cy+83+16*(1-u),86,span*.73,dark,3)
        elif mode=='digital':
            box(cx,cy,span,547,dark+'ed',36,accent+'80')
            for j,c in enumerate(('#fc7974','#ffcd64','#69df97')):d.circle((pad+55+47*j,cy-212),12,c)
            d.line((pad,cy-159,w-pad,cy-159),accent+'75',2)
            label('>  '+title,pad+43,cy-77,49,span-90,accent,1,'lm')
            label(headline[:max(1,int(len(headline)*min(1,t*2.3)))]+(' ▌' if int(t*8)%2 else ''),pad+43,cy+86,73,span-95,ink,3,'lm')
        d.line((pad,h-45,pad+span*t,h-45),accent,5)
        return im
    return draw
