import sys
import json
from services.nlp_engine import process_voice_input

tests = [
    "Navigate to Connaught Place",
    "Where is the nearest restroom on this floor",
    "Take me to the top floor",
    "Go to the profile settings",
    "Show me only accessible buildings",
    "Switch to deaf mode",
    "Sign me out",
    "Start the demo",
    "Emergency I am lost",
    "Tell me a joke"
]

for t in tests:
    print(f"\n--- Testing: {t} ---")
    res = process_voice_input(t)
    print(json.dumps(res, indent=2))
