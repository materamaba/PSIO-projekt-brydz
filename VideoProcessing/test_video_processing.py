import unittest
import cv2
from VideoProcessing import VideoProcessing

FRAME_STEP = 5
REQUIRED_GOOD_FRAMES = 10


class MyTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vp = VideoProcessing()

    def check_image(self, path, expected):
        img = cv2.imread(path)
        self.assertIsNotNone(img, f"Nie wczytano pliku: {path}")
        result, cnt, t_crds = self.vp.detect_cards(img)
        self.assertEqual(result, expected)

    def test_img1(self):
        self.check_image("test_images/test_img1.jpg", {"N": ["JC"], "E": ["QC"], "S": ["KH"], "W": ["TD"]})

    def test_img2(self):
        self.check_image("test_images/test_img2.jpg", {"N": ["JH"], "E": ["TC"], "S": ["QH"], "W": ["AH"]})

    def test_img3(self):
        self.check_image("test_images/test_img3.jpg", {"N": ["KC"], "E": ["9H"], "S": ["8D"], "W": ["JD"]})

    #Biale tlo - nie musi dzialac
    # def test_img4(self):
    #     self.check_image("test_images/test_img4.jpg", {"N": ["7D"], "E": ["KC"], "S": ["JS"], "W": ["8D"]})

    def test_img5(self):
        self.check_image("test_images/test_img5.jpg", {"N": ["KD"], "E": ["5S"], "S": ["4C"], "W": ["4S"]})

    def test_img6(self):
        self.check_image("test_images/test_img6.jpg", {"N": ["8D"], "E": ["2S"], "S": ["4S"], "W": ["KD"]})

    def test_img7(self):
        self.check_image("test_images/test_img7.jpg", {"N": ["7D"], "E": ["KC"], "S": ["QD"], "W": ["JS"]})

    def test_img8(self):
        self.check_image("test_images/test_img8.jpg", {"N": ["8D"], "E": ["2S"], "S": ["4S"], "W": ["KD"]})


if __name__ == '__main__':
    unittest.main()