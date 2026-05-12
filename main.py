import brain
import stt
import ear
import mouth
from sys import exit as end

def main():
    try:
        res = brain.process_batch("Greet the user in less than 10 words")
        mouth.speak(res)
        while True:
            print("\nlistening...         ", end="\r")
            audio = ear.listen()

            print("transcribing...         ", end="\r")
            prompt = stt.transcribe_audio(audio)
            # prompt = input("\n>>> ")
            
            print(f"You said: \"{prompt}\"")

            print("thinking...           ", end="\r")
            res = brain.process_batch(prompt)

            print("Assistant_4: ", end="")
            print(res)

            mouth.speak(res)
            print()

    except KeyboardInterrupt:
        print("\nExiting...            ")
        end()

main()