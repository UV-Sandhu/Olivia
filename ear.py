import pvrecorder
from numpy import array, int16, float32
import threading
import states
import time

class Ear:
    def __init__(self):
        self._volume_threshold = 800
        self._frame_length = 2048
        self._recorder = pvrecorder.PvRecorder(device_index=-1, frame_length=self._frame_length)
        self._recorder.start()
        self._MAX_FRAME_HISTORY = 24000 // self._frame_length # frames (in terms of iterations) to be tracked before any voice activity

    def record_audio(self, audioBuffer:list):
        quiet_frames = 0
        try:
            while True:
                frame = self._recorder.read()
                audioBuffer.extend(frame)
                volume = sum(abs(val) for val in frame) / self._frame_length

                # if the volume falls below the threshold we add to the quiet_frames counter
                # and when the counter is consecutively hit for a certain duration, we stop the recording.
                if volume < self._volume_threshold:
                    quiet_frames += 1

                    # Don't clear these comments below, they may seem silly but i may need these calulations in future, i'm not sure but just in case if i do.
                    # according to my calculations (which tbh could be wrong)
                    # 63 (to be exact 62.5) frames are equal to 2 seconds of audio
                    # formula => (frame_length / sample_rate) = time in seconds
                    # 512 / 16000 = 0.032 seconds per frame
                    # 2048 / 16000 = 0.128 seconds per frame
                    # ? / 16000 = 2 seconds => ? = 2 * 16000 = 32000 samples
                    # ...
                    # NO SHIT... i just realized that if the sample rate is 16KHz
                    # then there are 16000 samples in 1 sec...
                    # then just do 2 * 16000... i'm an idiot.
                    # 32000 / 512 (frame length) = 62.5 frames
                    # which gets me to 63 frames (approx.)
                    if quiet_frames > 12: # adjustted to 1.5 seconds (not 2)
                        if len(audioBuffer) > 8000:
                            # removing just 0.5 second and keeping the 1 second so we don't cut off any word.
                            return audioBuffer[:-8000]
                        else:
                            return audioBuffer
                    continue

                quiet_frames = 0
                
        except KeyboardInterrupt:
            self._recorder.stop()
            self._recorder.delete()

    # keeps reading the microphone until a voice is detected
    # and then calls the record_audio function to start recording
    # after it's recorded the function returns the audio buffer
    def listen(self):
        try:
            # keeping the last 3 frames in memory so we don't lose anything
            temp_frames = []
            frame_counter = 0
            while True:
                if states.is_listening:
                    audioBuffer = None
                    states.audio_input_arr = None
                    frame = self._recorder.read()
                    frame_counter += 1
                    volume = sum(abs(val) for val in frame) / self._frame_length

                    temp_frames.extend(frame)
                    if frame_counter > self._MAX_FRAME_HISTORY:
                        # deleting the oldest frame 
                        del temp_frames[:self._frame_length]
                        frame_counter = self._MAX_FRAME_HISTORY

                    # if volume exceeds the threshold then start recording into audio_buffer
                    if volume > self._volume_threshold:
                        states.user_is_speaking = True
                        # we pass the old frames also because we don't want to miss that part of the audio
                        audioBuffer = self.record_audio(temp_frames)
                        audioBuffer = array(audioBuffer, dtype=int16)
                        audioBuffer = audioBuffer.astype(float32) / 32768.0
                        states.audio_input_arr = audioBuffer
                        states.is_listening = False
                        states.user_is_speaking = False
                        temp_frames = []
                        frame_counter = 0
                        continue
                    
                else:
                    time.sleep(0.1)
                
        except KeyboardInterrupt:
            self._recorder.stop()
            self._recorder.delete()


ear = Ear()
listen_thread = threading.Thread(target=ear.listen, daemon=True)
listen_thread.start()
print("Listening Thread started.")