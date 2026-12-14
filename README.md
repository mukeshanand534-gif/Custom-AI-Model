# 🤖 Custom AI Model

### A Personal Voice-Controlled AI Assistant

Custom AI Model is an intelligent personal desktop assistant developed using Python, combining locally running Large Language Models, speech recognition, voice synthesis, and desktop automation.

Inspired by the AI assistant J.A.R.V.I.S. from Iron Man, this project aims to create a personalized AI assistant that can understand natural human conversations, respond intelligently, perform computer operations, and retrieve real-time information from the internet.

Unlike traditional chatbots, this assistant integrates voice interaction, local AI inference, and Windows application control into one system.

---

## 🚀 Key Features

### 🧠 AI Intelligence
- Local AI inference using Ollama.
- Powered by Qwen 2.5 (3B).
- Natural language conversations.
- Context-aware response generation.
- Optimized response generation.

### 🎙️ Voice Recognition
- Custom wake-word detection using OpenWakeWord.
- Activates through the phrase "Hey Jarvis".
- Speech-to-text conversion using Faster-Whisper.
- Automatic speech detection and silence recognition.
- Supports Tamil and English speech.

### 🔊 Multilingual Voice Assistant
- English text-to-speech using pyttsx3.
- Tamil text-to-speech using Microsoft Speech Synthesis.
- Supports Tamil, English, and Tanglish conversations.
- Interruptible voice responses.

### 🌐 Internet Intelligence
- Searches the internet for current information.
- Retrieves and reads relevant web content.
- Uses AI to summarize search results.
- Provides answers based on retrieved information.

### 💻 Windows Automation
- Launches installed Windows applications.
- Supports applications such as Chrome, Edge, Notepad, Calculator, Paint, and VS Code.
- Keyboard shortcuts for assistant activation.
- Speech interruption controls.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| Ollama | Local AI inference |
| Qwen 2.5 (3B) | Language model |
| Faster-Whisper | Speech recognition |
| OpenWakeWord | Wake-word detection |
| pyttsx3 | English voice synthesis |
| Microsoft Speech Synthesis | Tamil voice synthesis |
| SoundDevice | Audio recording and playback |
| NumPy | Audio processing |
| SoundFile | Audio file processing |
| Pynput | Keyboard monitoring and shortcuts |

---

## ⚙️ How It Works

1. The assistant runs in standby mode.
2. The user activates it using `Ctrl + Shift + J`.
3. It continuously listens for the wake phrase "Hey Jarvis".
4. OpenWakeWord detects the wake phrase.
5. Faster-Whisper converts the user's speech into text.
6. The recognized command is processed.
7. Ollama generates an intelligent response using Qwen 2.5 (3B).
8. If current information is required, the assistant searches the internet.
9. The response is converted into speech.
10. The assistant automatically returns to standby.

---

## ⌨️ Keyboard Controls

| Shortcut | Action |
|---|---|
| `Ctrl + Shift + J` | Activate / Deactivate assistant |
| `X` | Interrupt voice output |
| `Hey Jarvis` | Wake-word activation |

---

## 📂 Project Structure

```text
Custom-AI-Model/
│
├── main.py
├── internet_test.py
├── Model file
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── tests/
│   ├── mic_test.py
│   ├── wake_test.py
│   ├── voice_test.py
│   ├── speech_test.py
│   └── qwen_test.py
│
├── backups/
│   ├── main_backup.py
│   └── internet_test_backup.py
│
└── ui/
    └── (Future UI development)
```

*Project structure will evolve as development continues.*

---

## 📌 Development Progress

**Current development status: Approximately 70–80% complete.**

| Component | Status |
|---|---|
| Local AI integration | ✅ Completed |
| Voice recognition | ✅ Completed |
| Wake-word detection | ✅ Completed |
| English voice output | ✅ Completed |
| Tamil voice output | ✅ Completed |
| Multilingual interaction | ✅ Implemented |
| Internet search integration | ✅ Implemented |
| Windows application launching | ✅ Implemented |
| Desktop UI | 🚧 In development |
| Final improvements | 🚧 In progress |
| Testing and optimization | 🚧 In progress |
| Deployment | ⏳ Planned |

---

## 🔮 Future Improvements

- Modern desktop user interface.
- Real-time conversation display.
- Improved AI memory system.
- Additional Windows automation capabilities.
- Better conversation management.
- Performance optimization.
- Final application packaging and deployment.

---

## 💻 Development Environment

- Operating System: Windows
- Programming Language: Python
- Local AI Runtime: Ollama
- Model: Qwen 2.5 (3B)

---

## 🎯 Project Goal

Our goal is to build a personalized AI assistant that combines artificial intelligence, voice interaction, multilingual communication, internet intelligence, and desktop automation into a unified system.

**Not just another chatbot. A personal AI assistant.**

---

*Developed as an AI & Data Science project with inspiration .*
