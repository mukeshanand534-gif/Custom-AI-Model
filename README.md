# Custom AI Model

A personal voice-controlled desktop assistant inspired by J.A.R.V.I.S. It combines local Ollama language models, Faster-Whisper speech recognition, OpenWakeWord wake-word detection, Windows text-to-speech, internet search, and Windows application launching.

> **Platform note:** This project is designed for Windows. `main.py` uses Windows-only APIs, including `winrt`, `sapi5`, and `os.startfile`.

## Features

- Local AI responses with Ollama
- Voice activation by saying "Hey Jarvis"
- English and Tamil text-to-speech
- Tamil, English, and Tanglish speech recognition
- Keyboard controls for voice and text modes
- Internet searches for current information
- Launching applications such as Chrome, Edge, Notepad, Calculator, Paint, and VS Code

## Prerequisites

Install the following before starting:

1. **Windows 10 or Windows 11**
2. **Python 3.11**
   - Enable the **Add Python to PATH** option during installation.
3. **Git**
4. **Ollama**
   - Download Ollama for Windows from https://ollama.com.
   - Ollama must be running in the background.
5. A working microphone and Windows audio output

## 1. Download the project

Open PowerShell and run:

```powershell
git clone https://github.com/mukeshanand534-gif/Custom-AI-Model.git
cd Custom-AI-Model
```

## 2. Create a Python virtual environment

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the virtual environment activation script, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Install Python dependencies

This repository does not currently include a `requirements.txt`. Install the project dependencies directly:

```powershell
python -m pip install --upgrade pip
python -m pip install sounddevice soundfile numpy ollama pyttsx3 pynput faster-whisper openwakeword trafilatura ddgs
```

Install the Windows Runtime speech packages required by `main.py`:

```powershell
python -m pip install winrt-runtime winrt-Windows.Foundation winrt-Windows.Media.SpeechSynthesis winrt-Windows.Storage.Streams
```

If a package is unavailable for your Python version, use Python 3.11 and retry the installation.

## 4. Start Ollama and download the model

Open a separate PowerShell terminal and start Ollama:

```powershell
ollama serve
```

If Ollama is already running, the command may report that it is listening on its existing process. Download the model used by `main.py`:

```powershell
ollama pull qwen2.5:3b
```

Confirm that Ollama can see the model:

```powershell
ollama list
```

The output should include `qwen2.5:3b`.

### Optional custom Modelfile

The included `Modelfile` uses `qwen3:4b` and Jarvis-specific system instructions. To create a separate custom model named `jarvis`, run:

```powershell
ollama pull qwen3:4b
ollama create jarvis -f Modelfile
```

To use that custom model, change the `OLLAMA_MODEL` value near the top of `main.py`:

```python
OLLAMA_MODEL = "jarvis"
```

## 5. Test the microphone

Return to the project terminal and activate the virtual environment if needed.

List the available audio devices:

```powershell
python -c "import sounddevice as sd; print(sd.query_devices())"
```

Find the input device number for your microphone, then set `MIC_DEVICE` near the top of `main.py`:

```python
MIC_DEVICE = 1
```

Replace `1` with the correct input device number.

Run the microphone test:

```powershell
python mic_test.py
```

You should see `Microphone is working!` when audio is detected. Adjust the Windows microphone level or select a different device if it remains quiet.

## 6. Run JARVIS

From the activated project terminal:

```powershell
python main.py
```

Wait for:

```text
JARVIS SYSTEM READY
```

The application remains active in the terminal.

## Keyboard controls

| Shortcut | Action |
|---|---|
| `Ctrl + Shift + J` | Turn voice mode on or off |
| `Ctrl + Shift + T` | Turn text mode on |
| `X` | Interrupt speech |

In voice mode, press `Ctrl + Shift + J`, then say **"Hey Jarvis"** to activate command listening.

In text mode, type a command and press Enter:

```text
What is Python?
open chrome
open notepad
back
exit
```

## Test scripts

Individual components can be tested separately:

```powershell
python mic_test.py
python wake_test.py
python qwen_test.py
python tts_test.py
python speech_test.py
python tamil_winrt_test.py
python internet_test.py
```

## Troubleshooting

### `ollama` or `ollama.chat` is not found

Run:

```powershell
python -m pip install --upgrade ollama
ollama list
```

Make sure Ollama is running.

### Microphone not detected

- Allow microphone access in **Windows Settings > Privacy & security > Microphone**.
- Set the desired microphone as the Windows default input device.
- Update `MIC_DEVICE` in `main.py` using `python -c "import sounddevice as sd; print(sd.query_devices())"`.

### Wake word is not detected

- Speak clearly and close to the microphone.
- Lower room noise.
- Confirm the microphone test works.
- If needed, increase or decrease `WAKE_THRESHOLD` near the top of `main.py`. The default is `0.09`.

### WinRT or Windows speech import errors

- Confirm that the project is running on Windows.
- Confirm that Python 3.11 is active:

```powershell
python --version
```

- Reinstall the WinRT packages:

```powershell
python -m pip install --upgrade winrt-runtime winrt-Windows.Foundation winrt-Windows.Media.SpeechSynthesis winrt-Windows.Storage.Streams
```

### English or Tamil voice output is missing

- Check the Windows output and volume settings.
- For Tamil speech, install a Tamil voice such as Microsoft Valluvar in Windows language settings.

### `open chrome` cannot find an application

Chrome, Edge, Paint, Notepad, Calculator, and VS Code use built-in or Start Menu lookup. If a different path or name is used, update `find_windows_app()` in `main.py` or open the application manually.

## Project structure

```text
main.py                   Main voice and text assistant
internet_test.py          Internet search and article extraction
mic_test.py               Microphone device test
wake_test.py              Wake-word test
qwen_test.py              Ollama chat test
tts_test.py               English text-to-speech test
speech_test.py            Faster-Whisper speech test
tamil_winrt_test.py       Tamil Windows speech test
Modelfile                 Optional Ollama model configuration
```
