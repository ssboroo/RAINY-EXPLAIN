"""Procedural low-poly sets, articulated subjects, perspective camera and CPU Z buffer."""
import ctypes,sys,random
from functools import lru_cache
from math import sin,cos,pi,sqrt
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from world_plan import check,seed

@lru_cache(1)
def painter():
    name='rainy3d.dll' if sys.platform=='win32' else 'rainy3d.so'
    lib=ctypes.CDLL(str(Path(__file__).resolve().parent/name))
    fn=lib.paint
    fn.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_float]
    fn.restype=ctypes.c_int
    return fn

@lru_cache(400)
def rgb(color):
    return np.array([int(color[k:k+2],16) for k in (1,3,5)],dtype=np.float32)

@lru_cache(12)
def mesh(kind):
    # Surfaces of revolution around Y with consistently outward-facing triangles.
    n=4 if kind=='box' else 10
    r=.70710678 if kind=='box' else .5
    profile=[(-.5,0),(-.5,r),(.5,0 if kind=='cone' else r),(.5,0)]
    if kind=='ball':profile=[(-.5*cos(pi*j/6),.5*sin(pi*j/6)) for j in range(7)]
    rings=[]
    for y,radius in profile:
        rings.append([(radius*cos(2*pi*k/n+pi/4),y,radius*sin(2*pi*k/n+pi/4)) for k in range(n)])
    faces=[]
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            for face in ((a[i-1],b[i-1],a[i]),(a[i],b[i-1],b[i])):
                if len(set(face))==3:faces.append(face)
    return np.asarray(faces,dtype=np.float32)

class Set:
    def __init__(self):
        self.faces=[]
        self.colors=[]
    def add(self,kind,pos,size,color,angle=0,roll=0):
        v=mesh(kind)*np.asarray(size,dtype=np.float32)
        if roll:
            c,s=cos(roll),sin(roll)
            v=v@np.array([[c,s,0],[-s,c,0],[0,0,1]],dtype=np.float32)
        if angle:
            c,s=cos(angle),sin(angle)
            v=v@np.array([[c,0,s],[0,1,0],[-s,0,c]],dtype=np.float32)
        self.faces.append(v+np.asarray(pos,dtype=np.float32))
        self.colors.append(np.broadcast_to(rgb(color),(len(v),3)))
    def bake(self):
        pts=np.concatenate(self.faces)
        normal=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
        light=np.maximum(0,normal@np.array([-.62,.72,-.31],dtype=np.float32))
        shade=.63+.13*normal[:,1]+.4*light
        colors=np.concatenate(self.colors)*shade[:,None]
        return pts,colors

# Zenith, horizon, ground, distant relief and foliage.
SKIES={
 'steppe':('#3696c9','#ffe5ad','#87ae53','#69927d','#c6ce62'),
 'forest':('#4ba6bf','#ffebbc','#59894c','#477e66','#16705b'),
 'city':('#493674','#fb9a79','#465267','#3c4666','#4f6381'),
 'space':('#06091f','#54457c','#524972','#817da8','#69d8ef'),
 'snow':('#6da1d1','#f9dddd','#d5e9f2','#91adcc','#408179'),
 'desert':('#d76656','#ffe395','#e6ab60','#b65f43','#71ac75'),
 'island':('#1e9ece','#ffefba','#fadc91','#24b2bd','#378356')}
