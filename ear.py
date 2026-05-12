import pvrecorder
from numpy import array, int16, float32


volume_threshold = 1000
frame_length = 512

recorder = pvrecorder.PvRecorder(device_index=-1, frame_length=frame_length)
recorder.start()

MAX_FRAME_HISTORY = 24000 // frame_length # frames (in terms of iterations) to be tracked before any voice activity


def record_audio(audioBuffer:list):
    quiet_frames = 0
    try:
        while True:
            frame = recorder.read()
            audioBuffer.extend(frame)
            volume = sum(abs(val) for val in frame) / frame_length

            # if the volume falls below the threshold we add to the quiet_frames counter
            # and when the counter is consecutively hit for a certain duration, we stop the recording.
            if volume < volume_threshold:
                quiet_frames += 1

                # Don't clear these comments below, they may seem silly but i may need these calulations in future, i'm not sure but just in case if i do.
                # according to my calculations (which tbh could be wrong)
                # 63 (to be exact 62.5) frames are equal to 2 seconds of audio
                # formula => (frame_length / sample_rate) = time in seconds
                # 512 / 16000 = 0.032 seconds per frame
                # ? / 16000 = 2 seconds => ? = 2 * 16000 = 32000 samples
                # ...
                # NO SHIT... i just realized that if the sample rate is 16KHz
                # then there are 16000 samples in 1 sec...
                # then just do 2 * 16000... i'm an idiot.
                # 32000 / 512 (frame length) = 62.5 frames
                # which gets me to 63 frames (approx.)
                if quiet_frames > 47: # adjustted to 1.5 seconds (not 2)
                    if len(audioBuffer) > 8000:
                        # removing just 0.5 second and keeping the 1 second so we don't cut off any word.
                        return audioBuffer[:-8000]
                    else:
                        return audioBuffer
                continue

            quiet_frames = 0
            
    except KeyboardInterrupt:
        recorder.stop()
        recorder.delete()

# keeps reading the microphone until a voice is detected
# and then calls the record_audio function to start recording
# after it's recorded the function returns the audio buffer
def listen():
    try:
        # keeping the last 3 frames in memory so we don't lose anything
        temp_frames = []
        frame_counter = 0
        while True:
            frame = recorder.read()
            frame_counter += 1
            volume = sum(abs(val) for val in frame) / frame_length

            temp_frames.extend(frame)
            if frame_counter > MAX_FRAME_HISTORY:
                # deleting the oldest frame 
                del temp_frames[:frame_length]
                frame_counter = MAX_FRAME_HISTORY

            # if volume exceeds the threshold then start recording into audio_buffer
            if volume > volume_threshold:
                # we pass the first frame also because we don't want to miss that part of the audio
                audioBuffer = record_audio(temp_frames)
                audioBuffer = array(audioBuffer, dtype=int16)
                audioBuffer = audioBuffer.astype(float32) / 32768.0
                return audioBuffer
            
    except KeyboardInterrupt:
        recorder.stop()
        recorder.delete()

# if __name__ == "__main__":
#     buffer = listen()
#     print(buffer)
#     print("Audio buffer length:", len(buffer))