import brain
import stt
import ear
import mouth
from sys import exit as end


class Olivia:
    def __init__(self):
        self._brain = brain.Brain()
        self._stt = stt.speech_to_text()
        self._ear = ear.Ear()
        self._mouth = mouth.Mouth()

    def start_rolling(self):
        self._brain.init_model("gemma4:e4b", "helpful assistant")
        try:
            res = self._brain.process_batch("Tell me if you're online in less than 10 words.")
            self._mouth.speak(res)

            while True:
                print("\nlistening...         ", end="\r")
                audio = self._ear.listen()

                print("transcribing...         ", end="\r")
                prompt = self._stt.transcribe_audio(audio)
                # prompt = input("\n>>> ")
                
                print(f"You said: \"{prompt}\"")

                print("thinking...           ", end="\r")
                res = self._brain.process_batch(prompt)

                print("Assistant_4: ", end="")
                print(res)

                self._mouth.speak(res)
                print()

        except KeyboardInterrupt:
            print("\nExiting...            ")
            end()