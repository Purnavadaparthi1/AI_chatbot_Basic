from datetime import datetime
from difflib import SequenceMatcher

# Aliases for common terminology variations
ROLE_ALIASES = {
    "bowling": "bowler",
    "batsmen": "batsman",
    "wicket-keeper": "wicket keeper",
    "wicketkeeper": "wicket keeper",
    "openingbatsman": "opening batsman",
    "middleorderbatsman": "middle order batsman",
    "fastbowler": "fast bowler",
    "spinbowler": "spin bowler",
    "allrounder": "all rounder",
    "centerback": "center back",
    "fullback": "full back",
    "defensivemidfielder": "defensive midfielder",
    "attackingmidfielder": "attacking midfielder",
    "pointguard": "point guard",
    "shootingguard": "shooting guard",
    "smallforward": "small forward",
    "powerforward": "power forward",
    "outsidehitter": "outside hitter",
    "middleblocker": "middle blocker",
    "centreblocker": "centre blocker",
    "oppositionhitter": "opposite hitter",
    "weighttraining": "weight training",
    "strengthtraining": "strength training",
    "functionaltraining": "functional training",
    "middledistancerunner": "middle distance runner",
    "longdistancerunner": "long distance runner",
    "marathonrunner": "marathon runner",
    "individualmedley": "individual medley",
    "mixedmartialarts": "mixed martial arts",
    "roadcycling": "road cycling",
    "trackcycling": "track cycling",
    "mountainbiking": "mountain biking",
    "grecoromam": "greco-roman",
}

SPORT_ROLES = {

    # Cricket
    "cricket": [
        "batsman",
        "bowler",
        "all rounder",
        "all-rounder",
        "wicket keeper",
        "wicket-keeper",
        "opening batsman",
        "middle order batsman",
        "fast bowler",
        "spin bowler"
    ],

    # Football (Soccer)
    "football": [
        "goalkeeper",
        "defender",
        "center back",
        "full back",
        "midfielder",
        "defensive midfielder",
        "attacking midfielder",
        "winger",
        "forward",
        "striker"
    ],

    # Badminton
    "badminton": [
        "singles",
        "doubles",
        "mixed doubles"
    ],

    # Basketball
    "basketball": [
        "point guard",
        "shooting guard",
        "small forward",
        "power forward",
        "center"
    ],

    #  Volleyball
    "volleyball": [
        "setter",
        "outside hitter",
        "middle blocker",
        "centre blocker",
        "opposite hitter",
        "attacker",
        "libero",
        "defence",
        "defencer"
    ],

    #  Hockey (Field Hockey)
    "hockey": [
        "goalkeeper",
        "defender",
        "midfielder",
        "forward"
    ],

    # Tennis
    "tennis": [
        "singles",
        "doubles"
    ],

    # Table Tennis
    "table tennis": [
        "singles",
        "doubles"
    ],

    # Gym / Fitness
    "gym": [
        "weight training",
        "strength training",
        "bodybuilding",
        "crossfit",
        "functional training"
    ],

    # Athletics / Running
    "athletics": [
        "sprinter",
        "middle distance runner",
        "long distance runner",
        "marathon runner",
        "hurdler",
        "jumper",
        "thrower"
    ],

    # Swimming
    "swimming": [
        "freestyle",
        "backstroke",
        "breaststroke",
        "butterfly",
        "individual medley"
    ],

    # Martial Arts (Generic)
    "martial arts": [
        "karate",
        "taekwondo",
        "judo",
        "kung fu",
        "mixed martial arts",
        "mma"
    ],

    # Boxing
    "boxing": [
        "lightweight",
        "welterweight",
        "middleweight",
        "heavyweight"
    ],

    # Wrestling
    "wrestling": [
        "freestyle",
        "greco-roman"
    ],

    #  Cycling
    "cycling": [
        "road cycling",
        "track cycling",
        "mountain biking"
    ],

    # Archery
    "archery": [
        "recurve",
        "compound",
        "barebow"
    ],

    # Kabaddi
    "kabaddi": [
        "raider",
        "defender",
        "all rounder",
        "all-rounder"
    ],

    #  Kho-Kho
    "kho kho": [
        "chaser",
        "defender"
    ]
}


