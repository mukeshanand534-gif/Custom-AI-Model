
import asyncio
import sounddevice as sd
import soundfile as sf
import io

from winrt.windows.media.speechsynthesis import SpeechSynthesizer
from winrt.windows.storage.streams import DataReader


async def main():
    synthesizer = SpeechSynthesizer()

    tamil_voice = next(
        voice for voice in SpeechSynthesizer.all_voices
        if voice.language.lower() == "ta-in"
    )

    synthesizer.voice = tamil_voice

    print("Generating Tamil speech...")

    stream = await synthesizer.synthesize_text_to_stream_async(
        "வணக்கம் ஐயா. நான் ஜார்விஸ். எப்படி இருக்கிறீர்கள்?"
    )

    reader = DataReader(stream.get_input_stream_at(0))
    await reader.load_async(stream.size)

    buffer = bytearray(stream.size)
    reader.read_bytes(buffer)
    audio_bytes = bytes(buffer)

    audio, sample_rate = sf.read(
        io.BytesIO(audio_bytes),
        dtype="float32"
    )

    print("Playing Tamil voice...")
    sd.play(audio, sample_rate)
    sd.wait()

    print("Tamil voice test complete.")


asyncio.run(main())
