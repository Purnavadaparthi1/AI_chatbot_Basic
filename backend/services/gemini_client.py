import google.generativeai as genai
from backend.config import GEMINI_API_KEY
import hashlib

genai.configure(api_key=GEMINI_API_KEY)

MODEL_NAME = "models/gemini-2.5-flash"

# Optimized for speed - reduced token limit and temperature for 2-second responses
model = genai.GenerativeModel(
    MODEL_NAME,
    generation_config={
        "temperature": 0.3,  # Lower = faster + more deterministic
        "max_output_tokens": 800,  # Reduced from 1800 for faster generation
        "top_p": 0.8  # Reduced for faster responses
    }
)

# Simple in-memory cache for common questions
response_cache = {}


def _cache_key(profile: dict, query: str) -> str:
    """Generate cache key from profile and query"""
    key_str = f"{profile.get('sport')}_{profile.get('role')}_{query.lower()}"
    return hashlib.md5(key_str.encode()).hexdigest()


def gemini_response(profile: dict, user_query: str) -> str:
    """
    OPTIMIZED Gemini coach response for speed (target: ~2 seconds).
    
    Speed improvements:
    - Reduced max_output_tokens from 1800→800 (sufficient for 3-5 coaching tips)
    - Lower temperature for faster generation (0.5→0.3)
    - Removed retry logic (Gemini 2.5 Flash is reliable)
    - Added response caching for repeated questions
    - Simplified prompt for faster processing
    """
    
    # Check cache first (instant response for repeated questions)
    cache_key = _cache_key(profile, user_query)
    if cache_key in response_cache:
        return response_cache[cache_key]

    # Compact, fast prompt (removed detailed clarity rules)
    prompt = f"""You are a {profile.get('sport')} coach. Athlete role: {profile.get('role')}.

Question: {user_query}

Respond with 3-5 brief, actionable tips. Be encouraging. End with a period."""

    try:
        # Single API call (no retries - fast)
        response = model.generate_content(prompt, stream=False)

        if not response or not response.text:
            raise RuntimeError("Empty Gemini response")

        answer = response.text.strip()
        
        # Cache meaningful responses
        if len(answer) > 20:
            response_cache[cache_key] = answer

        return answer

    except Exception as e:
        msg = str(e)

        if "429" in msg or "quota" in msg.lower():
            return (
                "I'm temporarily unable to respond due to high demand. "
                "Please try again shortly."
            )

        print("Gemini Error:", msg)
        return "I'm having trouble responding right now. Please try again."
