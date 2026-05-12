from numpy import frombuffer, int16
import sounddevice as sd
from piper.voice import PiperVoice

model = "./models/en_GB-cori-high/en_GB-cori-high.onnx"
voice = PiperVoice.load(model_path=model,use_cuda=True)

stream = sd.OutputStream(
    samplerate=int(voice.config.sample_rate), # more sample rate = faster audio output
    channels=1,
    dtype=int16
)

stream.start()

def speak(text:str):
    for chunk in voice.synthesize(text):
        audio_data = frombuffer(chunk.audio_int16_bytes, dtype=int16)
        stream.write(audio_data)

def clean():
    stream.stop()
    stream.close()