# Quick Reference - Enhanced Chatbot Features

## What Was Added

### 1. Smart Input Handling
- **Fuzzy Matching**: "crickt" → "cricket", "bowling" → "bowler"
- **Spelling Tolerance**: AI understands context even with typos
- **Alias Support**: Maps common variations to standard terms

### 2. Content Filtering
- **Sport-Related Detection**: Only answers training-related questions
- **Out-of-Scope Handling**: Friendly response for non-sports questions
- **Unclear Input Detection**: Asks user to clarify when needed

### 3. User-Friendly Responses
```python
# Out-of-Scope Question
User: "What's your favorite movie?"
Bot:  "That's interesting! But as your sports coach, I focus on 
       training and athletic performance. Is there anything about 
       your cricket training I can help you with?"

# Unclear Message
User: "xyz123abc"
Bot:  "I'm not quite sure what you mean. Could you rephrase that? 
       I'm here to help with your cricket training!"

# Sport-Related with Spelling Errors
User: "how shuld i imprve my bowlig?"
Bot:  Understands and provides detailed bowling improvement advice
```

---

## Files Structure

```
backend/
├── config.py (system prompt)
├── main.py (FastAPI app)
├── memory/
│   └── session_store.py (user sessions)
├── routes/
│   └── chatbot_routes.py (API endpoints)
├── services/
│   ├── coach_logic.py (content filtering + routing)
│   ├── gemini_client.py (AI coach integration)
│   └── profile_flow.py (fuzzy matching for profile)
└── utils/
    └── message_handler.py (message utilities)
```

---

## Key Components

### Profile Flow (`profile_flow.py`)
- Fuzzy matching for sports and roles
- 70% similarity threshold
- Alias mapping for terminology variations

### Coach Logic (`coach_logic.py`)
- Sport-related content detection
- Keyword-based filtering
- Random friendly response selection
- Integrates with message handler

### Message Handler (`message_handler.py`)
- Unclear message detection
- Spelling error detection
- Message cleaning
- Friendly response generation

### Gemini Client (`gemini_client.py`)
- Enhanced system prompt with clarity rules
- Handles spelling/grammar tolerance
- Uncertain question guidance

---

## Configuration Options

### Fuzzy Matching Threshold
```python
fuzzy_match(user_input, valid_options, threshold=0.70)
```
- Increase to be stricter
- Decrease to be more lenient

### Sport Keywords
Add more in `coach_logic.py`:
```python
SPORT_KEYWORDS = {
    "cricket": ["bat", "bowl", "wicket", ...],
    "your_sport": ["keyword1", "keyword2", ...],
}
```

### Out-of-Scope Responses
Add more templates in `coach_logic.py`:
```python
OUT_OF_SCOPE_RESPONSES = [
    "Template 1 with {sport}",
    "Template 2 with {sport}",
]
```

---

## Testing the Features

### Test Fuzzy Matching
```python
from backend.services.profile_flow import fuzzy_match, SPORT_ROLES

valid_sports = list(SPORT_ROLES.keys())
is_match, matched = fuzzy_match("crickt", valid_sports, threshold=0.70)
# Output: (True, 'cricket')
```

### Test Sport Detection
```python
from backend.services.coach_logic import is_sport_related

profile = {"sport": "cricket", "role": "bowler"}
is_related = is_sport_related("How to improve bowling?", profile)
# Output: True
```

### Test Coach Response
```python
from backend.services.coach_logic import coach_answer

session = {
    "profile": {"sport": "cricket", "role": "bowler"},
    "profile_locked": True,
}

response = coach_answer(session, "What about batting?")
# Output: Detailed AI coaching response
```

---

## User Experience Flow

```
START
  ↓
[Profile Questions with Fuzzy Matching]
  - Sport (with typo tolerance: "crickt" → "cricket")
  - Role (with variation handling: "bowling" → "bowler")
  - Age, Height, Weight, Fitness Level, Goals
  ↓
[Profile Complete - Coach Mode Activated]
  ↓
User asks question
  ↓
Is message unclear? → Ask to clarify
  ↓
Is message out-of-scope? → Friendly redirect
  ↓
Is message sports-related? → Send to AI Coach
  ↓
AI Coach provides detailed training advice
  ↓
LOOP back to accept new questions
```

---

## Examples

### Example 1: Typo in Sport Name
```
User:   "I play crickt"
System: Fuzzy match detects it as "cricket" ✓
Bot:    "What is your role/position?" (proceeds normally)
```

### Example 2: Terminology Variation
```
User:   "I'm a bowling player"
System: Alias maps "bowling" to "bowler" ✓
Bot:    Profile complete - "I'm now your AI coach!"
```

### Example 3: Out-of-Scope Question
```
User:   "Tell me a joke"
System: No sports keywords detected
Bot:    "That's great, but I focus on cricket training. 
         How can I help you become a better player?"
```

### Example 4: Unclear Input
```
User:   "zzzzxxx"
System: Detected as gibberish (high special char ratio)
Bot:    "I'm not quite sure what you mean. Could you rephrase that?"
```

### Example 5: Spelling Mistakes in Question
```
User:   "how shuld i imprve my spd in bowlig"
System: Detects spelling errors, sends to AI with hints
Bot:    AI understands intent → "Here are 5 ways to increase 
         your bowling speed..."
```

---

## Troubleshooting

### Issue: Server won't start
**Solution**: Check imports with `python -c "from backend.routes.chatbot_routes import router"`

### Issue: Fuzzy matching too strict
**Solution**: Lower threshold in `profile_flow.py` validate_answer(): 
```python
fuzzy_match(answer, valid_roles, threshold=0.65)  # Was 0.70
```

### Issue: Fuzzy matching too lenient
**Solution**: Raise threshold:
```python
fuzzy_match(answer, valid_roles, threshold=0.75)  # Was 0.70
```

### Issue: Sports questions being marked out-of-scope
**Solution**: Add keywords to `SPORT_KEYWORDS` in `coach_logic.py`

---

## Performance Notes

- Fuzzy matching: O(n) where n = number of valid options
- Keyword extraction: O(m) where m = words in message
- Sport detection: Efficient (set intersection operation)
- No network calls until coach response needed

---

## Future Improvements

- [ ] Machine learning for better unclear detection
- [ ] User feedback loop to improve matching
- [ ] Caching of fuzzy matches
- [ ] Multi-language support
- [ ] Sport-specific nutrition advice
- [ ] Performance metrics tracking
