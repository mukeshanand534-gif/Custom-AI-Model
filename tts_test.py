
import pyttsx3

engine = pyttsx3.init()
voices = engine.getProperty("voices")

engine.setProperty("voice", voices[1].id)
engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)

print("Testing JARVIS audio...")
engine.say("Hello sir. Can you hear me clearly?")
engine.runAndWait()

print("Audio test finished.")
