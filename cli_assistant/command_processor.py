from utils.system_ops import execute_system_command
from ai_module import generate_ai_response

def process_voice_command(text: str) -> str:
    """Takes transcribed text and determines if it should trigger a fast-system command or hit the AI."""
    print(f"\n[USER] {text}")
    
    clean_text = text.lower().strip()
    
    # 1. First, check if there's a predefined system intent (Opening App, Time, Muting)
    # The system ops returns a string response if it matches, else empty string.
    sys_response = execute_system_command(clean_text)
    
    if sys_response:
        print(f"[SYSTEM] {sys_response}")
        return sys_response
        
    # 2. If it is NOT a basic system intent, send it securely to the cloud Brain (Groq AI)
    print("... Routing through Llama 3 via Groq ...")
    ai_resp = generate_ai_response(text)
    print(f"[JARVIS] {ai_resp}")
    
    return ai_resp
