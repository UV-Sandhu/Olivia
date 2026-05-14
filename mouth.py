from numpy import frombuffer, int16
import sounddevice as sd
from piper.voice import PiperVoice


class Mouth:
    def __init__(self):
        self._model = "./models/en_GB-cori-high/en_GB-cori-high.onnx"
        self._voice = PiperVoice.load(model_path=self._model, use_cuda=True)
        self._stream = sd.OutputStream(
            samplerate=int(self._voice.config.sample_rate), # more sample rate = faster audio output
            channels=1,
            dtype=int16
        )
        self._stream.start()

    def speak(self, text:str):
        for chunk in self._voice.synthesize(text):
            audio_data = frombuffer(chunk.audio_int16_bytes, dtype=int16)
            self._stream.write(audio_data)

    def clean(self):
        self._stream.stop()
        self._stream.close()