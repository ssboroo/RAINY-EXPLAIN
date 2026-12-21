import unittest,io
from PIL import Image,ImageDraw,ImageFont
from scan import read_pdf
from lessons import generate

class Scan(unittest.TestCase):
    def test_mongolian(self):
        im=Image.new('RGB',(1800,900),'white')
        draw=ImageDraw.Draw(im)
        for i,s in enumerate(['Монголын эзэнт гүрэн 1206 онд байгуулагдсан.', 'Чингис хаан Монголын түүхэнд чухал байр суурь эзэлдэг.', 'Монголын нийслэл Улаанбаатар хот юм.']):
            draw.text((60,100+160*i),s,'black',ImageFont.truetype('DejaVuSans.ttf',48))
        buf=io.BytesIO()
        im.save(buf,format='PDF')
        text=read_pdf(buf.getvalue())
        print(text)
        self.assertIn('Монголын',text)
        self.assertIn('1206',text)
        self.assertGreaterEqual(len(generate(text,2)),3)
