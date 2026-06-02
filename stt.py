from faster_whisper import WhisperModel
from numpy import array

class speech_to_text:
    def __init__(self):
        self._model = WhisperModel("./models/stt models/large-v3-distil", device="cuda")

        # had to add this line after shifting from medium model to the large v3
        # because v2 models take 80 row matrix and v3 works with 128 row matrix
        # and due to some compatability issues in the libraries (faster whisper and ctranslate2)
        # we have to force feed it a 128 grid 
        self._model.feature_extractor.mel_filters = self._model.feature_extractor.get_mel_filters(
            self._model.feature_extractor.sampling_rate, 
            self._model.feature_extractor.n_fft, 
            n_mels=128
        ).astype("float32")
        self._beam_size = 5
        self._vad_filter = True
        self._vad_parameters = dict(speech_pad_ms=300)
        self._temperature = 0
        self._word_timestamps = False

    def transcribe_audio(self, audio_buffer:array):
        try:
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
        except Exception as e:
            print(f"[ERROR]: {e}")