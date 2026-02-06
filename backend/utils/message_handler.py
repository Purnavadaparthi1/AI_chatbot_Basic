"""
Message handling utilities for intelligent user input processing.
Handles spelling mistakes, unclear questions, and context awareness.
"""

import re
from difflib import SequenceMatcher

def has_spelling_errors(text: str) -> bool:
    """
    Detect if text likely contains spelling errors.
    Looks for words with unusual character patterns.
    """
    words = text.split()
    misspelled_count = 0
    
    for word in words:
        # Skip very short words and proper nouns
        if len(word) < 3 or word[0].isupper():
            continue
        
        # Check for repeated characters (typo indicator)
        if re.search(r'(.)\1{2,}', word):
            misspelled_count += 1
        
        # Check for consonant clusters that are unusual
        if re.search(r'[bcdfghjklmnprstvwxyz]{4,}', word):
            misspelled_count += 1
    
    return misspelled_count > 0

def is_unclear_question(text: str) -> bool:
    """
    Detect if the question is unclear or incoherent.
    """
    # Very short messages
    if len(text.strip()) < 3:
        return True
    
    # Mostly gibberish (lots of non-word characters)
    word_char_ratio = sum(1 for c in text if c.isalnum() or c.isspace()) / len(text)
    if word_char_ratio < 0.7:
        return True
    
    return False

def get_friendly_unclear_response(sport: str) -> str:
    """
    Generate a friendly response for unclear questions.
    """
    responses = [
        f"I'm not quite sure what you mean. Could you rephrase that? I'm here to help with your {sport} training!",
        f"That's a bit unclear to me. Can you explain that differently? I'm your {sport} coach, ready to help!",
        f"Sorry, I didn't quite catch that. Could you try again? I want to give you the best advice for your {sport} game!",
        f"Hmm, I'm having trouble understanding. Can you ask that in a different way? Let's focus on improving your {sport} skills!"
    ]
    import random
    return random.choice(responses)

def clean_message(text: str) -> str:
    """
    Clean and normalize user message.
    """
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Preserve the original for spelling/grammar tolerance
    return text

def extract_main_topic(text: str) -> str:
    """
    Extract the main topic/question from the message.
    """
    # Remove question marks and extra punctuation
    text = text.replace('?', '').replace('!', '').strip()
    return text
