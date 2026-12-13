import os
import json
import threading
import time
import sounddevice as sd
from vosk import Model, KaldiRecognizer

class SpeechRecognition:
    def __init__(self, vosk_path: str = "vosk_pl", device: int = 2, sample_rate: int = 16000):
        if not os.path.exists(vosk_path):
            raise FileNotFoundError(f"Nie znaleziono modelu vosk")
        self.words_filter = ["jeden","dwa","trzy","cztery","pięć","sześć","siedem","trefl","karo","kier","pik","bez atu","pas","kontra","rekontra","[unk]"]
        dict_json = json.dumps(self.words_filter, ensure_ascii=False)

        self.model = Model(vosk_path)
        self.sample_rate = sample_rate
        self.device = device
        self.recognizer = KaldiRecognizer(self.model, self.sample_rate,dict_json)
        self.thread = None
        self.is_running = False

    def listen(self):
        stream = sd.RawInputStream(device=self.device,samplerate=self.sample_rate,channels=1,dtype='int16')
        stream.start()
        print("Listening...")
        try:
            while self.is_running:
                data = stream.read(4000)[0]
                if self.recognizer.AcceptWaveform(bytes(data)):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text","")
                    if text and text != "[unk]":
                        text = text.replace("[unk]","").strip()
                        if text:
                            print(text)
        finally:
            stream.stop()
            stream.close()

    def start(self):
        if not self.is_running:
            self.is_running = True
            self.thread = threading.Thread(target=self.listen, daemon=True)
            self.thread.start()

    def stop(self):
        if self.is_running:
            self.is_running = False
            if self.thread:
                self.thread.join()

if __name__ == "__main__":
    audio = SpeechRecognition()
    audio.start()
    print(audio.is_running)
    time.sleep(10)
    audio.stop()
    print(audio.is_running)
