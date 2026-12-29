import httpx
from app.config import settings
from app.embeddings import generate_embedding
from app.database import (
    search_semantic_cache,
    save_to_semantic_cache,
    query_customer_orders
)


async def call_ollama(prompt: str, system_prompt: str) -> str:
    """Calls local Ollama API running Qwen 2.5"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": settings.OLLAMA_MODEL,
                "system": system_prompt,
                "prompt": prompt,
                "stream": False
            }
        )
        return response.json().get("response", "").strip()


async def process_chat_query(user_text: str, lang: str, intent: str, customer_id: str | None = None) -> str:
    query_vector = generate_embedding(user_text)

    # -------------------------------------------------------------
    # PATH A: STATIC FAQ
    # -------------------------------------------------------------
    if intent == "STATIC_FAQ":
        cached_response = search_semantic_cache(query_vector)
        if cached_response:
            return f"[CACHE] {cached_response}"

        system_prompt = (
            "You are a helpful e-commerce customer support bot. "
            "Reply directly and concisely in polite Myanmar language if user asks in Myanmar, else English."
        )
        llm_response = await call_ollama(user_text, system_prompt)

        save_to_semantic_cache(
            query_text=user_text,
            query_vector=query_vector,
            response_text=llm_response,
            intent=intent,
            language=lang
        )
        return llm_response

    # -------------------------------------------------------------
    # PATH B: DYNAMIC DB (Customer Order Queries)
    # -------------------------------------------------------------
    elif intent == "DYNAMIC_DB":
        # Fetch order history if customer_id is provided
        db_records = query_customer_orders(customer_id) if customer_id else []

        if db_records:
            system_prompt = (
                "You are a helpful customer support bot for an online store.\n"
                f"Customer Order History: {db_records}\n\n"
                "Instructions:\n"
                "1. Answer the user's specific question using their order details above.\n"
                "2. Do NOT disclose details of other customers.\n"
                "3. Respond in polite Myanmar if the user wrote in Myanmar, else English."
            )
        else:
            system_prompt = (
                "You are a customer support bot.\n"
                "We do not have order data or a valid Customer ID for this user yet.\n\n"
                "Instructions:\n"
                "1. Politely ask the customer to provide their Customer ID or Order ID so you can look up their details.\n"
                "2. Respond in polite Myanmar if the user wrote in Myanmar, else English."
            )

        llm_response = await call_ollama(f"User asked: {user_text}", system_prompt)
        return llm_response

    return "I'm sorry, I couldn't process that request."
