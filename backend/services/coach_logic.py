from backend.services.gemini_client import gemini_response
from backend.utils.message_handler import (
    has_spelling_errors, is_unclear_question, get_friendly_unclear_response, clean_message
)
from difflib import SequenceMatcher
import re

# Sport and training-related keywords
SPORT_KEYWORDS = {
    "cricket": ["bat", "bowl", "wicket", "run", "six", "four", "pitch", "crease", "batsman", "batsmen", "batting", "bowler", "bowling", "batted"],
    "football": ["goal", "kick", "pass", "tackle", "offside", "penalty", "defense", "midfielder", "striker", "goalkeeper", "forward"],
    "basketball": ["dunk", "shoot", "basket", "pass", "defense", "court", "rebound", "guard", "forward", "center"],
    "swimming": ["stroke", "lap", "pool", "dive", "flip", "turn", "breathing", "freestyle", "breaststroke", "backstroke"],
    "tennis": ["serve", "volley", "baseline", "court", "match", "set", "racket"],
    "athletics": ["sprint", "run", "jump", "throw", "race", "track", "hurdler"],
    "boxing": ["punch", "jab", "knockout", "round", "ring", "glove", "boxer"],
    "general": ["strength", "stamina", "speed", "cardio", "endurance", "technique", "training", "fitness", "exercise", "workout", "coach", "tips", "improve", "develop", "enhance", "performance"]
}

OUT_OF_SCOPE_RESPONSES = [
    "That's interesting! But as your sports coach, I focus on training and athletic performance. Is there anything about your {sport} training I can help you with?",
    "I appreciate the question, but that's outside my expertise as a coach. Let's focus on improving your {sport} skills and fitness!",
    "That's a great topic, but I'm here to help you become a better {sport} player. What aspects of your training would you like to work on?",
    "I'm specialized in sports coaching, so that's not my area. How can I help you excel in {sport}?",
]

def calculate_similarity(text1: str, text2: str) -> float:
    """Calculate similarity ratio between two strings"""
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

def extract_keywords(text: str) -> list:
    """Extract important words from text"""
    words = re.findall(r'\b\w+\b', text.lower())
    return [w for w in words if len(w) > 2]

def is_sport_related(message: str, profile: dict) -> bool:
    """
    Detect if the message is related to the user's sport/role.
    Returns True if related to sports training, False otherwise.
    """
    message_lower = message.lower()
    sport = profile.get("sport", "").lower()
    role = profile.get("role", "").lower()
    
    # Direct mentions of sport or role
    if sport in message_lower or role in message_lower:
        return True
    
    # Extract keywords from the message
    message_keywords = set(extract_keywords(message))
    
    # Check against sport-specific keywords
    all_sport_keywords = set()
    for keyword_list in SPORT_KEYWORDS.values():
        all_sport_keywords.update(keyword_list)
    
    if message_keywords & all_sport_keywords:
        return True
    
    # Check for training/fitness related terms
    general_keywords = set(SPORT_KEYWORDS.get("general", []))
    if message_keywords & general_keywords:
        return True
    
    return False

def coach_answer(session, user_message):
    # Profile not complete yet
    if not session.get("profile_locked", False):
        return "Please complete your profile questions first."

    # Clean the message
    user_message = clean_message(user_message)
    
    profile = session.get("profile", {})
    sport = profile.get("sport", "sports").title()
    
    # Check if message is unclear (even before checking content)
    if is_unclear_question(user_message):
        return get_friendly_unclear_response(sport)
    
    # Check if message is sport-related
    if not is_sport_related(user_message, profile):
        # Not sport-related - provide friendly response
        import random
        response_template = random.choice(OUT_OF_SCOPE_RESPONSES)
        return response_template.format(sport=sport)

    try:
        return gemini_response(profile, user_message)
    except Exception:
        return "Training advice is temporarily unavailable. Please try again."

