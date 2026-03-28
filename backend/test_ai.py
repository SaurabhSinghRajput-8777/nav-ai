import httpx
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def test_groq():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        print("Error: No GROQ_API_KEY found")
        return

    print(f"Testing Groq API with key: {api_key[:10]}...")
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "user", "content": "Hello, say 'AI is working'"}],
                },
            )
            if response.status_code == 200:
                print("Success:", response.json()["choices"][0]["message"]["content"])
            else:
                print(f"Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"Exception: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_groq())
