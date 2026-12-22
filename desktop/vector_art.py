"""A bounded SVG subset for standalone illustrations and simple SMIL tracks."""
import io,math,re,json,http.client,sys
from functools import lru_cache
from xml.etree import ElementTree as ET
from pathlib import Path
from PIL import Image

TAGS=set('svg g defs path circle ellipse rect polygon polyline line linearGradient radialGradient stop title desc text tspan animateTransform animate'.split())
ATTRS=set('id x y x1 x2 y1 y2 cx cy r rx ry width height viewBox points d fill stroke fill-opacity stroke-opacity stroke-width opacity transform stroke-linecap stroke-linejoin fill-rule offset stop-color stop-opacity gradientUnits gradientTransform font-family font-size font-weight text-anchor preserveAspectRatio'.split())

def parse(data):
    if len(data)>500000 or '<!' in data or '<?' in data.replace('<?xml ',''):
        raise ValueError('SVG файлд зөвхөн энгийн вектор дүрс оруулна уу.')
    root=ET.fromstring(data)
    tracks=[]
    pending=[(None,root,0)]
    count=0
    while pending:
        parent,node,depth=pending.pop()
        count+=1
        tag=node.tag.rsplit('}',1)[-1]
        if tag not in TAGS or depth>32 or count>2000 or (node is root and tag!='svg'):
            raise ValueError('Дэмжихгүй SVG бүтэц.')
        node.tag=tag
        pending.extend((node,c,depth+1) for c in list(node))
        if tag in ('animate','animateTransform'):
            prop=node.get('attributeName')
            kind=node.get('type') if tag=='animateTransform' else None
            if kind:
                if kind not in ('translate','rotate','scale') or prop!='transform':raise ValueError('SVG хөдөлгөөн буруу байна.')
            elif prop not in ('opacity','cx','cy','x','y','r'):raise ValueError('SVG утга буруу байна.')
            dur=node.get('dur','3s')
            duration=float(dur[:-2])/1000 if dur.endswith('ms') else float(dur.removesuffix('s'))
            values=node.get('values') or node.get('from','')+';'+node.get('to','')
            steps=[[float(x) for x in part.replace(',',' ').split()] for part in values.split(';')]
            if (not .01<=duration<=300 or not 2<=len(steps)<=50 or len(tracks)>=48 or
                any(len(v)!=len(steps[0]) or not 1<=len(v)<=3 or not all(abs(n)<=1e5 for n in v) for v in steps)):
                raise ValueError('SVG хугацаа эсвэл утга буруу байна.')
            tracks.append((parent,prop,kind,duration,steps,node.get('repeatCount')=='indefinite'))
            parent.remove(node)
            continue
        for attr,value in list(node.attrib.items()):
            if attr not in ATTRS:
                del node.attrib[attr]
            elif ('url' in value.lower() and not re.fullmatch(r'url\(#[\w-]+\)',value)) or '\\' in value or '://' in value:
                raise ValueError('Гаднын холбоос дэмжихгүй.')
    if 'viewBox' not in root.attrib:
        width=float(root.get('width','1000').removesuffix('px'))
        height=float(root.get('height','1000').removesuffix('px'))
        root.set('viewBox',f'0 0 {width} {height}')
    bounds=list(map(float,root.get('viewBox').replace(',',' ').split()))
    if len(bounds)!=4 or not all(abs(v)<=100000 for v in bounds) or min(bounds[2:])<=0:
        raise ValueError('SVG хэмжээ буруу байна.')
    root.set('xmlns','http://www.w3.org/2000/svg')
    return root,tracks

def raster(data):
    try:
        import resvg_py
    except ImportError:
        if sys.platform!='linux':raise
        # Linux development environments may already ship librsvg with GdkPixbuf.
        import ctypes as c
        lib=c.CDLL('librsvg-2.so.2')
        ptr=c.c_void_p
        lib.rsvg_handle_new_from_data.restype=ptr
        lib.rsvg_handle_get_pixbuf.restype=ptr
        lib.gdk_pixbuf_get_pixels.restype=ptr
        blob=data.encode()
        handle=lib.rsvg_handle_new_from_data(blob,c.c_size_t(len(blob)),None)
        if not handle:raise ValueError('SVG')
        pix=lib.rsvg_handle_get_pixbuf(ptr(handle))
        try:
            if not pix:raise ValueError('SVG')
            w,h,stride=[getattr(lib,'gdk_pixbuf_get_'+k)(ptr(pix)) for k in ('width','height','rowstride')]
            return Image.frombytes('RGBA',(w,h),c.string_at(lib.gdk_pixbuf_get_pixels(ptr(pix)),stride*h),'raw','RGBA',stride)
        finally:
            if pix:lib.g_object_unref(ptr(pix))
            lib.g_object_unref(ptr(handle))
    return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=data))).convert('RGBA')

