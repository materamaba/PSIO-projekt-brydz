import cv2
import numpy as np

RANKS = ["A", "K", "Q", "J", "T", "9", "8", "7", "6", "5", "4", "3", "2"]
SUITS = ["S", "H", "D", "C"]
ALL_CARDS = [rank + suit for suit in SUITS for rank in RANKS]
class VideoProcessing:
    def __init__(self):
        self.patterns = self._init_patterns()

    def _init_patterns(self):
        patterns = {}

        for card in ALL_CARDS:
            img = cv2.imread(f"all_patterns/{card}.png", cv2.IMREAD_GRAYSCALE)
            patterns[card] = img

        return patterns


#Kod poza klasa

video_processing = VideoProcessing()


