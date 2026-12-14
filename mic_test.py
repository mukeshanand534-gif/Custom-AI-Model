import sounddevice as sd
import numpy as np

DEVICE = 1
DURATION = 5
SAMPLE_RATE = 16000

print("JARVIS microphone test")
print("Speak something in English or Tamil!")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=DEVICE
)

sd.wait()

peak = np.max(np.abs(audio))

if peak > 0.01:
    print("Microphone is working!")
    print("Audio level:", round(float(peak), 3))
else:
    print("Very quiet audio. Check microphone permissions or device.")