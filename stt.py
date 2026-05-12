from faster_whisper import WhisperModel
from numpy import array

model = WhisperModel("./models/stt models/medium-en", device="cuda")

def transcribe_audio(audio_buffer:array):
    segments, info = model.transcribe(audio_buffer, 
                                       beam_size=5, 
                                       vad_filter=True, 
                                       temperature=0.0,
                                       vad_parameters=dict(speech_pad_ms=300),
                                       word_timestamps=False)
    
    text = ""
    for segment in segments:
        text += segment.text + " "
    return text