# Text number mappings
TEXT_NUMBERS = {
    # Single digits
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    
    # Teens
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    
    # Tens
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    
    # Hundreds
    "hundred": 100, "thousand": 1000,
}

QUESTIONS = [
    ("sport", "Which sport do you play?",
     lambda x, s=None: x.lower() in SPORT_ROLES),

    ("role", "What is your role/position?",
     lambda x, s: x.lower() in SPORT_ROLES.get(s["profile"]["sport"], [])),

    ("age", "What is your age?",
     lambda x, s=None: x.isdigit() and 10 <= int(x) <= 60),

    ("height", "Your height in cm?",
     lambda x, s=None: x.isdigit()),

    ("weight", "Your weight in kg?",
     lambda x, s=None: x.isdigit()),

    ("fitness_level", "Fitness level (Beginner / Intermediate / Pro)?",
     lambda x, s=None: x.lower() in ["beginner", "intermediate", "pro"]),

    ("goals", "What are your goals? (stamina, strength, speed)",
     lambda x, s=None: len(x.strip()) > 2)
]


def text_to_number(text: str) -> int | None:
    """
    Convert text representation of numbers to digits.
    Examples: "twenty six" -> 26, "thirty" -> 30, "one hundred" -> 100
    Handles spelling mistakes with fuzzy matching.
    """
    text = text.lower().strip()
    
    # If already a number, return as int
    if text.isdigit():
        return int(text)
    
    def find_closest_number(word: str, threshold: float = 0.60) -> int | None:
        """Find closest matching number word using fuzzy matching"""
        best_match = None
        best_ratio = threshold
        
        for num_word, num_value in TEXT_NUMBERS.items():
            ratio = SequenceMatcher(None, word.lower(), num_word.lower()).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_match = num_value
        
        return best_match
    
    # Handle simple single text numbers
    if text in TEXT_NUMBERS:
        return TEXT_NUMBERS[text]
    
    # Try fuzzy match for single word (handles "twent" -> "twenty")
    single_match = find_closest_number(text)
    if single_match is not None:
        return single_match
    
    # Handle compound numbers like "twenty six", "thirty five", etc.
    parts = text.split()
    
    if len(parts) == 2:
        first, second = parts[0], parts[1]
        
        # Try direct match first
        first_num = TEXT_NUMBERS.get(first)
        second_num = TEXT_NUMBERS.get(second)
        
        # If direct match failed, try fuzzy matching with lower threshold
        if first_num is None:
            first_num = find_closest_number(first, threshold=0.60)
        if second_num is None:
            second_num = find_closest_number(second, threshold=0.60)
        
        # If both matched
        if first_num is not None and second_num is not None:
            # If first is a multiple of 10 (20, 30, etc) and second is single digit
            if first_num >= 20 and first_num % 10 == 0 and second_num < 10:
                return first_num + second_num
    
    elif len(parts) == 3:
        # Handle "one hundred twenty six" or "one hundred and twenty six"
        first, second, third = parts[0], parts[1], parts[2]
        
        # Remove "and" if present
        if second == "and":
            if len(parts) >= 3:
                second = parts[2] if len(parts) > 2 else None
                third = parts[3] if len(parts) > 3 else None
        
        # Try direct match first
        first_num = TEXT_NUMBERS.get(first)
        
        # If direct match failed, try fuzzy matching
        if first_num is None:
            first_num = find_closest_number(first, threshold=0.70)
        
        # Check for "hundred" with fuzzy matching
        if second.lower() in ["hundred", "humdred", "hundrd"]:
            is_hundred = True
        else:
            # Try fuzzy match for "hundred"
            hundred_ratio = SequenceMatcher(None, second.lower(), "hundred").ratio()
            is_hundred = hundred_ratio > 0.70
        
        if is_hundred:
            # Try to match third part
            third_num = TEXT_NUMBERS.get(third)
            if third_num is None:
                third_num = find_closest_number(third, threshold=0.60)
            
            if first_num is not None and third_num is not None:
                base = first_num * 100
                return base + third_num
            elif first_num is not None:
                return first_num * 100
    
    elif len(parts) >= 4:
        # Handle "one hundred and twenty six" (4+ parts)
        first = parts[0]
        
        # Try direct match first
        first_num = TEXT_NUMBERS.get(first)
        if first_num is None:
            first_num = find_closest_number(first, threshold=0.70)
        
        # Check for "hundred" with fuzzy matching
        is_hundred = parts[1].lower() in ["hundred", "humdred", "hundrd"]
        if not is_hundred:
            hundred_ratio = SequenceMatcher(None, parts[1].lower(), "hundred").ratio()
            is_hundred = hundred_ratio > 0.70
        
        if is_hundred:
            # Skip "and" if present
            start_idx = 2
            if start_idx < len(parts) and parts[start_idx].lower() == "and":
                start_idx = 3
            
            # Try to get the remaining number
            if start_idx < len(parts):
                remaining = " ".join(parts[start_idx:])
                remaining_num = text_to_number(remaining)
                
                if first_num is not None and remaining_num is not None:
                    return first_num * 100 + remaining_num
                elif first_num is not None:
                    return first_num * 100
    
    return None


