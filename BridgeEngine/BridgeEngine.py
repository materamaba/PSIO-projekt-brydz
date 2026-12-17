from VideoProcessing.VideoProcessing import VideoProcessing
from GameLogic.GameLogic import GameLogic
from SpeechRecognition.SpeechRecognition import SpeechRecognition
import cv2

def draw_player_highlight(frame, current_player: str, has_error: bool = False):
    if current_player not in ("N", "E", "S", "W"):
        return frame

    h, w, _ = frame.shape
    thickness = 25
    color = (0, 0, 255) if has_error else (0, 255, 0)

    if current_player == "N":
        cv2.rectangle(frame, (0, 0), (w, thickness), color, -1)
        text_pos = (w // 2 - 40, thickness + 45)
    elif current_player == "S":
        cv2.rectangle(frame, (0, h - thickness), (w, h), color, -1)
        text_pos = (w // 2 - 40, h - thickness - 20)
    elif current_player == "W":
        cv2.rectangle(frame, (0, 0), (thickness, h), color, -1)
        text_pos = (thickness + 20, h // 2)
    elif current_player == "E":
        cv2.rectangle(frame, (w - thickness, 0), (w, h), color, -1)
        text_pos = (w - thickness - 120, h // 2)

    cv2.putText(
        frame,
        f"TURA: {current_player}",
        text_pos,
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        color,
        3,
        cv2.LINE_AA
    )
    return frame


if __name__ == "__main__":
    video_path = "Videos/gra 1.mp4"

    video_processing = VideoProcessing()
    game_logic = GameLogic(dealer="N")
    speech_recognition = SpeechRecognition()

    if isinstance(video_path, int):
        speech_recognition.start()
    else:
        speech_recognition.process_video(video_path)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Nie mozna otworzyc kamery.")
        exit()

    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

    frame_counter = 0
    last_auction_error_count = 0
    last_game_error_count = 0
    last_tricks_count = 0
    last_player = None
    highlight_error = False

    while True:
        res, frame = cap.read()
        if not res:
            break

        if game_logic.game_phase == "LICYTACJA":
            command = speech_recognition.get_command()
            if command:
                print(f"Odzywka ({game_logic.current_player}): {command}")
                game_logic.process_auction(command)
                if len(game_logic.auction_mistakes) > last_auction_error_count:
                    print("Błąd licytacji:", game_logic.auction_mistakes[-1])
                    last_auction_error_count = len(game_logic.auction_mistakes)
                    highlight_error = True
                else:
                    highlight_error = False

        elif game_logic.game_phase == "ROZGRYWKA":
            if frame_counter == 3:
                frame_counter = 0
                cards, _, _ = video_processing.detect_cards(frame)
                game_logic.process_the_play(cards)
                total_tricks = game_logic.declaring_side_tricks + game_logic.defending_side_tricks
                if total_tricks > last_tricks_count:
                    print(f"--- Lewę nr {total_tricks} wygrał: {game_logic.current_player} (Rozgrywający: {game_logic.declaring_side_tricks} | Obrońcy: {game_logic.defending_side_tricks}) ---")
                    last_tricks_count = total_tricks
                    last_player = None

                current_player = game_logic.current_player
                if current_player != last_player:
                    print(f"Tura: {game_logic.current_player} | Wykryto: {cards}")
                    last_player = current_player
                    highlight_error = False

                if len(game_logic.game_mistakes) > last_game_error_count:
                    for i in range(len(game_logic.game_mistakes) - last_game_error_count):
                        print("Błąd rozgrywki:", list(game_logic.game_mistakes)[last_game_error_count])

                    print(f"Tura: {game_logic.current_player} | Wykryto: {cards}")
                    last_game_error_count = len(game_logic.game_mistakes)
                    highlight_error = True
            else:
                frame_counter += 1

        elif game_logic.game_phase == "KONIEC":
            print("Koniec gry!")
            break

        if game_logic.game_phase in ("LICYTACJA", "ROZGRYWKA"):
            frame = draw_player_highlight(frame, game_logic.current_player, highlight_error)

        cv2.imshow("BridgeEngine", cv2.resize(frame, (1280, 720)))
        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()