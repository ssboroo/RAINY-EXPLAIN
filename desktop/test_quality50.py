import io, unittest
from PIL import Image
from workspace import normalize,fresh
from objects3d import preset
from creative_engine import timeline,canvas_frames
from director import motion_frames


class Quality(unittest.TestCase):
    def test_sizes(self):
        for size in ([3840,2160],[2160,3840],[1280,720],[720,1280]):
            doc=fresh('Тест',['Монгол хэл.'])
            doc['size']=size
            self.assertEqual(normalize(doc)['size'],size)

    def test_subjects(self):
        for text,key in [('Хиймэл дагуул гарагийг тойрно.','satellite'),('Нарны хавтан','solar'),
                         ('Ой мод','forest'),('Салхины хүч','wind'),('Санчир гараг','saturn')]:
            self.assertEqual(preset(text),key)

    def test_frames(self):
        lines=['Нарны хавтан цахилгаан үйлдвэрлэнэ.','Ой мод нүүрсхүчлийн хийг шингээнэ.']
        with motion_frames('Байгаль',lines,[30,30],2,{},(360,640),6,None,True) as frame:
            for i in (0,18,30,48):
                with Image.open(io.BytesIO(frame(i))) as im:
                    self.assertEqual(im.format,'PNG')
                    self.assertEqual(im.size,(360,640))
                    if i%30:
                        low,high=im.convert('L').getextrema()
                        self.assertGreater(high-low,130)
        with canvas_frames(timeline('Тоо',['Өсөлт 25%'],size=(640,360))) as frame:
            self.assertEqual(frame(21)[:8],b'\x89PNG\r\n\x1a\n')

    def test_motion_icons_and_metric(self):
        m=timeline('Нар',['Нарны хүч.','Өсөлт 20%.'],lengths=[12,12],size=(640,360))
        with canvas_frames(m,motion=True) as frame:
            first=frame(0)
            for i in range(1,24):last=frame(i)
            self.assertNotEqual(first,last)
            self.assertEqual(Image.open(io.BytesIO(last)).size,(640,360))
