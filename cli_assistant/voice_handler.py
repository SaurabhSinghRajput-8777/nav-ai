import speech_recognition as sr
import pyttsx3
import sys

# 1. Initialize Text-to-Speech Engine
engine = pyttsx3.init()
engine.setProperty("rate", 190)    # Speed of speech
engine.setProperty("volume", 0.9)  # Volume level (0.0 to 1.0)

# Configure voice
voices = engine.getProperty("voices")
# Try to find a distinct/robotic/jarvis-like english voice if multiple exists
# On Windows, voices[0] is typically David, voices[1] Zira.
try:
    if len(voices) > 0:
        engine.setProperty("voice", voices[0].id)
except IndexError:
    pass

def speak(text: str):
    """Pronounces the string synchronously via the local system speaker output."""
    engine.say(text)
    engine.runAndWait()

# 2. Initialize Speech Recognizer
recognizer = sr.Recognizer()

# Calibrate microphone once globally if it's consistently picking up noise
recognizer.energy_threshold = 300 
recognizer.dynamic_energy_threshold = True

def listen(timeout_sec=5) -> str:
    """Listens continuously over the mic until it detects a pause, then returns the google STT transcription."""
    with sr.Microphone() as source:
        try:
            print("\nListening...")
            # Adjusts for 0.5s of ambient noise before listening for the duration
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # Record literal audio frame until a pause occurs
            audio = recognizer.listen(source, timeout=timeout_sec, phrase_time_limit=10)
            
            print("Processing Speech...")
            
            # Using Google's free API inside speech_recognition package
            text = recognizer.recognize_google(audio)
            return text
            
        except sr.WaitTimeoutError:
            # Re-loop silently if timeout without words
            return ""
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as e:
            print(f"Network error from Google Speech Recognition service: {e}")
            return ""
        except Exception as e:
            print(f"Mic Error: {e}")
            return ""
