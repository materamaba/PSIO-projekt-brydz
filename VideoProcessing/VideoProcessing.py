import cv2
import numpy as np
import matplotlib.pyplot as plt

RANKS = ["A", "K", "Q", "J", "T", "9", "8", "7", "6", "5", "4", "3", "2"]
SUITS = ["S", "H", "D", "C"]
ALL_CARDS = [rank + suit for suit in SUITS for rank in RANKS]

def display_rgb_img(img, tytul=None):
    plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    plt.xticks([])
    plt.yticks([])
    if tytul is not None:
        plt.title(tytul)
    plt.show()

def display_gray_img(img, tytul=None):
    plt.imshow(img, cmap="gray")
    plt.xticks([])
    plt.yticks([])
    if tytul is not None:
        plt.title(tytul)
    plt.show()

class VideoProcessing:
    def __init__(self):
        self.patterns = self._init_patterns()

    def _init_patterns(self):
        patterns = {}

        for card in ALL_CARDS:
            img = cv2.imread(f"all_patterns/{card}.png", cv2.IMREAD_GRAYSCALE)
            target_height = 64
            scale = target_height / img.shape[0]
            resized = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
            patterns[card] = resized

        return patterns

    def _order_four_corners(self, pts: np.ndarray):
        pts = np.asarray(pts, dtype=np.float32).reshape(4, 2)

        xy_sums = pts.sum(axis=1)
        yx_diffs = np.diff(pts, axis=1)

        top_left = pts[np.argmin(xy_sums)]
        bottom_right = pts[np.argmax(xy_sums)]
        top_right = pts[np.argmin(yx_diffs)]
        bottom_left = pts[np.argmax(yx_diffs)]

        w_est = 0.5 * (np.linalg.norm(top_right - top_left) + np.linalg.norm(bottom_right - bottom_left))
        h_est = 0.5 * (np.linalg.norm(bottom_left - top_left) + np.linalg.norm(bottom_right - top_right))

        if w_est > h_est:
            return np.array([top_right, bottom_right, bottom_left, top_left], dtype=np.float32)

        return np.array([top_left, top_right, bottom_right, bottom_left], dtype=np.float32)

    def _get_direction_NESW(self, center_x: float, center_y: float, img_w: int, img_h: int):
        dx = (center_x - img_w / 2.0) / (img_w / 2.0)
        dy = (center_y - img_h / 2.0) / (img_h / 2.0)

        if abs(dy) > abs(dx):
            return "N" if dy < 0 else "S"
        else:
            return "W" if dx < 0 else "E"

    def _debug_extract_cards(self, image: np.ndarray, card_out_w=200, card_out_h=300):
        img_h, img_w = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        display_gray_img(blur)

        block_size = 241

        thresholded_img = cv2.adaptiveThreshold(
            blur, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            block_size,
            -12
        )
        display_gray_img(thresholded_img)

        closed = cv2.morphologyEx(thresholded_img, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        display_gray_img(closed)
        opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=2)
        display_gray_img(opened)

        contours, _ = cv2.findContours(opened, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours_on_img = image.copy()
        cv2.drawContours(contours_on_img, contours, -1, (0, 255, 0), 3)
        display_rgb_img(contours_on_img)

        img_area = image.shape[0] * image.shape[1]
        min_area = 0.0048 * img_area
        max_area = 0.3 * img_area

        dest_pts = np.array([[0, 0], [card_out_w - 1, 0], [card_out_w - 1, card_out_h - 1], [0, card_out_h - 1]],
                            dtype=np.float32)

        warpped_cards = {"N": [], "E": [], "S": [], "W": []}
        for cntr in contours:
            if not (min_area < cv2.contourArea(cntr) < max_area):
                continue

            rect = cv2.minAreaRect(cntr)
            rect_width, rect_height = rect[1]
            if min(rect_width, rect_height) == 0 or not (
                    1.2 < max(rect_width, rect_height) / min(rect_width, rect_height) < 1.9):
                continue

            center_x, center_y = rect[0]
            direction = self._get_direction_NESW(center_x, center_y, img_w, img_h)

            src_pts = self._order_four_corners(cv2.boxPoints(rect))
            M = cv2.getPerspectiveTransform(src_pts, dest_pts)
            wrapped_card = cv2.warpPerspective(image, M, (card_out_w, card_out_h))
            warpped_cards.get(direction).append(wrapped_card)

        card_counter = 0
        for cards_list in warpped_cards.values():
            for card in cards_list:
                card_counter += 1

        print(f"Znaleziono {card_counter} kart.")

        for cards_list in warpped_cards.values():
            for card in cards_list:
                display_rgb_img(card)
    def extract_cards(self, image: np.ndarray, card_out_w=200, card_out_h=300):
        img_h, img_w = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        # display_gray_img(blur)

        block_size = 241

        thresholded_img = cv2.adaptiveThreshold(
            blur, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            block_size,
            -12
        )
        # display_gray_img(thresholded_img)

        closed = cv2.morphologyEx(thresholded_img, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        # display_gray_img(closed)
        opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=2)
        # display_gray_img(opened)

        contours, _ = cv2.findContours(opened, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        # contours_on_img = image.copy()
        # cv2.drawContours(contours_on_img, contours, -1, (0, 255, 0), 3)
        # display_rgb_img(contours_on_img)

        img_area = image.shape[0] * image.shape[1]
        min_area = 0.0048 * img_area
        max_area = 0.3 * img_area

        dest_pts = np.array([[0, 0], [card_out_w - 1, 0], [card_out_w - 1, card_out_h - 1], [0, card_out_h - 1]], dtype=np.float32)

        warpped_cards = {"N": [], "E": [], "S": [], "W": []}
        for cntr in contours:
            if not (min_area < cv2.contourArea(cntr) < max_area):
                continue

            rect = cv2.minAreaRect(cntr)
            rect_width, rect_height = rect[1]
            if min(rect_width, rect_height) == 0 or not (1.2 < max(rect_width, rect_height) / min(rect_width, rect_height) < 1.9):
                continue

            center_x, center_y = rect[0]
            direction = self._get_direction_NESW(center_x, center_y, img_w, img_h)

            src_pts = self._order_four_corners(cv2.boxPoints(rect))
            M = cv2.getPerspectiveTransform(src_pts, dest_pts)
            wrapped_card = cv2.warpPerspective(image, M, (card_out_w, card_out_h), flags=cv2.INTER_CUBIC)
            warpped_cards.get(direction).append(wrapped_card)

        return warpped_cards, contours

    def _prepare_card_for_matching(self, card_bgr: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(card_bgr, cv2.COLOR_BGR2GRAY)

        thresholded_card = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            15,
            10
        )
        # display_gray_img(thresholded_card)

        return thresholded_card

    def _get_best_match(self, card: np.ndarray):
        prepared_card = self._prepare_card_for_matching(card)
        h, w = prepared_card.shape

        top_left_corner = prepared_card[8:int(h * 0.32), 2:int(w * 0.2)]
        top_left_corner = cv2.dilate(top_left_corner, np.ones((2, 2), np.uint8))
        # display_gray_img(top_left_corner)

        best_card = None
        best_score = -1.0
        min_confidence = 0.45

        for card_name, pattern in self.patterns.items():
            if pattern is None:
                continue

            p_h, p_w = pattern.shape
            if top_left_corner.shape[0] < p_h or top_left_corner.shape[1] < p_w:
                continue

            res = cv2.matchTemplate(top_left_corner, pattern, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)

            if max_val > best_score:
                best_score = max_val
                best_card = card_name

        # print(best_score)

        if best_score >= min_confidence:
            return best_card
        else:
            return None

    def detect_cards(self, image: np.ndarray):
        transformed_cards, contours = self.extract_cards(image)
        detected_cards = {"N": [], "E": [], "S": [], "W": []}

        for direction, cards_list in transformed_cards.items():
            for card in cards_list:
                detected_card = self._get_best_match(card)
                if detected_card is None:
                    continue

                detected_cards.get(direction).append(detected_card)

        return detected_cards, contours, transformed_cards

# Kod poza klasa

# video_processing = VideoProcessing()
#
# test_img = cv2.imread("test_images/test_img1.jpg")

#----Test wyodrebniania kart----

# transformed_cards = video_processing.extract_cards(test_img)
#
# card_counter = 0
# for cards_list in transformed_cards.values():
#     for card in cards_list:
#         card_counter += 1
#
# print(f"Znaleziono {card_counter} kart.")
#
# for cards_list in transformed_cards.values():
#     for card in cards_list:
#         display_rgb_img(card)

#----Koniec testu wyodrebniania kart----

#----Test wykrywania kart----

# cards = video_processing.detect_cards(test_img)
#
# card_counter = 0
# for cards_list in cards.values():
#     for card in cards_list:
#         card_counter += 1
#
# print(f"Znaleziono {card_counter} kart.")
#
# print(cards)

#----Koniec testu wykrywania kart----

#----Test w czasie rzeczywistym----

if __name__ == "__main__":
    video_processing = VideoProcessing()

    # test_img = cv2.imread("test_images/test_img8.jpg")
    # video_processing._debug_extract_cards(test_img)

    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("Nie mozna otworzyc kamery.")
        exit()

    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    print(f"Rozdzielczosc kamery: {int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x"
          f"{int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}")

    frame_counter = 0
    contours = []
    transformed_cards = {"N": [], "E": [], "S": [], "W": []}

    while True:
        res, frame = cap.read()
        if not res:
            break

        if frame_counter == 30:
            frame_counter = 0

            cards, contours, transformed_cards = video_processing.detect_cards(frame)
            card_counter = 0
            for cards_list in cards.values():
                for card in cards_list:
                    card_counter += 1

            print(f"Znaleziono {card_counter} kart.")
            print(cards)
        else:
            frame_counter += 1

        contours_on_img = frame.copy()
        cv2.drawContours(contours_on_img, contours, -1, (0, 255, 0), 2)
        cv2.imshow("Oryginal with contours", contours_on_img)

        all_cards = [card for cards_list in transformed_cards.values() for card in cards_list]
        if all_cards:
            cv2.imshow("Wyciete karty", np.hstack(all_cards))

        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

#----Koniec testu w czasie rzeczywistym----