def landscape(place,rng):
    _,_,ground,rock,leaf=SKIES[place]
    scene=Set()
    put=scene.add
    for z in range(-3,31,2):
        for x in range(-28,29,2):
            put('box',(x,-.18,z),(2,.36,2),ground)

    for j in range(23):
        x=(j-11)*2.6
        h=rng.uniform(2,7.5)
        if place=='city':
            z=rng.uniform(6,12)
            put('box',(x,h/2,z),(2.45,h,2),rng.choice([rock,leaf,'#666289']))
            for y in range(1,int(h)):
                for dx in (-.58,0,.58):
                    if rng.random()<.58:put('box',(x+dx,y,z-1.01),(.32,.45,.05),'#ffd083')
        else:
            put('cone',(x,h/2,16+rng.random()*5),(10,h,9),rock)
    if place=='city':
        for k in range(-8,9):put('box',(2*k,.015,0),(2,.03,3),'#303b52')
        for i in range(-7,8):put('box',(2*i,.04,1),(.95,.01,.1),'#ffdf95')
    if place=='island':
        put('box',(0,.02,13),(55,.04,21),rock)
        for i in range(50):
            put('box',(rng.uniform(-15,15),.05,rng.uniform(3,15)),(rng.uniform(.3,2),.02,.08),'#a0f1de')
    if place=='steppe':
        for x,z in [(-4,5),(4.5,6)]:
            put('tube',(x,.63,z),(3,1.26,3),'#fff2db')
            put('cone',(x,1.66,z),(3.25,.85,3.25),'#f5e4c3')
            for y in (.2,1.12):put('tube',(x,y,z),(3.06,.09,3.06),'#317395')
            put('box',(x,.55,z-1.47),(.7,1.1,.14),'#cf622c')
            put('tube',(x,2.14,z),(.48,.22,.48),'#a14125')
    if place in ('forest','snow','island'):
        for j in range(40 if place!='island' else 5):
            x=rng.choice([-1,1])*rng.uniform(2.5,11)
            z=rng.uniform(1,11) if place!='island' else 1.7
            h=rng.uniform(1.8,5.5)
            put('tube',(x,h*.24,z),(.22,h*.48,.22),'#724638')
            for k in range(3):
                r=h*(.46-.08*k)
                put('cone',(x,h*(.49+.17*k),z),(r,h*.5,r),
                    '#effaff' if place=='snow' and k else rng.choice([leaf,'#25826b','#35674f']))
    if place!='city':
        for j in range(100):
            x,z=rng.uniform(-11,11),rng.uniform(-1.8,10)
            if abs(x)<2.4 or (place=='island' and z>2.4):continue
            r=rng.uniform(.05,.5)
            put('cone',(x,r*.2,z),(r*1.5,r*.63,r),rng.choice([rock,leaf,ground]))
    return scene.bake()

