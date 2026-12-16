import os
import json
import threading
import time
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import imageio_ffmpeg
import subprocess

class SpeechRecognition:
    def __init__(self, vosk_path: str = None, device: int = 1, sample_rate: int = 16000):
        if vosk_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            vosk_path = os.path.join(base_dir, "vosk_pl")

        if not os.path.exists(vosk_path):
            raise FileNotFoundError(f"Nie znaleziono modelu vosk w: {vosk_path}")

        self.buffer = ""
        self.commands = []
        self.numbers = {"jeden","dwa","trzy","cztery","pięć","sześć","siedem"}
        self.suit = {"trefl","karo","kier","pik","bez atu"}
        self.words_filter = [f"{l} {k}" for l in self.numbers for k in self.suit] + ["pas","kontra","re kontra","[unk]"]
        dict_json = json.dumps(self.words_filter, ensure_ascii=False)

        self.model = Model(vosk_path)
        self.sample_rate = sample_rate
        self.device = device
        self.recognizer = KaldiRecognizer(self.model, self.sample_rate,dict_json)
        self.thread = None
        self.is_running = False

    def get_command(self):
        if self.commands:
            return self.commands.pop(0)
        return None

    def parse_commend(self, text: str):
        text = text.replace("re kontra", "rekontra")
        if self.buffer:
            text = f"{self.buffer} {text}"
            self.buffer = ""
        if text in self.numbers:
            self.buffer = text
            return
        parts = text.split(maxsplit=1)
        if text in {"pas","kontra","rekontra"}:
            self.commands.append(text)
        elif len(parts) == 2 and parts[0] in self.numbers and parts[1] in self.suit:
            self.commands.append(text)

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
                            self.parse_commend(text)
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

    def process_video(self, video_path: str):
        cmd = ["ffmpeg", "-i", video_path, "-f", "s16le", "-acodec", "pcm_s16le",
               "-ar", str(self.sample_rate), "-ac", "1", "-loglevel", "quiet", "-"]

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

        cmd = [
            ffmpeg_exe,
            '-i', video_path,
            '-f', 's16le',
            '-acodec', 'pcm_s16le',
            '-ar', '16000',
            '-ac', '1',
            '-loglevel', 'quiet',
            '-'
        ]
        audio_bytes = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
        for i in range(0, len(audio_bytes), 4000):
            if self.recognizer.AcceptWaveform(audio_bytes[i:i + 4000]):
                text = json.loads(self.recognizer.Result()).get("text", "").replace("[unk]", "").strip()
                if text:
                    self.parse_commend(text)

if __name__ == "__main__":
    audio = SpeechRecognition()
    audio.start()
    print(audio.is_running)
    end = time.time() + 10
    while time.time() < end:
        commend = audio.get_command()
        if commend:
            print(commend)
    time.sleep(0.1)
    audio.stop()
    print(audio.is_running)