def fuzzy_match(user_input: str, valid_options: list, threshold: float = 0.75) -> tuple[bool, str]:
    """
    Fuzzy match user input against valid options with alias support.
    Returns (is_match, matched_value)
    """
    user_clean = user_input.lower().strip().replace(" ", "").replace("-", "")
    
    # Check alias mapping first
    if user_clean in ROLE_ALIASES:
        normalized = ROLE_ALIASES[user_clean]
        if normalized in valid_options:
            return True, normalized
    
    # Check for direct match
    if user_input.lower() in valid_options:
        return True, user_input.lower()
    
    # Fuzzy matching - find closest match
    best_match = None
    best_ratio = threshold
    
    for option in valid_options:
        # Clean both strings for comparison
        option_clean = option.replace(" ", "").replace("-", "").lower()
        ratio = SequenceMatcher(None, user_clean, option_clean).ratio()
        
        if ratio > best_ratio:
            best_ratio = ratio
            best_match = option
    
    if best_match:
        return True, best_match
    
    return False, None


def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning, champ! Ready to kick off the day strong?"
    elif hour < 17:
        return "Good afternoon, player! Keep the momentum going."
    return "Good evening! Let's wrap up the day with strength and style."

def get_current_question(session):
    if session["step"] < len(QUESTIONS):
        return QUESTIONS[session["step"]]
    return None

def validate_answer(session, answer):
    key, question, validator = QUESTIONS[session["step"]]

    # Special handling for sport validation with fuzzy matching
    if key == "sport":
        valid_sports = list(SPORT_ROLES.keys())
        is_match, matched_sport = fuzzy_match(answer, valid_sports, threshold=0.70)
        
        if is_match:
            session["profile"][key] = matched_sport
            session["step"] += 1
            
            if session["step"] == len(QUESTIONS):
                session["completed"] = True
            
            return True, None
        else:
            return (
                False,
                f"I didn't catch that sport. {question}"
            )

    # Special handling for role validation with fuzzy matching
    if key == "role" and "sport" in session.get("profile", {}):
        valid_roles = SPORT_ROLES.get(session["profile"]["sport"], [])
        is_match, matched_role = fuzzy_match(answer, valid_roles, threshold=0.70)
        
        if is_match:
            session["profile"][key] = matched_role
            session["step"] += 1
            
            if session["step"] == len(QUESTIONS):
                session["completed"] = True
            
            return True, None
        else:
            return (
                False,
                f"I didn't catch that role. {question}"
            )

    # Special handling for numeric fields (age, height, weight)
    if key in ["age", "height", "weight"]:
        # Try to convert text number to digit
        numeric_value = text_to_number(answer)
        
        if numeric_value is not None:
            # Convert back to string for storage/validation
            answer = str(numeric_value)
        
        # Validate the numeric answer
        try:
            is_valid = validator(answer, session)
        except Exception:
            is_valid = False
        
        if not is_valid:
            return (
                False,
                f"This doesn't refer to this question. {question}"
            )
        
        session["profile"][key] = answer
        session["step"] += 1
        
        if session["step"] == len(QUESTIONS):
            session["completed"] = True
        
        return True, None

    try:
        is_valid = validator(answer, session)
    except Exception:
        is_valid = False

    if not is_valid:
        return (
            False,
            f"This doesn't refer to this question. {question}"
        )

    session["profile"][key] = answer.lower()
    session["step"] += 1

    if session["step"] == len(QUESTIONS):
        session["completed"] = True

    return True, None

