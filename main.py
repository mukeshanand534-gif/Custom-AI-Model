
import time
import threading
import re
import asyncio
import io
import sounddevice as sd
import soundfile as sf
import os
import winreg

from winrt.windows.media.speechsynthesis import SpeechSynthesizer
from winrt.windows.storage.streams import DataReader

import ollama
import pyttsx3
import sounddevice as sd
import numpy as np

from pynput import keyboard
from faster_whisper import WhisperModel
from openwakeword.model import Model

from contextlib import redirect_stdout
from internet_test import search_and_read_web


# ==========================================
# SETTINGS
# ==========================================

CHUNK_DURATION = 0.1
SILENCE_LIMIT = 1.2
MAX_RECORD_SECONDS = 12
SAMPLE_RATE = 16000
MIC_DEVICE = 1
CHUNK_SIZE = 1280

WHISPER_MODEL = "small"
OLLAMA_MODEL = "qwen2.5:3b"

WAKE_THRESHOLD = 0.09

# ==========================================
# JARVIS CONTROL
# ==========================================

stop_speech = threading.Event()
jarvis_active = threading.Event()
text_mode_active = threading.Event()
shutdown = threading.Event()



def find_windows_app(app_name):
    """Find an installed Windows application safely."""

    requested_name = re.sub(
        r"[^a-z0-9 ]", "", app_name.lower()
    ).strip()

    aliases = {
        "google chrome": "chrome",
        "browser": "chrome",
        "web browser": "chrome",
        "internet": "chrome",
        "microsoft edge": "edge",
        "ms paint": "paint",
        "microsoft paint": "paint",
        "visual studio code": "vscode",
        "vs code": "vscode",
        "code editor": "vscode",
    }

    requested_name = aliases.get(requested_name, requested_name)

    built_in_apps = {
        "notepad": r"C:\Windows\System32\notepad.exe",
        "calculator": r"C:\Windows\System32\calc.exe",
        "paint": "ms-paint:",
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "vscode": os.path.join(
            os.environ.get("LOCALAPPDATA", ""),
            "Programs", "Microsoft VS Code", "Code.exe"
        ),
    }

    known_path = built_in_apps.get(requested_name)

    if known_path:
        if known_path == "ms-paint:":
            return known_path

        if os.path.isfile(known_path):
            return known_path

            if requested_name in ("notepad", "calculator", "paint"):
                return known_path if requested_name == "notepad" else None

    start_menu_folders = [
        os.path.join(
            os.environ.get("APPDATA", ""),
            "Microsoft", "Windows", "Start Menu", "Programs"
        ),
        os.path.join(
            os.environ.get("PROGRAMDATA", ""),
            "Microsoft", "Windows", "Start Menu", "Programs"
        ),
    ]

    exact_matches = []
    partial_matches = []

    for folder in start_menu_folders:
        if not os.path.isdir(folder):
            continue

        for root, _, files in os.walk(folder):
            for filename in files:
                if not filename.lower().endswith(".lnk"):
                    continue

                display_name = os.path.splitext(filename)[0].lower().strip()
                shortcut_path = os.path.join(root, filename)

                if display_name == requested_name:
                    exact_matches.append(shortcut_path)

                elif requested_name in display_name:
                    partial_matches.append(shortcut_path)

    exact_matches = list(dict.fromkeys(exact_matches))
    partial_matches = list(dict.fromkeys(partial_matches))

    if len(exact_matches) == 1:
        return exact_matches[0]

    if len(exact_matches) > 1:
        return None

    if len(partial_matches) == 1:
        return partial_matches[0]

    return None

    for folder in start_menu_folders:
        if not os.path.isdir(folder):
            continue

        for root, _, files in os.walk(folder):
            for filename in files:
                if filename.lower().endswith(".lnk"):
                    display_name = os.path.splitext(filename)[0].lower()

                    if display_name == requested_name:
                        return os.path.join(root, filename)

                    if requested_name in display_name:
                        matches.append(os.path.join(root, filename))

    unique_matches = list(dict.fromkeys(matches))

    if len(unique_matches) == 1:
        return unique_matches[0]

    return None




