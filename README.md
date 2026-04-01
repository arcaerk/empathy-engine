# The Empathy Engine 🎙️🧠

An emotionally-aware Text-to-Speech (TTS) API that dynamically modulates vocal parameters (rate and volume) based on real-time sentiment analysis and contextual intensity. 

This project bridges the gap between Natural Language Processing and local offline audio synthesis, providing a seamless web interface for users to generate and download expressive, context-aware speech.

---

## ⚙️ Setup and Installation

### 1. Prerequisites
Ensure you have Python 3.8+ installed on your machine. This project relies on local hardware for TTS generation, meaning it should be run locally rather than deployed to a headless cloud server.

### 2. Install Dependencies
Clone this repository, navigate to the project folder, and install the required Python packages:
```bash
pip install fastapi uvicorn pydantic transformers pyttsx3 nltk
```

### 3. Start the Server
Start the Uvicorn ASGI server to boot up the backend API and the frontend UI:
```bash
uvicorn main:app --reload
```
*(Note: Upon the first execution, the application will take a moment to download the Hugging Face `GoEmotions` model and the NLTK VADER lexicon).*

### 4. Access the Application
* **Web Interface:** Open your browser and navigate to `http://127.0.0.1:8000`
* **API Documentation:** Navigate to `http://127.0.0.1:8000/docs` to test the API directly via the Swagger UI.

---

## 🧠 Design Choices: Emotion-to-Voice Mapping

The core requirement of this engine is to move beyond a robotic, monotone voice. To achieve this, I implemented a dual-model NLP architecture combined with a custom acoustic mapping dictionary.

### 1. Dual-Axis Analysis
* **Categorization:** I utilized Hugging Face's `SamLowe/roberta-base-go_emotions` pipeline. Unlike basic positive/negative sentiment models, this model classifies text into 28 nuanced emotional categories, allowing for highly specific acoustic profiles.
* **Intensity (Magnitude):** I utilized NLTK's VADER lexicon to calculate a compound sentiment score (0.0 to 1.0). This serves as the dynamic multiplier for the voice parameters.

### 2. Acoustic Profiling Strategy
Instead of calculating parameters randomly, I grouped the 28 emotions into distinct "Acoustic Families" and assigned baseline shift values relative to the user's default system voice:
* **High Energy (Excitement, Joy, Anger):** Mapped to significant increases in both speaking rate (speed) and volume. 
* **Low Energy / Depressive (Sadness, Grief, Remorse):** Mapped to severe decreases in both rate and volume to simulate a slower, quieter, more subdued vocal cadence.
* **Warm / Sincere (Admiration, Love, Caring):** Mapped to slightly slower rates but standard/slightly elevated volumes to simulate a deliberate, comforting tone.

### 3. The Non-Linear Intensity Amplifier
During testing, I discovered that mapping VADER's intensity score linearly to the voice parameters resulted in changes that were mathematically correct, but practically imperceptible to the human ear. 

To satisfy the requirement of creating "much more significant changes" for highly emotional text, I engineered a **Non-Linear Amplifier**:
* If the VADER intensity score crosses the `0.60` threshold (e.g., *"This is the best news ever!"*), the engine applies a **1.8x multiplier** to the parameter shifts.
* If the score is below `0.35`, it applies a **0.5x dampener**, keeping the voice closer to neutral.
This piecewise approach ensures that extreme emotions trigger instant, easily noticeable changes in the audio output, escaping the "uncanny valley" of linear robotic speech.

---

## 🛠️ Additional Engineering Implementations

**1. The Lexicon Syntactic Fallback**
Lexicon-based analyzers like VADER fail to detect intensity in context-heavy sentences lacking explicit sentiment words (e.g., *"Why did you do this to me!"*). To solve this, I engineered a syntactic heuristic fallback that measures the physical "energy" of the text (exclamation marks, capitalization ratios) when VADER returns a 0.0, ensuring the TTS engine never defaults to a flat baseline on highly emotional inputs.

**2. Bypassing OS-Level Audio Bugs**
`pyttsx3` is prone to memory leaks and file-writing corruption on macOS when rapidly generating files in a single thread. To ensure stability, the FastAPI backend spawns isolated, short-lived Python subprocesses to initialize the engine, write the file, and gracefully shut down the audio drivers.

**3. Cross-Platform Web Audio Compatibility**
Apple's native TTS hardware generates `.aiff` files by default, which modern HTML5 web browsers refuse to play. I implemented `platform.system()` for OS-level routing. On macOS, the engine generates a temporary AIFF file and uses Apple's native `afconvert` tool to transcode it into a True WAV format (`LEI16`) before serving it to the frontend, keeping the application 100% cross-platform.