def figure(scene,spec,x,y,phase,bob):
    actor=spec['actor']
    color=spec['color']
    dark='#172538'
    white='#fff4d9'
    def add(kind,a,b,c,w,h,d,col,roll=0):
        scene.add(kind,(x+a,y+b,c),(w,h,d),col,roll=roll)
    if actor=='none':return
    shadow=.98/(1+y*.42)
    scene.add('tube',(x+.12,.052,.12),(1.72*shadow,.012,.78*shadow),'#333244')
    if actor=='creature':
        design=random.Random(spec.get('design',0))
        width=design.uniform(.94,1.42)
        height=design.uniform(.92,1.38)
        ears=design.uniform(.31,.66)
        accent=design.choice(['#fbcc53','#fb9376','#bd95ff','#2edce6'])
        add('ball',0,1.14+bob,0,width,height,.96,color)
        add('ball',0,.98+bob,-.26,width*.76,height*.72,.61,white)
        add('ball',0,1.68+bob,-.21,width*1.03,.94,1,color)
        for side in (-1,1):
            add('cone',side*width*.34,2.02+ears*.23+bob,-.13,.28,ears,.29,accent,-side*.27)
            add('ball',side*.236,1.76+bob,-.65,.22,.26,.15,dark)
            add('ball',side*.23-.024,1.8+bob,-.72,.061,.065,.04,white)
            flap=sin(phase*2)*.54
            add('ball',side*(width*.48+.28),1.41+bob+.27*sin(flap),.18,.95,.31,.47,accent,side*flap)
            add('ball',side*.29,.41+bob+side*.09*sin(phase),0,.4,.64,.4,color)
            add('ball',side*.29,.14+bob+max(0,side*.18*sin(phase)),-.11,.49,.26,.55,accent)
        for j in range(5):
            add('ball',.26*j,.83+.07*j+.09*sin(phase-j*.7),.38+.09*j,.43-.052*j,.44-.05*j,.4,color)
        return
    if actor=='rocket':
        add('tube',0,1,0,.78,1.48,.78,white)
        add('cone',0,2.1,0,.82,.81,.82,color)
        add('ball',0,1.28,-.38,.44,.44,.1,dark)
        add('ball',0,1.28,-.44,.31,.31,.08,'#37dfff')
        for side in (-1,1):add('cone',.43*side,.58,0,.35,.99,.34,color,-side*.23)
        add('cone',0,.06,0,.41,.49+.1*sin(phase*3),.41,'#ffc65d',pi)
        return
    if actor in ('horse','fox'):
        fox=actor=='fox'
        fur='#e57834' if fox else '#874b32'
        h=.84+bob
        add('ball',0,h,0,1.65,.82,.72,fur)
        add('ball',-.88,h+.19 if fox else h-.13,0,1.06 if fox else .24,.33 if fox else 1,.36,fur if fox else dark,-.45)
        add('ball',.61,h+.36,0,.51,1.02,.52,fur,-.38)
        add('ball',.86,h+.76,0,.78,.66,.63,fur)
        add('ball',1.18,h+.63,0,.49,.33,.44,white if fox else '#bf8862')
        for side in (-1,1):
            add('cone',.76,h+1.14,.18*side,.23,.47,.24,fur)
            add('ball',1.02,h+.83,.27*side,.096,.12,.09,dark)
            for end in (-1,1):
                swing=sin(phase)*side*end
                add('tube',end*.5+.14*swing,h-.36,side*.2,.17,.75,.17,fur,.36*swing)
                add('box',end*.5+.27*swing,.15+max(0,side*end*cos(phase))*.15,side*.2,.23,.2,.19,dark)
        if not fox:add('box',0,h+.22,0,.55,.43,.78,color)
        return
    robot=actor=='robot'
    skin=white if robot else '#ffbd86'
    stride=(.61 if spec['action']=='run' else .38)*sin(phase) if spec['action'] in ('walk','run') else 0
    for side in (-1,1):
        a=side*stride
        add('tube',side*.19+.24*sin(a),.46+bob,side*.11,.24,.77,.25,dark,a)
        add('box',side*.19+.47*sin(a)+.03,.19+bob+.38*(1-cos(a)),side*.11-.05,.32,.22,.45,skin if robot else '#512f2e')
    add('box' if robot else 'tube',0,1.12+bob,0,.84,.81,.59,color)
    add('box',0,1.02+bob,-.31,.79,.105,.07,'#ffe384')
    for side in (-1,1):
        a=side*.26-stride*side
        if spec['action']=='jump':a=side*(.26+1.94*min(y,1))
        if spec['action']=='wave' and side==1:a=2.53+.33*sin(phase)
        if spec['action']=='fly':a=side*1.55
        add('tube',.44*side+.29*sin(a),1.38+bob-.29*cos(a),0,.2,.62,.22,color,a)
        add('ball',.44*side+.62*sin(a),1.38+bob-.62*cos(a),0,.25,.25,.25,skin)
    h=1.94+bob
    add('box' if robot else 'ball',0,h,0,1.04,.83,.84,skin)
    if robot:
        add('box',0,h,-.43,.88,.52,.1,dark)
        add('tube',0,h+.56,0,.06,.35,.06,dark)
        add('ball',0,h+.75,0,.21,.21,.21,color)
    else:
        add('ball',0,h+.26,.03,1.1,.49,.93,dark)
        add('tube',0,h+.36,0,1.18,.095,1.01,color)
        add('cone',0,h+.57,0,1,.4,.95,color)
        add('ball',0,h+.79,0,.16,.16,.16,'#ffba29')
    for side in (-1,1):
        add('ball',side*.205,h,-.493 if robot else -.375,.115,.17,.1,'#66f9ff' if robot else dark)
    add('box',0,h-.155,-.49 if robot else -.39,.18,.036,.045,white if robot else '#a64b36')

