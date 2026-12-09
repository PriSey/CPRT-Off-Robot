
import json
import queue
import sys
import sounddevice as sd
import numpy as np
from vosk import Model, KaldiRecognizer

rate = 16000
BLOCKSIZE = 2000
min_confidence = 0.85
GAIN = 1.5

model = Model(lang = "en-us")

allowed_commands = ["follow", "stay", "give", "come", "fetch"]
recognizer = KaldiRecognizer(model, rate)
recognizer.SetWords(True)

audio_queue = queue.Queue()

def audio_callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    audio = np.frombuffer(indata, dtype=np.int16).astype(np.float32)
    audio = np.clip(audio * GAIN, -32768, 32767).astype(np.int16)
    audio_queue.put(audio.tobytes())

def work_commands(spoken):
    if spoken == "follow":
        print("Executing command: follow")
        
    elif spoken == "stay":
        print("Executing command: stay")
        
    elif spoken == "give":
        print("Executing command: give")
        
    elif spoken == "come":
        print("Executing command: come")
   
    elif spoken == "fetch":
        print("Executing command: fetch")


with sd.RawInputStream(
    samplerate=rate,
    blocksize=BLOCKSIZE,
    dtype="int16",
    channels=1,
    callback=audio_callback
):
    print("Listening for commands...")
    
    try:
        while True:
            data = audio_queue.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                spoken = result.get("result", [])
                    
                for word_info in spoken:
                    word = word_info.get("word", "")
                    conf = word_info.get("conf", 0.0)
                        
                    if word in allowed_commands and conf >= min_confidence:
                        work_commands(word)
                    

    except KeyboardInterrupt:
        print("Stopped listening")