
import pyttsx3
import time

def speak(text):
    engine = pyttsx3.init(driverName="sapi5")

    voices = engine.getProperty("voices")
    engine.setProperty("voice", voices[1].id)
    engine.setProperty("rate", 165)
    engine.setProperty("volume", 1.0)

    engine.say(text)
    engine.runAndWait()
    engine.stop()

    del engine
    time.sleep(1)

print("First test...")
speak("Hello sir. This is the first voice test.")

print("Second test...")
speak("Hello again sir. This is the second voice test.")

print("Third test...")
speak("JARVIS is ready for your commands.")
