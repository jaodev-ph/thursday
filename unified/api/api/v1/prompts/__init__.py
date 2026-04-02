from .intent import get_intent_config
import string
from typing import List, Dict
from logging import getLogger
log = getLogger('thursday.api.v1.prompts')
def format_entry(intent: str, metadata: Dict) -> str:
    """
    Format a single entry for the given intent.
    Missing fields are skipped for compactness.
    """
    log.info('metadata: %s', metadata)
    cfg = get_intent_config(intent)
    context_format = cfg["context_format"]

    # 1️⃣ Extract placeholders dynamically
    fields = [fname for _, fname, _, _ in string.Formatter().parse(context_format) if fname]

    # 2️⃣ Fill missing fields with defaults
    safe_metadata = {}
    for f in fields:
        if f == "score":
            safe_metadata[f] = float(metadata.get(f, 0.0))
        elif f in ["price", "rating"]:
            safe_metadata[f] = metadata.get(f, 0)
        else:
            safe_metadata[f] = metadata.get(f, "N/A")  # empty string if missing

    # 3️⃣ Format string safely
    formatted = context_format.format(**safe_metadata)

    # 4️⃣ Remove empty fields (compact)
    return " | ".join(part for part in formatted.split(" | ") if part.strip())

def build_prompt(query: str, entries: List[Dict], intent: str) -> str:
    """
    Build a token-efficient prompt for any intent.
    """
    cfg = get_intent_config(intent)
    if not cfg:
        raise ValueError(f"Unknown intent '{intent}'")

    # Compact context for all entries
    context = "\n".join(format_entry(intent, e) for e in entries)

    # Compress rules into single line for token efficiency
    rules = cfg.get("rules", "")
    rules = " ".join(r.strip("- ") for r in rules.splitlines())

    prompt = f"""Intent:{intent}
Q:{query}
Context:
{context}
Instructions: {rules}
- Use only the context; no new facts.
- If info missing: I don't have that information.
- Keep answers concise.

Answer:"""
    return prompt