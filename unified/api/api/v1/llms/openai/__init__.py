from langchain_openai import ChatOpenAI, OpenAIEmbeddings
import os
from typing import Any, Dict
from logging import getLogger

log = getLogger("api.v1.llms.openai")

MODELS = {
    "gpt-4o": {"description": "GPT-4o"},
    "gpt-4o-mini": {"description": "GPT-4o Mini"},
    "gpt-4": {"description": "GPT-4"},
    "gpt-3.5-turbo": {"description": "GPT-3.5 Turbo"},
}

EMBEDDING_MODELS = {
    "text-embedding-3-large": {"description": "Text Embedding 3 Large"},
    "text-embedding-3-small": {"description": "Text Embedding 3 Small"},
}


class OpenAI:
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        embedding_model: str = "text-embedding-3-small",
        temperature: float = 0.7,
    ):
        self.model = model
        self.embedding_model = embedding_model
        self.temperature = temperature
        self.models = MODELS
        self.embedding_models = EMBEDDING_MODELS
        log.info("OpenAI initialized: model=%s embedding_model=%s", model, embedding_model)

    def chat(self, content: str) -> Dict[str, Any]:
        if not content:
            raise ValueError("content is empty")
        chat = ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            api_key=os.getenv("OPENAI_API_KEY"),
        )
        response = chat.invoke(content)
        return {
            "response": response.content,
            "usage": getattr(response, "usage", None),
        }

    def embedding(self) -> OpenAIEmbeddings:
        return OpenAIEmbeddings(model=self.embedding_model)
