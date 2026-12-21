from math import sin,cos,pi
def planet(d,x,y,r,t):
    for i in range(12,0,-1):
        d.circle((x,y),r+i*3,fill=(22,45+4*(12-i),90+6*(12-i)))
    for dy in range(-r,r+1):
        w=int((r*r-dy*dy)**.5)
        d.line((x-w,y+dy,x+w,y+dy),(25,125-int(55*dy/r),192-int(35*dy/r)))
        for a,b in [(-1.18,-.46),(.02,.64),(.88,1.36)]:
            k=dy/r
            left=a+.12*sin(k*11+a)+.1*cos(k*17)+.25*t
            right=b+.21*sin(k*7+b)+.12*cos(k*13)+.25*t
            if k>.03 and a<-.9:left+=.56
            if a>0 and k>.52:right-=.6
            if k<-.64 and a==.02:left+=.45
            if left<right and left<1.57:
                d.line((x+w*sin(max(-1.57,left)),y+dy,x+w*sin(min(1.57,right)),y+dy),'#65d9b8')
        if abs(dy)>r*.91:d.line((x-w,y+dy,x+w,y+dy),'#def7ff')
    for j in range(6):
        yy=y-r*.54+j*51
        xx=x-r*.5+sin(t*3+j*17)*60
        d.rounded_rectangle((xx,yy,xx+120+j*4,yy+12),6,'#bef2f2')

def orbits(d,t,accent):
    x,y=1380,474
    for j in range(3):
        angle=pi*j/3
        def point(u):
            a,b=354*cos(u),135*sin(u)
            return (x+a*cos(angle)-b*sin(angle),y+b*cos(angle)+a*sin(angle))
        d.line([point(i*pi/100) for i in range(201)],'#536698',5)
        d.circle(point(t*pi*3+2*j), 20,fill='#6cebd6')
    for i in range(24):
        radius=14*(i**.5)
        d.circle((x+sin(i*2.4+t)*radius,y+cos(i*2.4+t)*radius),19,fill=accent if i%2 else '#f39177')

def illustrate(kind,title,line,index,total):
    from scenes import label,gradient,panel
    from PIL import ImageDraw
    import random
    base=gradient((7,14,37),(35,34,77))
    pen=ImageDraw.Draw(base)
    rng=random.Random(53)
    for _ in range(375):
        pen.circle((rng.randrange(1920),rng.randrange(878)),rng.choice([1,2,3]),fill=rng.choice(['#627ca0','#364a70','#a6bfdb']))
    label(pen,(110,78),title,36,'#acf2df',width=1390)
    label(pen,(1800,78),f'{index+1:02d}   /   {total:02d}',32,'#ebf7ff','rm')
    def frame(t,enter):
        img=base.copy()
        d=ImageDraw.Draw(img)
        if kind=='earth':
            planet(d,1360,477,280,t)
            a=t*2*pi-.48
            x,y=1360+402*cos(a),477+311*sin(a)
            d.circle((x,y),47,fill='#d4dded')
            d.circle((x-17,y+7),12,fill='#99a9be')
            d.circle((x+15,y-17),8,fill='#99a9be')
            label(d,(110,335),'ДЭЛХИЙ БА САР',34,'#91ebd2')
            label(d,(110,455),'Дэлхий',115)
            label(d,(110,616),'Сар',48,'#dddeff')
            d.line((240,617,820,617,x,y),'#95a5c6',2)
            d.circle((x,y),6,fill='white')
        else:
            orbits(d,t,'#b0a7ff')
            label(d,(110,335),'АТОМЫН БҮТЭЦ',34,'#91ebd2')
            label(d,(110,455),'Атом',115)
            for i,(color,txt) in enumerate([('#f39177','Протон'),('#b0a7ff','Нейтрон'),('#6cebd6','Электрон')]):
                d.circle((131,580+70*i),14,fill=color)
                label(d,(172,580+70*i),txt,38)
        if enter>.08:panel(d,line)
        d.rectangle((0,1066,1920*(index+t)/total,1080),fill='#a899fa')
        return img
    return frame
