import re, unicodedata

def normalize(text,number):
    text=unicodedata.normalize('NFC',text).replace('\u00ad','').replace('ё̈','ё')
    text=re.sub(r'(?<=\d)[\u00a0\u202f ](?=\d{3}(?!\d))','',text)
    text=re.sub(r'(?<!\w)(\d{1,2}):(\d\d)(?!\d)',
        lambda m: (number(int(m[1]),True)+' цаг'+(' '+number(int(m[2]),True)+' минут' if int(m[2]) else ''))
          if int(m[1])<24 and int(m[2])<60 else m[0],text)
    def ordinal(m):
        n=int(m[1])
        if not 1<=n<10**12:return m[0]
        spoken=number(n)
        word=spoken.split()[-1]
        suffix='дугаар' if any(v in word for v in 'аоуяёю') else 'дүгээр'
        return spoken+' '+suffix
    text=re.sub(r'(?<!\w)(\d{1,12})-(?:р|дугаар|дүгээр)\b',ordinal,text)
    for symbol,word in [('км²','километр квадрат'),('м²','метр квадрат'),('м³','метр куб'),('км/ц','километр цаг'),('°С','°C')]:
        text=text.replace(symbol,' '+word+' ')
    text=re.sub(r'(?<!\w)(\d{1,2})/(\d{1,2})(?![\d/])',lambda m:{
        '2':'хоёрны','3':'гуравны','4':'дөрөвний','5':'тавны','6':'зургааны','7':'долооны',
        '8':'наймны','9':'есний','10':'аравны'}.get(m[2],number(int(m[2]))+' хуваарьтай')+' '+number(int(m[1])) if int(m[2]) else m[0],text)
    text=re.sub(r'(?<=\d)\s*\*\s*(?=\d)',' үржих ',text)
    return text.strip()