def scene3d(title,lines,i,size,spec,duration=4):
    check(spec)
    place=spec['place']
    rng=random.Random(seed(title+'|'+place))
    w,h=size
    sky,horizon,*_=SKIES[place]
    gradient=np.minimum(1,np.linspace(0,1.9,h,dtype=np.float32))[:,None]
    ramp=(1-gradient)*rgb(sky)+gradient*rgb(horizon)
    bg=Image.fromarray(ramp.astype('uint8')[:,None,:]).resize(size)
    brush=ImageDraw.Draw(bg)
    if place=='space':
        for _ in range(250):
            brush.circle((rng.randrange(w),rng.randrange(h//2)),rng.randrange(1,4),'white')
    radius=min(size)*.083
    brush.circle((w*.76,h*.18),radius,'#ffdfa0' if place!='space' else '#f2cdff')
    static,colors=landscape(place,rng)
    focal=min(w*1.12,h*1.01)
    distance=6.4 if spec['action']=='jump' else 5.7
    fn=painter()
    def draw(t):
        seconds=t*duration
        act=spec['action']
        phase=seconds*2*pi*(1.6 if act=='run' else .94)
        progress=t*2-1
        x=progress*(1.6 if act=='run' else .98 if act in ('walk','fly') else 0)
        y=.08
        if act=='jump':y+=1.17*4*t*(1-t)
        if act=='fly':y+=.42+.24*sin(phase)
        bob=.048*abs(sin(phase)) if act in ('walk','run') else .018*sin(phase)
        if act not in ('walk','run') and spec['actor'] in ('fox','horse'):phase=0
        dynamic=Set()
        figure(dynamic,spec,x,y,phase,bob)
        for j,part in enumerate(spec.get('parts',[])):
            a,b,c=part['at']
            m=part['motion']
            if m=='float':b+=.18*sin(seconds*2)
            if m=='bounce':b+=abs(sin(seconds*3))*.51
            if m=='orbit':a,c=a*cos(seconds)-c*sin(seconds),c*cos(seconds)+a*sin(seconds)
            dynamic.add(part['shape'],(a,b,c),part['size'],part['color'],seconds if m=='spin' else 0)
        moving,tint=dynamic.bake()
        objects=np.concatenate((static,moving))
        camera=spec['camera']
        yaw=(.41 if camera=='orbit' else .105)*progress
        dist=distance*(1-.075*t if camera=='push' else 1)
        aim=np.array([x*.78 if spec['actor']!='none' else 0,1.24+y*.63,0],dtype=np.float32)
        eye=aim+np.array([dist*sin(yaw),1.02+.24*cos(t*pi),-dist*cos(yaw)],dtype=np.float32)
        front=aim-eye
        front/=np.linalg.norm(front)
        right=np.array([cos(yaw),0,sin(yaw)],dtype=np.float32)
        up=np.cross(front,right)
        v=(objects-eye)@np.stack([right,up,front],axis=1)
        fog=np.clip((v[:,:,2].mean(1)-7)*.024,0,.66)[:,None]
        shade=np.concatenate((colors,tint))*(1-fog)+rgb(horizon)*fog
        faces=np.ascontiguousarray(np.column_stack([v.reshape(-1,9),shade.clip(0,255)]),dtype=np.float32)
        image=np.array(bg)
        if not fn(image.ctypes.data,w,h,faces.ctypes.data,len(faces),focal):
            raise ValueError('3D дүрсний хэмжээ хэт том байна.')
        return Image.fromarray(image)
    return draw
