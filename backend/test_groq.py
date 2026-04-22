from groq import Groq
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
print("API Key exists?", bool(api_key))

if api_key:
    client = Groq(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": "Say 'Hello, API works'"}],
            max_tokens=20
        )
        print("✅ Groq response:", response.choices[0].message.content)
    except Exception as e:
        print("❌ Groq error:", e)
else:
    print("❌ GROQ_API_KEY not found in .env")