# 🌐 Language Translation Tool

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![deep--translator](https://img.shields.io/badge/deep--translator-1.11%2B-brightgreen.svg)](https://github.com/nidhaloff/deep-translator)
[![gTTS](https://img.shields.io/badge/gTTS-2.5%2B-orange.svg)](https://github.com/pndurette/gTTS)
[![Internship](https://img.shields.io/badge/CodeAlpha-AI%20Internship-purple.svg)](https://codealpha.tech/)

> **CodeAlpha AI Internship - Task 1**: A real-time multilingual Language Translation Tool built with **Python**, **Streamlit**, **deep-translator**, and **gTTS**. Features multi-engine translation (Google Translate with resilient direct fallback & Microsoft Azure Translator), dynamic language detection, language swap, interactive clipboard copy, audio pronunciation (Text-to-Speech), and session history tracking.

---

## ✨ Features

- **🌐 Comprehensive Language Support**: Supports over 25 major world languages (English, Urdu, Hindi, Arabic, Spanish, French, German, Chinese, Japanese, Russian, etc.).
- **🔍 Intelligent Auto-Detection**: Automatically identifies the input language and displays an informative detection badge.
- **🔄 Language Swap (⇄)**: Quickly switch source and target languages and transfer translated text back to the input area with one click.
- **⚡ Resilient Multi-Engine Translation**:
  - **Google Translate**: Free, zero API key required, backed by an automatic failover to prevent HTTP 429 rate-limiting.
  - **Microsoft Azure Translator**: Optional enterprise integration via Azure Cognitive Services API key and region configuration.
- **🔊 Text-to-Speech (TTS) Pronunciation**: Listen to the native audio pronunciation of any translated text powered by Google Text-to-Speech (`gTTS`).
- **📋 Cross-Browser Copy to Clipboard**: Reliable, 1-click clipboard copy functionality with visual feedback.
- **🕘 Session Translation History**: Records recent translations in the sidebar with collapsible cards and a clear history control.
- **⬇️ File Export**: Download complete translation records with metadata and timestamps as formatted `.txt` files.
- **🎨 Theme-Adaptive Modern UI**: Clean, responsive layout that automatically adjusts to Streamlit Light and Dark modes.

---

## 📁 Project Structure

```
CodeAlpha_LanguageTranslationTool/
├── app.py              # Main Streamlit web application & user interface
├── translator.py       # Translation backends, fallback client, and TTS engine
├── requirements.txt    # Project dependencies
├── .gitignore          # Git exclusion rules
└── README.md           # Project documentation and setup guide
```

---

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/YourUsername/CodeAlpha_LanguageTranslationTool.git
cd CodeAlpha_LanguageTranslationTool
```

### 2. Create and Activate a Virtual Environment (Recommended)

**On Windows:**
```powershell
python -m venv .venv
.venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Required Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run the App

Execute the Streamlit application:

```bash
streamlit run app.py
```

The application will launch and open in your default browser at `http://localhost:8501`.

---

## 📖 How to Use

1. **Select Languages**:
   - Choose your **Source Language** (e.g., *Auto Detect* or a specific language).
   - Choose your **Target Language** (e.g., *Urdu*, *Spanish*, *French*).
2. **Enter Text**:
   - Type or paste up to 5,000 characters into the input area.
3. **Translate**:
   - Click **🚀 Translate Now**.
   - If *Auto Detect* is enabled, the detected language badge will display above the translation.
4. **Copy & Listen**:
   - Click **📋 Copy to Clipboard** to quickly copy the translated text.
   - Click **🔊 Listen Pronunciation** to generate and play the audio output.
5. **Download & History**:
   - Click **⬇️ Download Translation (.txt)** to export your record.
   - Inspect previous translations in the **🕘 Translation History** panel in the sidebar.

---

## 🧰 Tech Stack

| Technology | Purpose |
| :--- | :--- |
| **Python 3.10+** | Core programming language |
| **Streamlit** | Modern reactive web UI framework |
| **deep-translator** | Multi-backend translation interface (Google & Azure) |
| **gTTS (Google Text-to-Speech)** | Audio voice synthesis engine |
| **Requests** | Resilient HTTP communications & API failover |

---

## 🤝 Acknowledgments

Developed as part of the **CodeAlpha AI Internship Program** (Task 1: Language Translation Tool).
