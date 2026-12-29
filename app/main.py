from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

from app.sanitizer import sanitize_and_normalize
from app.router import classify_intent
from app.services import process_chat_query

app = FastAPI(title="Northwind Local AI Assistant")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    intent: str
    language: str
    response: str


def detect_language(text: str) -> str:
    """Helper to detect if input contains Myanmar characters or English."""
    if any("\u1000" <= char <= "\u109F" for char in text):
        return "my"
    return "en"


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    x_customer_id: Optional[str] = Header(
        default="ALFKI"
    )  # Simulated logged-in Customer ID
):
    # 1. Guardrail & Sanitization
    user_text = sanitize_and_normalize(request.message)
    lang = detect_language(user_text)

    # 2. Intent Routing
    intent = classify_intent(user_text)
    if intent == "REJECT":
        raise HTTPException(status_code=400, detail="Invalid request payload.")

    # 3. Service Processing
    response_text = await process_chat_query(
        user_text=user_text,
        lang=lang,
        intent=intent,
        customer_id=x_customer_id
    )

    return ChatResponse(
        intent=intent,
        language=lang,
        response=response_text
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
