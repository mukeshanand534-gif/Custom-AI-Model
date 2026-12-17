import pyttsx3

engine = pyttsx3.init()

voices = engine.getProperty("voices")

# Select the second installed voice
engine.setProperty("voice", voices[0].id)

# Adjust speaking speed
engine.setProperty("rate", 165)

# Adjust volume
engine.setProperty("volume", 1.0)

engine.say("Hello sir. JARVIS is ready and waiting for your command.")
engine.runAndWait()