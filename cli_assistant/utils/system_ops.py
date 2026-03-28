import os
import subprocess
import webbrowser
from datetime import datetime
import json
import urllib.request

def execute_system_command(command_str: str) -> str:
    """Execute arbitrary internal commands mapped by the AI."""
    command_str = command_str.lower()
    
    # == TIME & DATE ==
    if "time" in command_str:
        now = datetime.now()
        return f"The time is {now.strftime('%I:%M %p')}."
    elif "date" in command_str:
        now = datetime.now()
        return f"Today is {now.strftime('%B %d, %Y')}."
    
    # == APP OPENING ==
    elif "open chrome" in command_str or "open browser" in command_str:
        try:
            # Fallback to webbrowser if subprocess fails to find path
            subprocess.Popen(["start", "chrome"], shell=True)
            return "Opening Google Chrome."
        except Exception:
            webbrowser.open("https://google.com")
            return "Opening your default browser."
            
    elif "open vs code" in command_str or "open code" in command_str:
        try:
            subprocess.Popen(["code"], shell=True)
            return "Opening Visual Studio Code."
        except:
            return "I could not find VS Code in your system path."

    elif "open explorer" in command_str or "open files" in command_str:
        subprocess.Popen(["explorer"])
        return "Opening File Explorer."

    # == WEB NAVIGATION ==
    elif "search google" in command_str:
        query = command_str.replace("search google for", "").replace("search google", "").strip()
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return f"Searching Google for {query}."
        return "What would you like me to search for?"
        
    elif "open youtube" in command_str or "search youtube" in command_str:
        query = command_str.replace("search youtube for", "").replace("search youtube", "").replace("open youtube", "").strip()
        if query:
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
            return f"Searching YouTube for {query}."
        else:
            webbrowser.open("https://www.youtube.com")
            return "Opening YouTube."

    elif "open website" in command_str or "go to" in command_str:
        # Extrapolate domain
        words = command_str.split()
        domain = words[-1]
        if not domain.startswith("http"):
            domain = f"https://www.{domain}.com"
        webbrowser.open(domain)
        return f"Opening {domain}."

    # == SYSTEM CONTROLS ==
    elif "volume up" in command_str:
        # Nircmd or similar is needed for exact volume but we can attempt basic Windows API
        return "I am unable to change the system volume directly without third party tools, but I can manage other tasks."
    elif "lock screen" in command_str or "lock pc" in command_str:
        subprocess.Popen("rundll32.exe user32.dll,LockWorkStation")
        return "Locking the computer."

    # == FALLBACK ==
    return ""
