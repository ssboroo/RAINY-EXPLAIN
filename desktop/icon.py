"""Generate the Obsidian Lime desktop and installer icon."""
from PIL import Image, ImageDraw

BG="#101217"
PANEL="#252931"
LIME="#D5F542"
S=4
im=Image.new('RGBA',(256*S,256*S))
d=ImageDraw.Draw(im)
def point(x,y):return (round((x*3.35+20)*S),round((y*3.35+20)*S))
def line(points,width=4,fill=LIME):
    coords=[point(*p) for p in points]
    thick=round(width*3.35*S)
    d.line(coords,fill=fill,width=thick,joint="curve")
    r=thick/2
    for x,y in (coords[0],coords[-1]):
        d.ellipse((x-r,y-r,x+r,y+r),fill=fill)

def arc(points):
    out=[]
    for j in range(21):
        t=j/20;q=1-t
        out.append(tuple(q*q*q*points[0][a]+3*q*q*t*points[1][a]+3*q*t*t*points[2][a]+t*t*t*points[3][a] for a in range(2)))
    return out

d.rounded_rectangle((6*S,6*S,250*S,250*S),radius=57*S,fill=BG,outline=PANEL,width=3*S)
cloud=[(18,42),(13,42)]+arc([(13,42),(0,42),(0,23),(12,22)])[1:]+arc([(12,22),(15,4),(37,4),(43,18)])[1:]+arc([(43,18),(62,16),(65,40),(47,42)])[1:]+[(43,42)]
line(cloud)
d.polygon([point(29,22),point(42,30),point(29,38)],fill=LIME)
for x in (23,34,45):line([(x,46),(x-4,54)])
im=im.resize((256,256),Image.Resampling.LANCZOS)
im.save('studio.ico',sizes=[(s,s) for s in (16,24,32,48,64,128,256)])
