"""Pin the MIT canvas sources under vendor. Bundle modules into local lexical scopes for file://."""
import re
from pathlib import Path
def bundle():
    v=Path('vendor')
    root=v/'mc/sdk'
    parts=['const Craft=(()=>{']
    order=['core/math','core/stage','core/canvas','core/easing','templates/typography','templates/motion','templates/transitions','templates/camera','templates/texture','templates/lighting']
    for name in order:
        key=name.split('/')[1]
        src=(root/(name+'.js')).read_text(encoding='utf8')
        exports=re.findall(r'export (?:function|const|class) (\w+)',src)
        src=re.sub(r"""import\s+({[^}]+})\s+from\s+['"](?:\.\./core/|\./)(\w+).js['"];""",r'const \1=mod_\2;',src)
        src=src.replace('export const ','const ').replace('export function ','function ')
        if key=='texture':
            # Bounded batches avoid quadratic work on software Canvas implementations.
            src=src.replace('c.arc(cx, cy, r, 0, Math.PI * 2);','c.arc(cx, cy, r, 0, Math.PI * 2); if ((typeof rx === "number" ? rx : x)%24===23) {c.fill();c.beginPath();}')
            src=src.replace('c.arc(px, py, rad, 0, Math.PI * 2);','c.arc(px, py, rad, 0, Math.PI * 2); if(j%72===69){c.fill();c.beginPath();}')
        if key=='stage':
            src=src.replace('"Microsoft YaHei",','"Segoe UI",').replace('"Noto Serif SC",','"Georgia",').replace('"Impact",','"Arial Black",')
        if key=='lighting': src=src.replace('SP · 24FPS · AUTO WB','30 КАДР/С')
        if key=='typography': src=src.replace('motioncraft — zsh','Rainy Explain')
        if key=='motion':src=src.replace('`spring(feel: "${params.feel}", bounce: ${bounce})`','""')
        parts.append('const mod_'+key+'=(()=>{\n'+src+'\nreturn {'+','.join(exports)+'};})();')
    parts.append('return ['+','.join('...mod_'+m+'.'+k+'_TEMPLATES' for m,k in zip([n.split('/')[1] for n in order[4:]],['TYPOGRAPHY','MOTION','TRANSITION','CAMERA','TEXTURE','LIGHTING']))+'];})();')
    parts.append("const rainBezier=(()=>{"+(v/'bezier/src/index.js').read_text(encoding='utf8').replace('export default function','function')+'\nreturn bezier;})();')
    parts.append("const outlineMN="+Path('app/mongolia.json').read_text()+';')
    return '\n'.join(parts)
