import json,struct
import object_ai as ai
import vector_art
from world import scene3d

def verify_objects():
    prompts='улаан пуужин|жижиг робот|хуучны камер|талын монгол гэр|өндөр байшин|шинэ жилийн бэлэг|аягатай кофе|гацуур мод|цэнхэр машин|гар утас|гэрэлт цамхаг|улаан мөөг|ягаан сүрчиг|чанга яригч|амттай бялуу|сансрын таваг'
    english='rocket|robot|camera|yurt|house|gift|coffee|pine tree|car|phone|lighthouse|mushroom|perfume|speaker|cake|flying saucer'
    for examples in (prompts,english):
        for name,text in zip(ai.LABELS,examples.split('|'),strict=True):
            label,spec=ai.generate(text)
            assert label==name,(label,name,text)
            svg=ai.svg(spec)
            assert vector_art.animation(svg,(200,200),4)(.5).getbbox()
            file=ai.glb(spec)
            magic,version,size,n=struct.unpack('<4sIII',file[:16])
            assert (magic,version,size)==(b'glTF',2,len(file))
            doc=json.loads(file[20:20+n])
            assert len(doc['nodes'])==len(spec['parts'])
            assert doc['buffers'][0]['byteLength']==len(file)-28-n
    draw=scene3d('Object',['робот'],0,(384,216),ai.generate('робот')[1])
    assert draw(0).tobytes()!=draw(.8).tobytes()
if __name__=='__main__':verify_objects()
