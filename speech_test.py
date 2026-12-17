from faster_whisper import WhisperModel
import sounddevice as sd

SAMPLE_RATE = 16000
DURATION = 6
DEVICE = 1

print("Loading JARVIS speech recognition...")
model = WhisperModel("small", device="cpu", compute_type="int8")

print("Speak in English or Tamil for 6 seconds!")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=DEVICE
)

sd.wait()

print("Understanding your voice...")

segments, info = model.transcribe(
    audio.flatten(),
    language=None,
    beam_size=1
)

print("\nJARVIS understood:")
for segment in segments:
    print(segment.text)

print("\nDetected language:", info.language)