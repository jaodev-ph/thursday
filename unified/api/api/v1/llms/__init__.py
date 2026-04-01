from . import gemini, openai

LLM_REGISTRY = {
    "gemini": gemini.Gemini,
    "openai": openai.OpenAI,
}

def get_llm(name: str, **kwargs):
    """
    Return an LLM provider instance by name.

    Extra keyword arguments are passed through to that provider's constructor, so
    the chat model is chosen per call (dynamic). Parameter names match each class
    (e.g. Gemini uses ``model_name=``, OpenAI uses ``model=``).

    Examples::

        get_llm("gemini", model_name="gemini-2.5-flash-lite", temperature=0)
        get_llm("openai", model="gpt-4o-mini", temperature=0)

        # From a request body (optional field):
        # model_name = args.get("model_name") or "gemini-2.5-flash"
        # get_llm("gemini", model_name=model_name)
    """
    if name not in LLM_REGISTRY:
        raise ValueError(f"Unknown LLM provider: {name}")
    cls = LLM_REGISTRY[name]
    return cls(**kwargs)
