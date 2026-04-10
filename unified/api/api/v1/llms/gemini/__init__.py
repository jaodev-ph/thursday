from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
import os
from typing import Any, Dict
from logging import getLogger
# from api.v1.classes.chroma_db import ChromaDB
from api.v1.classes.pgvector_db import PGVectorDB
log = getLogger("api.v1.llms.gemini")
from api.v1.ext import abort
from thursday.models.usage import Usage
from api.v1.prompts import build_prompt
from api.v1.prompts.intent import INTENT_CONFIG

MODELS = {
    "gemini-2.5-flash-lite": {"description": "Gemini 2.5 Flash-Lite"},
    "gemini-2.5-flash": {"description": "Gemini 2.5 Flash"},
    "gemini-2.5-pro": {"description": "Gemini 2.5 Pro"},
    "gemini-2.5-pro-exp": {"description": "Gemini 2.5 Pro Exp"},
    "gemini-2.0-flash-lite": {"description": "Gemini 2.0 Flash-Lite"},
    "gemini-2.0-flash-pro": {"description": "Gemini 2.0 Flash-Pro"},
}

EMBEDDING_MODELS = {
    "gemini-2.5-flash-lite": {"description": "Gemini 2.5 Flash-Lite"},
}


class Gemini:
    def __init__(
            self,
            model_name: str = "gemini-2.5-flash",
            embedding_model: str = "models/gemini-embedding-001",
            temperature: float = 0.7,
        ):
        self.model_name = model_name
        self.embedding_model = embedding_model
        self.models = MODELS
        self.embedding_models = EMBEDDING_MODELS
        self.model = ChatGoogleGenerativeAI(
                model=model_name,
                temperature=temperature
        )
        self.embedding = GoogleGenerativeAIEmbeddings(
            model=embedding_model,
        )
        log.info("Gemini initialized: model=%s embedding_model=%s", model_name, embedding_model)

    def chat(self, content: str) -> Dict[str, Any]:
        try:
            if not content:
                raise ValueError("content is empty")
            response = self.model.invoke(content)
            usage = Usage.create({
                "tenant_id": None,
                "conversation_id": None,
                "message_id": None,
                "provider": "gemini",
                "model": self.model_name,
                "type": "chat",
                "usage": getattr(response, "usage_metadata", None),
            })
            log.info('usage: %s', usage)
            return {
                "response": response.content,
                "usage": getattr(response, "usage_metadata", None),
            }
        except Exception as e:
            log.info('error: %s', str(e))
            return abort(429, message=f"An unexpected error occurred in Gemini chat: {e}")

    def detect_intent(self, query: str) -> str:
        intents = INTENT_CONFIG.keys()
        prompt = f"""
        Classify the following user query into one of these intents:
            {chr(10).join([f"- {intent}" for intent in intents])}
        Only return the intent name.
        Query: {query}
        """
        return self.chat(prompt)

    def rag_chat(self, query: str) -> Dict[str, Any]:
        log.info('query: %s', query)
        intent = self.detect_intent(query).get('response', None)
        if intent is None:
            raise ValueError("cannot detect intent")
        log.info('intent: %s', intent)
        
        collection_name = f"tenant_{intent}"

        # PGVector instead of ChromaDB
        db = PGVectorDB(embeddings=self.embedding, collection_name=collection_name)

        # Embed query and search
        results = db.vectorstore.similarity_search_with_score(query, k=3)
        log.info('results: %s', results)

        # Build enriched context from metadata
        docs = []
        enriched_docs = []
        metadatas = []

        for doc, score in results:
            metadata = doc.metadata
            metadata["score"] = score
            metadatas.append(metadata)
            docs.append(doc.page_content)
        log.info('metadatas: %s', metadatas)

        prompt = build_prompt(query, metadatas, intent)
        log.info('prompt: %s', prompt)
        # LLM
        answer = self.chat(prompt)
        log.info('answer: %s', answer)

        return {
            "intent": intent,
            "answer": answer.get("response"),
            "usage": answer.get("usage"),
            "sources": docs
        }