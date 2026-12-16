from VideoProcessing.VideoProcessing import VideoProcessing
from GameLogic.GameLogic import GameLogic
from SpeechRecognition.SpeechRecognition import SpeechRecognition
import cv2

if __name__ == "__main__":
    video_path = "Videos/gra3 blad.mp4"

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

    while True:
        res, frame = cap.read()
        if not res:
            break

        if game_logic.game_phase == "LICYTACJA":
            command = speech_recognition.get_command()
            if command:
                print(f"Odzywka ({game_logic.current_player}): {command}")
                game_logic.process_auction(command)
                if game_logic.auction_mistakes:
                    print("Błąd licytacji:", game_logic.auction_mistakes[-1])

        elif game_logic.game_phase == "ROZGRYWKA":
            if frame_counter == 3:
                frame_counter = 0
                cards, _, _ = video_processing.detect_cards(frame)
                game_logic.process_the_play(cards)

                print(f"Tura: {game_logic.current_player} | Wykryto: {cards}")
                if game_logic.game_mistakes:
                    print("Błędy rozgrywki:", game_logic.game_mistakes)
            else:
                frame_counter += 1

        elif game_logic.game_phase == "KONIEC":
            print("Koniec gry!")
            break

        cv2.imshow("BridgeEngine", cv2.resize(frame, (1280, 720)))
        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()