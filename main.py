import brain
import stt
import ear
import mouth
import states
from sys import exit as end
import time


class Olivia:
    def __init__(self):
        self._brain = brain.Brain()
        print("Brain initialized.")
        self._stt = stt.speech_to_text()
        print("STT initialized.")
        self._mouth = mouth.Mouth()
        print("Mouth initialized.")

    def start_rolling(self):
        self._brain.init_model("gemma4:e4b", "bad")
        try:
            res = self._brain.process_batch("Hello!!")
            self._mouth.speak(res)

            while True:
                states.is_listening = True

                # Waits until olivia is listening
                while states.is_listening:
                    time.sleep(0.15)

                print("transcribing...         ", end="\r")
                prompt = self._stt.transcribe_audio(states.audio_input_arr)
                # prompt = input("\n>>> ")
                
                print(f"You said: \"{prompt}\"")

                print("thinking...           ", end="\r")
                res = self._brain.process_batch(prompt)

                print("Assistant_4: ", end="")
                print(res)
                
                # makes the flag true so user can cutoff olivia while speaking
                states.is_listening = True
                self._mouth.speak(res)
                print()

        except KeyboardInterrupt:
            print("\nExiting...            ")
            self._mouth.stop()
            end()