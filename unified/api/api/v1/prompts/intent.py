INTENT_CONFIG = {
    "product": {
        "rules": """
- Highlight product name and price
- If asked for best sellers, prioritize best_seller = true
- If multiple, rank by rating
- Mention stock availability if relevant
""",
        "context_format": "{name} | ₱{price} | ⭐{rating} | BestSeller={best_seller} | Score={score:.4f}"
    },
    "services": {
        "rules": """
        - Include service name, price, and duration; prioritize best_seller if requested; rank by rating; include availability when relevant
""",
        "context_format": "{name} | ₱{price} | ⭐{rating} | BestSeller={best_seller} | Score={score:.4f}"
    }
}

def get_intent_config(intent: str) -> dict:
    """
    Get the configuration for a specific intent.
    """
    return INTENT_CONFIG.get(intent, {})