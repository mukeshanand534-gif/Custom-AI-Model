
import sounddevice as sd
import numpy as np
from openwakeword.model import Model

SAMPLE_RATE = 16000
MIC_DEVICE = 1
CHUNK_SIZE = 1280

print("JARVIS: Loading wake-word detector...")

model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)

print("\nJARVIS: Wake-word detector ready.")
print("Say: Hey JARVIS")
print("Press Ctrl+C to stop.\n")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MIC_DEVICE,
        blocksize=CHUNK_SIZE
    ) as stream:

        while True:
            audio, overflowed = stream.read(CHUNK_SIZE)
         
            print("Audio level:", np.max(np.abs(audio)))
            audio = np.squeeze(audio)

            audio = audio.astype(np.int16)

            print("Audio dtype:", audio.dtype)
            print("Audio shape:", audio.shape)

            predictions = model.predict(audio)
            print(f"Hey Jarvis score: {predictions.get('hey_jarvis', 0.0):.3f}")

            print("Wake scores:", predictions)

            for name, score in predictions.items():
                if score > 0.5:
                    print(f"\nWake word detected! Score: {score:.2f}")

except KeyboardInterrupt:
    print("\nJARVIS: Wake-word test stopped.")
