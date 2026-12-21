from math import sin,cos,pi

def geometry(draw,t,color):
    # Project a rotating cube, drawing the far faces first.
    a,b=t*pi*1.5,.43+.17*sin(2*pi*t)
    pts=[]
    for x,y,z in [(x,y,z) for z in (-1,1) for y in (-1,1) for x in (-1,1)]:
        x,z=x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)
        y,z=y*cos(b)-z*sin(b),y*sin(b)+z*cos(b)
        scale=960/(5+z)
        pts.append((1540+x*scale,590+y*scale,z))
    faces=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]
    shades=['#216886','#5545a1','#1d4781','#317881','#45378a','#1a416e']
    for i in sorted(range(6),key=lambda i:sum(pts[j][2] for j in faces[i]),reverse=True):
        draw.polygon([pts[j][:2] for j in faces[i]],fill=shades[i],outline=color,width=5)

def water(draw,t,phase):
    """Show evaporation, condensation, rain and runoff across a single landscape."""
    sky='#1c3655'
    draw.rounded_rectangle((1140,255,1860,936),64,fill=sky)
    sun=(1290,414)
    for i in range(12):
        a=i*pi/6+t*.6
        draw.line([(sun[0]+r*cos(a),sun[1]+r*sin(a)) for r in (82,108)],'#ffcd6a',8)
    draw.circle(sun,63,fill='#ffcd6a')
    draw.polygon([(1140,734),(1320,624),(1430,700),(1655,520),(1860,712),(1860,840),(1140,840)],fill='#496975')
    draw.polygon([(1575,584),(1655,520),(1740,600),(1660,574),(1630,592)],fill='#d6ebe7')
    draw.polygon([(1140,705),(1370,758),(1600,660),(1860,732),(1860,848),(1140,848)],fill='#218879')
    draw.rounded_rectangle((1140,780,1860,936),64,fill='#167cbb')
    draw.rectangle((1140,780,1860,844),fill='#167cbb')
    for i in range(14):
        x=1190+((i*137+t*92)%544)
        y=814+(i%4)*26
        draw.line((x,y,x+54,y),'#65d9ec',5)
    if phase==0:
        for i in range(5):
            x=1200+68*i
            y=770-((t*1.6+i/5)%1)*219
            draw.line((x,y+45,x,y),'#b2faff',6)
            draw.polygon([(x,y-15),(x-12,y+5),(x+12,y+5)],fill='#b2faff')
    if phase in (1,2):
        for dx,dy,r in [(-102,0,56),(-36,-34,78),(48,-19,66),(101,0,53)]:
            draw.circle((1610+dx+14*sin(5*t),415+dy),r*(min(1,.3+1.6*t) if phase==1 else 1),fill='#e5f5ff')
        if phase==2:
            for i in range(24):
                x=1470+(i*53)%298
                y=473+((i*.31+t*3)%1)*217
                draw.line((x,y,x-7,y+22),'#81defe',6)
    if phase==3:
        path=[(1660-231*u+38*sin(11*u),610+182*u) for u in (i/100 for i in range(101))]
        draw.line(path,fill='#54c9f3',width=24)
        for j in range(6):draw.circle(path[int((2*t+j/6)%1*100)],6,fill='white')
