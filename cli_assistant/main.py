import time
from voice_handler import listen, speak
from command_processor import process_voice_command
import sys

# Change this to whatever word you want your robot to hear before executing an instruction
WAKE_WORD = "jarvis"

print("="*40)
print(f"  CLI ASSISTANT INITIALIZED  ")
print(f"  WAKE WORD: '{WAKE_WORD.upper()}' ")
print("="*40)
print("Startup Complete. Waiting for verbal input from microphone...")

def main():
    consecutive_errors = 0
    # Sound a beep or simple intro when successful
    speak("Systems online. Awaiting your command.")

    while True:
        try:
            # Continuously listen to mic with a 5 second wait loop before trying again silently
            text = listen(timeout_sec=5)
            
            if not text:
                continue

            # Wake word logic handling (Jarvis)
            clean_input = text.lower()
            if WAKE_WORD in clean_input:
                # Remove the wake word so it doesn't get sent to Groq
                instruction = clean_input.split(WAKE_WORD)[-1].strip()

                if instruction:
                    # Execute via AI or OS
                    response_text = process_voice_command(instruction)

                    # Speak output out loud
                    if response_text:
                        speak(response_text)
                else:
                    speak("Yes sir?")
                    # Open 10 second window for the actual command since they just said "Jarvis"
                    follow_up = listen(timeout_sec=10)
                    if follow_up:
                        response_text = process_voice_command(follow_up)
                        if response_text:
                            speak(response_text)
                            
            # Explicit Exit Command
            elif "shutdown assistant" in clean_input or "goodbye jarvis" in clean_input:
                speak("Goodbye. Shutting down system operations.")
                print("Exiting...")
                sys.exit(0)

        except KeyboardInterrupt:
            print("\nShutting down CLI Assistant.")
            sys.exit(0)
        except Exception as e:
            print(f"Critical Loop Error: {e}")
            consecutive_errors += 1
            if consecutive_errors > 5:
                print("Too many consecutive errors. Aborting.")
                sys.exit(1)
            time.sleep(2)

if __name__ == "__main__":
    main()