def animation(data,size,duration):
    root,tracks=parse(data)
    w,h=size
    root.set('width',str(w))
    root.set('height',str(h))
    def draw(t):
        for parent,prop,kind,seconds,steps,loop in tracks:
            frac=t*duration/seconds
            pos=(frac%1 if loop else min(1,frac))*(len(steps)-1)
            i=min(int(pos),len(steps)-2)
            value=' '.join(f'{a+(b-a)*(pos-i):.5f}' for a,b in zip(steps[i],steps[i+1]))
            parent.set(prop,f'{kind}({value})' if kind else value)
        return raster(ET.tostring(root,encoding='unicode'))
    if tracks:return draw
    still=draw(0)
    return lambda t:still

def read(path):
    with Path(path).open('rb') as f:return f.read(500001).decode('utf-8-sig')

def illustration(text,accent):
    """Create editable SVG without any network or model dependency."""
    from frames import subjects
    topics=subjects(text)
    key=topics[0] if topics else 'bulb'
    art={
        'coffee':'<path d="M230 425H674V558Q674 735 460 735T230 558Z" fill="white"/><path d="M674 455C904 422 845 649 667 603M165 778H807" fill="none" stroke="white" stroke-width="42" stroke-linecap="round"/><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -50;0 0" dur="2s" repeatCount="indefinite"/><path d="M350 368Q410 315 345 260M480 368Q540 315 475 240M610 368Q670 315 605 260" stroke="white" stroke-width="25" fill="none" stroke-linecap="round"/></g>',
        'leaf':'<path d="M228 690Q145 233 826 211Q795 854 325 738L698 337Z" fill="white"/>',
        'heart-handshake':'<path d="M500 787L215 495C62 260 363 135 500 331C637 135 938 260 785 495Z" fill="white"/>',
        'home':'<path d="M161 460L500 166L839 460H759V785H574V563H426V785H241V460Z" fill="white"/>',
        'music':'<path d="M400 689V298L761 210V596" fill="none" stroke="white" stroke-width="60"/><ellipse cx="311" cy="708" rx="118" ry="86" fill="white"/><ellipse cx="674" cy="617" rx="118" ry="86" fill="white"/>',
    }.get(key)
    if not art:
        from glyphs import MASKS
        import base64
        mask=Image.open(io.BytesIO(base64.b64decode(MASKS[key]))).convert('L').resize((150,150))
        segments=[]
        for y in range(150):
            row=''.join('1' if mask.getpixel((x,y))>100 else '0' for x in range(150))
            for run in re.finditer('1+',row):
                segments.append(f'M{run.start()} {y}h{run.end()-run.start()}v1H{run.start()}Z')
        art='<path transform="translate(200 200) scale(4)" fill="white" d="'+''.join(segments)+'"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">
<defs><linearGradient id="light" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="#222755"/></linearGradient></defs>
<circle cx="500" cy="500" r="413" fill="url(#light)"/>
<g><animateTransform attributeName="transform" type="rotate" from="0 500 500" to="360 500 500" dur="7s" repeatCount="indefinite"/>
<path d="M500 43A457 457 0 0 1 957 500 M500 957A457 457 0 0 1 43 500" fill="none" stroke="{accent}" stroke-width="9"/>
<circle cx="500" cy="43" r="25" fill="white"/><circle cx="500" cy="957" r="22" fill="{accent}"/></g>{art}</svg>'''

def local_svg(text,model):
    if not re.fullmatch(r'[a-zA-Z0-9_./:-]{1,96}',model):raise ValueError('Загварын нэрийг шалгана уу.')
    system=('Draw an original vector illustration of the idea. Return only valid SVG XML with viewBox="0 0 1000 1000". '
            'Use transparent background, paths, circles, rects, linearGradient and groups. No script, CSS, links, images, text or doctype. '
            'For motion use animateTransform with attributeName="transform", type="translate" or "rotate", values, dur and repeatCount="indefinite".')
    con=http.client.HTTPConnection('127.0.0.1',11434,timeout=180)
    try:
        body=dict(model=model,stream=False,think=False,messages=[dict(role='system',content=system),dict(role='user',content=text)])
        con.request('POST','/api/chat',json.dumps(body).encode(),{'Content-Type':'application/json'})
        reply=con.getresponse()
        if reply.status!=200:raise ValueError('Ollama загвараа шалгана уу.')
        raw=json.loads(reply.read(1500000))['message']['content']
        start=raw.index('<svg')
        data=raw[start:raw.index('</svg>',start)+6]
        parse(data)
        return data
    finally:con.close()
