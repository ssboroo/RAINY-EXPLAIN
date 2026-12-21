import re
import operator

def math_cards(text):
    cards=[]
    for a,op,b in re.findall(r'(?<![\w.,])([0-9]{1,4})\s*([+×*−-])\s*([0-9]{1,4})(?!\w|[.,][0-9])',text):
        fn={'+':operator.add,'*':operator.mul,'×':operator.mul,'-':operator.sub,'−':operator.sub}[op]
        x,y=int(a),int(b)
        value=fn(x,y)
        if fn==operator.mul and x==0: continue
        expr=f'{x} {op} {y}'
        if any(c['line']==f'{expr} = {value}' for c in cards): continue
        cards.append(dict(line=f'{expr} = {value}',game=[expr+' = ?',str(value),str(value+1),str(value-1)],
            test=[f'{x} {op} □ = {value}',str(y),str(y+2),str(y+1)],
            task=expr+' үйлдлийг хэрхэн бодсоноо тайлбарлаарай.',example=f'{expr} = {value}'))
        if len(cards)==10: break
    return cards

def vocabulary(text):
    pairs={}
    for s in text.splitlines():
        m=re.fullmatch(r"\s*([A-Za-z][A-Za-z ']{0,35})\s*[-–—:=]\s*([А-Яа-яӨөҮүЁё ]{1,45})\s*",s)
        if m and m[2].strip() and m[2].strip() not in pairs.values():
            pairs[m[1].strip().lower()]=m[2].strip()
        if len(pairs)==10: break
    if len(pairs)<3:return []
    result=[]
    for word,mn in pairs.items():
        other=[w for w in pairs if w!=word][:2]
        result.append(dict(line=f'{word} — {mn}',game=[mn,word,*other],test=[word,mn,*[pairs[w] for w in other]],
            task=f'“{word}” үгийг ашиглан өгүүлбэр зохиогоорой.',example=f'{word} — {mn}'))
    return result

def detect_mode(title,text):
    """Infer one of the existing modes, leaving manual overrides untouched."""
    if len(vocabulary(text))>=3:return 3
    name=title.casefold()
    if 'ээш' in name or 'элсэлтийн шалгалт' in name:return 4
    if re.search('түүх|он цаг|хаант улс',name):return 2
    if re.search('зөв бич|монгол хэл|найруулга',name):return 1
    if re.search('физик|биологи|ургамал|хими|соёололт|усны эргэлт|байгалийн ухаан',name):return 5
    if len(math_cards(text))>=3:return 0
    if len(re.findall(r'\b[12]\d{3}\s+он',text.lower()))>=2:return 2
    if re.search('усны уур|ургамал|молекул|энерги|гэрлийн хурд|агаарын даралт|гариг|фотосинтез',text.casefold()):return 5
    if re.search('үсэг|эгшиг|гийгүүлэгч|дүрэм',text.casefold()):return 1
    return 4
