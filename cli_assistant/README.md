# CLI-Based Jarvis AI Assistant 🤖

A completely headless, background-running Python AI Voice Assistant that listens to verbal commands, processes them via Groq's blazing-fast Llama-3 model, and completes desktop/OS actions without any graphical interface needed.

## Architecture

This project strictly adheres to a modular design. It contains no front-end code and runs entirely from your terminal/command prompt.

*   **`main.py`**: The entry point. Handles the continuous listening loop and isolates the Wake Word.
*   **`voice_handler.py`**: Manages `speech_recognition` (Google API) for capturing raw microphone data and `pyttsx3` for speaking responses out-loud.
*   **`command_processor.py`**: Intercepts the speech transcript and routes it based on intent.
*   **`utils/system_ops.py`**: Houses pre-defined hardcoded rules to safely manipulate your Windows PC (e.g. launching Chrome, getting the date).
*   **`ai_module.py`**: The Groq brain. Handles intelligent conversation whenever a prompt doesn't match a hardcoded system operation.

## Setup Instructions

### 1. Install Dependencies
This project requires **PyAudio**. On Windows, PyAudio handles your microphone stream.

```bash
cd cli_assistant
npm install # (if any js bindings were present, ignore)

pip install -r requirements.txt
```

*(Note: If PyAudio fails to install via pip on Windows, grab the precompiled `.whl` from Christoph Gohlke's unofficial binaries or install Visual Studio C++ Build Tools).*

### 2. Configure Groq API Key
This project relies on the incredibly fast Groq API for text generation so responses feel immediate.

Ensure you have a `.env` file either in this folder or your parent NavAI `backend/` folder structured like this:
```env
GROQ_API_KEY=gsk_your_key_here
```

### 3. Run the Assistant
Launch the assistant in the background entirely headless:

```bash
python main.py
```

It will initialize, calibrate ambient noise, and announce: *"Systems online. Awaiting your command."*

### 4. Talk to It!
Just say the wake word natively around your PC (default: **Jarvis**). 
* *"Jarvis, open Chrome."*
* *"Jarvis, what is the current time?"*
* *"Jarvis, explain quantum entanglement to me in one sentence."*
* *"Goodbye Jarvis."* (Explicitly quits the script)
