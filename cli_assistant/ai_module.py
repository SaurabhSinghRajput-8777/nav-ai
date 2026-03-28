import os
from groq import Groq
from dotenv import load_dotenv

# Try to load .env from the parent NavAI backend directory where GROQ_API_KEY is natively stored,
# or from the local cli_assistant folder first.
load_dotenv()
if not os.getenv("GROQ_API_KEY"):
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

# Fallback: if user didn't have one, this will just crash gracefully when initializing Groq
try:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
except Exception as e:
    client = None

def generate_ai_response(prompt: str) -> str:
    """Takes a natural language prompt and returns an AI-generated concise response using Groq."""
    if not client:
        return "Please configure your GROQ API KEY in the environment variables."
        
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a helpful, voice-based AI assistant. "
                        "Keep your answers extremely concise and direct because they will be read out loud by a Text-to-Speech engine. "
                        "Do NOT use markdown, emojis, asterisks, or formatting. Speak naturally."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_completion_tokens=200
        )
        # Clean out any accidental markdown
        reply = response.choices[0].message.content.strip()
        reply = reply.replace("*", "").replace("#", "").replace("_", "")
        return reply

    except Exception as e:
        print(f"Groq API Error: {e}")
        return "I'm sorry, I encountered an error connecting to my language model."
