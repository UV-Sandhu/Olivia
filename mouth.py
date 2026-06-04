from numpy import frombuffer, int16
import sounddevice as sd
from piper.voice import PiperVoice
import states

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
            # if user starts speaking while olivia is speaking, olivia shuts up midway.
            if states.user_is_speaking:
                self._stream.abort()

            audio_data = frombuffer(chunk.audio_int16_bytes, dtype=int16)

            # dividing the chunk into smaller parts to make the cutoff feel more instant
            for i in range(0, len(audio_data), 1024):
                audio = audio_data[i:i+1024]
                if states.user_is_speaking:
                    self._stream.abort()
                    return
                try:
                    self._stream.write(audio)
                except sd.PortAudioError:
                    print("[PortAudioError] reinitializing output stream....")
                    # reinitializing the stream if the original stream is not accessible.
                    self._stream.abort()
                    self._stream = sd.OutputStream(
                        samplerate=int(self._voice.config.sample_rate), # more sample rate = faster audio output
                        channels=1,
                        dtype=int16
                    )
                    self._stream.start()

    def stop(self):
        self._stream.stop()
        self._stream.close()