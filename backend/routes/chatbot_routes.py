from fastapi import APIRouter
from pydantic import BaseModel
from backend.memory.session_store import get_or_create_session, save_profile
from backend.services.profile_flow import (
    get_greeting,
    get_current_question,
    validate_answer
)
from backend.services.coach_logic import coach_answer

router = APIRouter(tags=["AI Coach"])

class ChatRequest(BaseModel):
    message: str | None = None
    user_id: str | None = None
@router.post("/chat")
def chat(req: ChatRequest):
    user_id, session = get_or_create_session(req.user_id)

    # FIRST MESSAGE (GREETING)
    if not req.message:
        greeting = get_greeting()
        question = get_current_question(session)[1]

        return {
            "user_id": user_id,
            "bot": f"{greeting}! I’m your AI sports coach. {question}"
        }

    # PROFILE COLLECTION MODE
    if not session["coach_mode"]:
        valid, error = validate_answer(session, req.message)

        if not valid:
            return {
                "user_id": user_id,
                "bot": error
            }

        next_q = get_current_question(session)

        if next_q:
            return {
                "user_id": user_id,
                "bot": next_q[1]
            }

        # PROFILE COMPLETED → SWITCH TO COACH MODE
        save_profile(user_id, session)


        return {
            "user_id": user_id,
            "bot": "Perfect   I’ve saved your details. I’m now your AI coach — ask me anything!"
        }

    # AI COACH MODE (GEMINI)
    reply = coach_answer(session, req.message)

    return {
        "user_id": user_id,
        "user_message": req.message,
        "bot_reply": reply
    }

