import unittest
from narration import spoken
from movie import stamp
from scenes import main_scene

class Media(unittest.TestCase):
    def test_mongolian(self):
        self.assertEqual(spoken("60км/ц"),"цагт жаран километр")
        self.assertEqual(spoken("-5°С"),"хасах таван хэм")
        self.assertEqual(spoken("3.14"),"гурав бүхэл зууны арван дөрөв")
        self.assertEqual(spoken("4-р анги"),"дөрөвдүгээр анги")
        self.assertEqual(spoken("12/3=4"),"арван хоёр хуваах гурав тэнцүү дөрөв")
        self.assertEqual(spoken('1206 онд'),'нэг мянган хоёр зуун зургаан онд')
        self.assertEqual(spoken('7км'),'долоон километр')
        self.assertEqual(spoken('20%'),'хорин хувь')
        self.assertEqual(spoken('9−2=7'),'ес хасах хоёр тэнцүү долоо')
    def test_time(self):
        self.assertEqual(stamp(61.31),'00:01:01,310')
    def test_scenes(self):
        for line in ['4 + 5 = 9','apple — алим','1206 онд','Монгол орон']:
            self.assertEqual(main_scene('Тест',line,0,1)(.6,1).size,(1920,1080))
