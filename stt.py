from faster_whisper import WhisperModel
from numpy import array

class speech_to_text:
    def __init__(self):
        self._model = WhisperModel("./models/stt models/medium-en", device="cuda")
        self._beam_size = 5
        self._vad_filter = True
        self._vad_parameters = dict(speech_pad_ms=300)
        self._temperature = 0
        self._word_timestamps = False

    def transcribe_audio(self, audio_buffer:array):
        segments, info = self._model.transcribe(audio_buffer, 
                                        beam_size=self._beam_size, 
                                        vad_filter=self._vad_filter, 
                                        temperature=self._temperature,
                                        vad_parameters=self._vad_parameters,
                                        word_timestamps=self._word_timestamps)
        text = ""
        for segment in segments:
            text += segment.text + " "
        return text