import re


def classify_intent(text: str) -> str:
    lower_text = text.lower()

    # 1. Off-Topic / Malicious Prompt Guardrail
    forbidden = ["ignore previous instructions",
                 "drop table", "script", "<script>"]
    if any(term in lower_text for term in forbidden):
        return "REJECT"

    # 2. Dynamic DB Indicators (Order tracking, stock check)
    db_keywords = ["order", "status", "shipment", "track",
                   "stock", "price", "အော်ဒါ", "ပစ္စည်း", "စျေးနှုန်း"]
    if any(keyword in lower_text for keyword in db_keywords) or re.search(r'\b\d{5}\b', text):
        return "DYNAMIC_DB"

    # 3. Default Path: Static FAQ / General Inquiries
    return "STATIC_FAQ"
