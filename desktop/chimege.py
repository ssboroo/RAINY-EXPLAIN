"""Opt-in online synthesis. Credentials never enter project data."""
import os
import http.client
import ssl

VOICES=[f'{gender}{n}v2' for gender,count in [('FEMALE',5),('MALE',4)] for n in range(1,count+1)]

def speak(text, voice, dest):
    token=os.getenv('CHIMEGE_TOKEN','').strip()
    if not token:
        raise ValueError('Чимэгэ ашиглахын тулд CHIMEGE_TOKEN тохируулаад программаа дахин нээнэ үү.')
    if voice not in VOICES:
        raise ValueError('Чимэгэ хоолой буруу байна.')
    conn=http.client.HTTPSConnection('api.chimege.com',timeout=50,context=ssl.create_default_context())
    try:
        conn.request('POST','/v1.2/synthesize',text.encode('utf-8'),
                     {'Token':token,'voice-id':voice,'Content-Type':'text/plain; charset=utf-8'})
        response=conn.getresponse()
        if response.status!=200:
            raise RuntimeError(f'Чимэгэ HTTP {response.status}. Эрх, үлдэгдэл болон холболтоо шалгана уу.')
        audio=response.read(16000001)
        if len(audio)>16000000 or audio[:4]!=b'RIFF' or audio[8:12]!=b'WAVE':
            raise RuntimeError('Чимэгэ WAV дуу буцаасангүй.')
        dest.write_bytes(audio)
    except (OSError,http.client.HTTPException,ValueError) as exc:
        raise RuntimeError('Чимэгэ холболт эсвэл токеноо шалгана уу.') from None
    finally:
        conn.close()
