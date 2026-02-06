import uuid

# Active in-memory chat sessions
active_sessions = {}

# Saved completed athlete profiles
saved_profiles = {}


def get_or_create_session(user_id: str | None = None):
    """
    Returns existing session if user_id exists,
    otherwise creates a new session with defaults.
    """
    # Existing session
    if user_id and user_id in active_sessions:
        return user_id, active_sessions[user_id]

    # Create new session
    user_id = str(uuid.uuid4())

    active_sessions[user_id] = {
        "user_id": user_id,
        "profile": {},              # Collected athlete details
        "step": 0,                  # Question index
        "completed": False,         # Profile filled or not
        "coach_mode": False,        # AI coach enabled
        "profile_locked": False,    # Prevent re-validation
        "history": []               # Optional: chat history
    }

    return user_id, active_sessions[user_id]


def save_profile(user_id: str, session: dict):
    """
    Locks and saves the completed athlete profile.
    """

    session["completed"] = True
    session["coach_mode"] = True
    session["profile_locked"] = True

    # Persist profile
    saved_profiles[user_id] = session["profile"].copy()

    return saved_profiles[user_id]
