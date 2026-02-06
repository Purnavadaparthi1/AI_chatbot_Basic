from fastapi import FastAPI
from backend.routes.chatbot_routes import router

app = FastAPI(title="NUI Sports AI Coach")

app.include_router(router)

@app.get("/")
def health():
    return {"status": "Running"}
