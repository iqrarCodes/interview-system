import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def analyze_text_confidence(text):
    """
    Uses Groq LLM to score answer confidence (0-100) based on:
    - clarity
    - structure
    - confidence
    - relevance
    """
    if not text or len(text.strip()) < 10:
        return 30

    prompt = f"""
Evaluate this interview answer:

"{text}"

Score (0-100) based on:
- clarity (20 points)
- structure (20 points)
- confidence (40 points)
- relevance (20 points)

Return only the number (0-100).
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=10
        )
        score_text = response.choices[0].message.content.strip()
        # Extract number from response
        import re
        numbers = re.findall(r'\d+', score_text)
        if numbers:
            score = int(numbers[0])
            return min(100, max(0, score))
        else:
            return 50
    except Exception as e:
        print(f"Text confidence error: {e}")
        return 50