def on_activate():
    if jarvis_active.is_set():
        jarvis_active.clear()
        print("\nJARVIS: Voice mode switched OFF.")
    else:
        text_mode_active.clear()
        jarvis_active.set()
        print("\nJARVIS: Voice mode ON. Say Hey Jarvis, sir.")


def on_text_mode_activate():
    text_mode_active.set()
    jarvis_active.clear()
    print("\nJARVIS: Text mode ON. Type your command and press Enter.")
    print("Type 'back' to leave text mode.")


hotkey = keyboard.HotKey(
    keyboard.HotKey.parse("<ctrl>+<shift>+j"),
    on_activate
)

text_hotkey = keyboard.HotKey(
    keyboard.HotKey.parse("<ctrl>+<shift>+t"),
    on_text_mode_activate
)


def on_press(key):
    try:
        if key.char and key.char.lower() == "x":
            stop_speech.set()
            print("\nJARVIS: Speech interrupted.")
    except AttributeError:
        pass

    canonical_key = keyboard_listener.canonical(key)
    hotkey.press(canonical_key)
    text_hotkey.press(canonical_key)


def on_release(key):
    canonical_key = keyboard_listener.canonical(key)
    hotkey.release(canonical_key)
    text_hotkey.release(canonical_key)


keyboard_listener = keyboard.Listener(
    on_press=on_press,
    on_release=on_release
)

keyboard_listener.start()


# ==========================================
# LOAD AI MODELS
# ==========================================

print("\nJARVIS: Loading speech recognition...")
whisper = WhisperModel(
    WHISPER_MODEL,
    device="cpu",
    compute_type="int8"
)

print("JARVIS: Loading wake-word detector...")
wake_model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)

print("JARVIS: All systems ready, sir.")


# ==========================================
# VOICE OUTPUT
# ==========================================

async def generate_tamil_audio(text):
    synthesizer = SpeechSynthesizer()

    tamil_voice = next(
        voice for voice in SpeechSynthesizer.all_voices
        if voice.language.lower() == "ta-in"
    )

    synthesizer.voice = tamil_voice

    stream = await synthesizer.synthesize_text_to_stream_async(str(text))

    reader = DataReader(stream.get_input_stream_at(0))
    await reader.load_async(stream.size)

    buffer = bytearray(stream.size)
    reader.read_bytes(buffer)

    audio_bytes = bytes(buffer)

    audio, sample_rate = sf.read(
        io.BytesIO(audio_bytes),
        dtype="float32"
    )

    return audio, sample_rate



def speak(text):
    print("\nJARVIS:", text)

    stop_speech.clear()
    voice_engine = None

    try:
        # Detect Tamil Unicode characters
        is_tamil = any("\u0B80" <= char <= "\u0BFF" for char in str(text))

        if is_tamil:
            print("JARVIS: Using Microsoft Valluvar (Tamil)")

            audio, sample_rate = asyncio.run(
                generate_tamil_audio(text)
            )

            sd.play(audio, sample_rate)

            while sd.get_stream() is not None and sd.get_stream().active:
                if stop_speech.is_set():
                    sd.stop()
                    break

                time.sleep(0.05)

            if stop_speech.is_set():
                sd.stop()

        else:
            print("JARVIS: Using English voice")

            voice_engine = pyttsx3.init(driverName="sapi5")

            voices = voice_engine.getProperty("voices")

            if len(voices) > 1:
                voice_engine.setProperty("voice", voices[0].id)

            voice_engine.setProperty("rate", 165)
            voice_engine.setProperty("volume", 1.0)

            voice_engine.say(str(text))
            voice_engine.startLoop(False)

            while voice_engine.isBusy():
                if stop_speech.is_set():
                    voice_engine.stop()
                    break

                voice_engine.iterate()
                time.sleep(0.05)

            voice_engine.endLoop()

    except Exception as error:
        print("Voice output error:", error)

    finally:
        if voice_engine is not None:
            try:
                voice_engine.stop()
            except Exception:
                pass

            del voice_engine

        sd.stop()



