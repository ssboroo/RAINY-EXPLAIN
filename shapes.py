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
