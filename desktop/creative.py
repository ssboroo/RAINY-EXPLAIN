"""Script import, local writing and synthesis of original background loops."""
import hashlib,http.client,json,random,re,wave
from pathlib import Path
import numpy as np

MOODS={'Тайван':76,'Урам зориг':106,'Эрч хүч':128,'Нууцлаг':86}

def music(path,text,mood):
    from synthesizer import Synthesizer
    rng=random.Random(hashlib.sha256((text+mood).encode()).digest())
    rate=48000
    beat=round(rate*60/MOODS[mood])
    result=np.zeros((beat*32,2))
    soft=Synthesizer(rate=rate,attack=.2,release=.42,use_osc2=True,osc2_volume=.15,osc2_detune=4)
    bell=Synthesizer(rate=rate,attack=.012,release=.35,decay=.32,sustain=.19,use_osc2=True,osc2_volume=.24)
    root=rng.choice([45,48,50,52])
    chords=[(0,4,7,11),(7,11,14,16),(9,12,16,19),(5,9,12,16)]
    if mood=='Нууцлаг':chords=[(0,3,7,10),(8,12,15,19),(3,7,10,14),(5,8,12,15)]
    def add(start,samples,volume,pan=.5):
        a=round(start*beat)
        end=min(a+len(samples),len(result))
        result[a:end]+=samples[:end-a,None]*volume*np.sqrt([1-pan,pan])
    def hz(n):return 440*2**((root+n-69)/12)
    for bar in range(8):
        chord=chords[bar%4]
        for j,n in enumerate(chord):
            add(bar*4,soft.generate_constant_wave(hz(n),beat*4/rate),.15,.22+.17*j)
        add(bar*4,soft.generate_constant_wave(hz(chord[0]-12),beat*3.8/rate),.32)
        for k in ([0,1.5,3] if mood!='Эрч хүч' else [0,.5,1.5,2,2.5,3.5]):
            n=rng.choice(chord)+12
            tone=bell.generate_constant_wave(hz(n),beat*1.26/rate)
            add(bar*4+k,tone,.24,.35+.3*rng.random())
            if bar<7:add(bar*4+k+.75,tone,.055,.75)
        if mood in ('Эрч хүч','Урам зориг'):
            t=np.arange(rate//4)/rate
            kick=np.sin(2*np.pi*(53*t+1.9*(1-np.exp(-42*t))))*np.exp(-17*t)
            for j in range(0,4,1 if mood=='Эрч хүч' else 2):add(bar*4+j,kick,.5)
    result[-2400:]*=np.linspace(1,0,2400)[:,None]
    with wave.open(str(path),'wb') as file:
        file.setparams((2,2,rate,0,'NONE',''))
        file.writeframes((result/max(.01,np.abs(result).max())*28500).astype('<i2').tobytes())

def import_lines(path):
    import pysubs2
    subs=pysubs2.load(str(path),encoding='utf-8-sig')
    return '\n'.join(' '.join(s.plaintext.split()) for s in sorted(subs,key=lambda e:e.start)
                     if not s.is_comment and s.plaintext.strip())

def write_script(idea,model):
    if not re.fullmatch(r'[a-zA-Z0-9_./:-]{1,96}',model):raise ValueError('Загварын нэр буруу байна.')
    con=http.client.HTTPConnection('127.0.0.1',11434,timeout=180)
    try:
        body=dict(model=model,think=False,stream=False,messages=[
            dict(role='system',content='Write a concise voiceover script in the language of the user. 5-8 short sentences, one per line, no headings or directions. Keep supplied names, prices and dates exact. Do not invent claims, figures, prices or contact information.'),
            dict(role='user',content=idea)])
        con.request('POST','/api/chat',json.dumps(body).encode(),{'Content-Type':'application/json'})
        resp=con.getresponse()
        if resp.status!=200:raise ValueError('Ollama загварын нэрийг шалгана уу.')
        return json.loads(resp.read(200000))['message']['content'].strip()
    finally:con.close()