# ==========================================
# WAKE WORD LISTENER
# ==========================================

def wait_for_wake_word():

    print("\nJARVIS: Waiting for Hey Jarvis...")

    wake_model.reset()
    

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MIC_DEVICE,
        blocksize=CHUNK_SIZE
    ) as stream:

        while jarvis_active.is_set() and not shutdown.is_set():

            audio, overflowed = stream.read(CHUNK_SIZE)

            if overflowed:
                continue

            audio = np.squeeze(audio)

            predictions = wake_model.predict(audio)
            

            score = predictions.get("hey_jarvis", 0.0)
            if score >= 0.05:
                print(f"Wake confidence: {score:.3f}")
           

            if score >= WAKE_THRESHOLD:
                print("\nJARVIS: Wake word detected, sir.")
                wake_model.reset()
                return True

    return False


# ==========================================
# COMMAND LISTENER
# ==========================================

def listen_for_command():

    print("JARVIS: Listening for your command, sir.")

    chunk_size = int(CHUNK_DURATION * SAMPLE_RATE)
    silence_chunks = int(SILENCE_LIMIT / CHUNK_DURATION)
    max_chunks = int(MAX_RECORD_SECONDS / CHUNK_DURATION)

    audio_chunks = []
    silence_count = 0
    speech_started = False

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE,
        blocksize=chunk_size
    ) as stream:

        for _ in range(max_chunks):

            audio, overflowed = stream.read(chunk_size)
            audio = audio.flatten()

            audio_chunks.append(audio)

            volume = np.sqrt(np.mean(audio ** 2))
            

            if volume > 0.015:
                speech_started = True
                silence_count = 0
            elif speech_started:
                silence_count += 1

            if speech_started and silence_count >= silence_chunks:
                break

    if not speech_started:
        print("JARVIS: I didn't hear a command, sir.")
        return ""

    recorded_audio = np.concatenate(audio_chunks)
    import soundfile as sf
   
    

    print("JARVIS: Understanding...")

    segments, info = whisper.transcribe(
    recorded_audio,
    language=None,
    beam_size=3,
    best_of=3,
    temperature=0.0,
    vad_filter=True,
    condition_on_previous_text=False,
    initial_prompt=(
    "Conversational speech from Chennai, India. "
    "The speaker uses colloquial Tamil mixed with Indian English. "
    "Preserve English words, technical terms and application names "
    "as spoken. Transcribe Tamil in Tamil script. "
    "Do not translate or paraphrase the speech."
)
)
    

    segments = list(segments)

    user_text = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    print("Detected language:", info.language)
    print("Recognized:", user_text)

    return user_text



# ==========================================
# AI RESPONSE
# ==========================================




def needs_internet_search(user_text):
    """Return True when the question is likely to need up-to-date information."""
    text = user_text.lower()

    search_triggers = [
        "search the internet", "search online", "google", "look online",
        "find online", "on the internet", "from the internet",
        "latest", "current", "currently", "right now", "today", "tonight",
        "yesterday", "tomorrow", "this week", "this month", "recent",
        "breaking", "news", "weather", "forecast", "temperature",
        "stock price", "share price", "market price", "crypto price",
        "exchange rate", "currency rate", "petrol price", "gold rate",
        "live score", "score today", "traffic", "flight status",
        "train status", "opening hours", "who is the", "who's the",
        "president of", "prime minister of", "latest version",
        "release date", "available now", "price today"
    ]

    return any(phrase in text for phrase in search_triggers)



def ask_jarvis(user_text):
    

    # Detect questions that need current internet information
    search_keywords = [
        "latest", "current", "today", "now",
        "recent", "news", "weather", "price",
        "stock", "market", "cricket score",
        "live", "2026", "updates", "breaking",
        "who is the current", "what happened"
    ]

    needs_search = any(
        keyword in user_text.lower()
        for keyword in search_keywords
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are JARVIS, a personal AI assistant. "
                "STRICT LANGUAGE RULES:\n"
                "1. If the user speaks English, reply ONLY in English.\n"
                "2. If the user speaks Tanglish, reply ONLY in Chennai-style Tanglish using English letters.\n"
                "3. If the user speaks Tamil, reply ONLY in Tamil script.\n"
                "4. NEVER mix scripts or use Kannada, Hindi, or other languages.\n"
                "Keep answers strictly 1 or 2 short sentences. "
"When internet search results are provided, carefully "
"read and combine the relevant information. "
"Summarize the findings naturally instead of repeating "
"raw headlines or search snippets. "
"Prioritize the most relevant facts and avoid unrelated results. "
"Do not invent facts. If results are insufficient, say so. "
"Include a relevant source URL when possible."
                
            ),
        }
    ]

    if needs_search:
        with redirect_stdout(io.StringIO()):
            search_results = search_and_read_web(user_text)
            
        messages.append({
            "role": "user",
            "content": (
                f"User question: {user_text}\n\n"
                f"Internet search results:\n{search_results}\n\n"
                "Answer the user's question using these results."
            )
        })

    else:
        messages.append({
            "role": "user",
            "content": user_text
        })

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=messages,
        options={
            "num_predict": 100,
            "temperature": 0.2,
            "top_p": 0.85,
            "repeat_penalty": 1.15,
            "num_thread": 6,
        },
    )

    return response.message.content




# ==========================================
# MAIN PROGRAM
# ==========================================

speak("Hello sir. JARVIS is ready.")

print("\n================================")
print("JARVIS SYSTEM READY")
print("Ctrl + Shift + J : Voice mode ON / OFF")
print("Ctrl + Shift + T : Text mode ON")
print("X : Interrupt speech")
print("================================")

try:

    while not shutdown.is_set():

        # TEXT MODE: accept commands directly from Windows CMD.
        if text_mode_active.is_set():
            try:
                user_input = input("\nYOU (TEXT): ").strip()
            except EOFError:
                text_mode_active.clear()
                continue

            if not user_input:
                continue

            if user_input.lower() in ["back", "voice", "voice mode"]:
                text_mode_active.clear()
                print("JARVIS: Leaving text mode.")
                continue

            print("\nYOU:", user_input)

            if user_input.lower().startswith("open "):
                app_name = user_input[5:].strip()
                app_path = find_windows_app(app_name)

                if app_path:
                    os.startfile(app_path)
                    speak(f"Opening {app_name}, sir.")
                else:
                    speak(f"I couldn't find {app_name}, sir.")
                continue

            if user_input.lower() in ["exit", "quit", "shutdown", "stop"]:
                text_mode_active.clear()
                speak("Text mode deactivated, sir.")
                continue

            try:
                reply = ask_jarvis(user_input)
                speak(reply)
            except Exception as error:
                print("AI error:", error)
                speak("I encountered an error, sir.")

            continue

        # VOICE MODE: wait until voice control is enabled.
        if not jarvis_active.is_set():
            time.sleep(0.1)
            continue

        activated = wait_for_wake_word()

        if not activated:
            continue

        user_input = listen_for_command()

        if not user_input:
            speak("Sorry sir, I did not catch that.")
            continue

        print("\nYOU:", user_input)

        if user_input.lower().startswith("open "):
            app_name = user_input[5:].strip()
            app_path = find_windows_app(app_name)

            if app_path:
                os.startfile(app_path)
                speak(f"Opening {app_name}, sir.")
            else:
                speak(f"I couldn't find {app_name} in the Start Menu, sir.")
            continue

        if user_input.lower() in ["exit", "quit", "shutdown", "stop"]:
            speak("Goodbye sir.")
            jarvis_active.clear()
            continue

        try:
            reply = ask_jarvis(user_input)
            speak(reply)
        except Exception as error:
            print("AI error:", error)
            speak("I encountered an error, sir.")

except KeyboardInterrupt:
    print("\nJARVIS: Shutting down, sir.")

finally:
    shutdown.set()
    jarvis_active.clear()
    keyboard_listener.stop()
    print("JARVIS: System offline.")
