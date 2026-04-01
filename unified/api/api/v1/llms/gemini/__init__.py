from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
import os
from typing import Any, Dict
from logging import getLogger
from api.v1.classes.chroma_db import ChromaDB
log = getLogger("api.v1.llms.gemini")
from api.v1.ext import abort
from thursday.models.usage import Usage

MODELS = {
    "gemini-2.5-flash-lite": {"description": "Gemini 2.5 Flash-Lite"},
    "gemini-2.5-flash": {"description": "Gemini 2.5 Flash"},
    "gemini-2.5-pro": {"description": "Gemini 2.5 Pro"},
    "gemini-2.5-pro-exp": {"description": "Gemini 2.5 Pro Exp"},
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

    def detect_intent(self, query: str, intents: list[str]) -> str:
        prompt = f"""
        Classify the following user query into one of these intents:
            {chr(10).join([f"- {intent}" for intent in intents])}
        Only return the intent name.
        Query: {query}
        """
        return self.chat(prompt)

    def rag_chat(self, query: str, intents: list[str]) -> Dict[str, Any]:
        if intents is None:
            raise ValueError("intents is empty")
        intent_result = self.detect_intent(query, intents=intents)
        # embedding and vector db
        log.info('intent_result: %s', intent_result)
        collection_name = f"tenant_{intent_result.get('response')}"
        vs = ChromaDB(collection_name=collection_name, embedding=self.embedding)

        # embed query and search
        query_embedding = self.embedding.embed_query(query)
        results = vs.collection.query(
            query_embeddings=[query_embedding],
            n_results=3,
        )

        log.info('cs_count: %s', vs.collection.count())
        log.info('results: %s', results)

        docs = results["documents"][0]
        metadatas = results["metadatas"][0]
        log.info('metadatas: %s', metadatas)

        enriched_docs = []
        for doc, metadata in zip(docs, metadatas):
            log.info('doc: %s', doc)
            log.info('metadata: %s', metadata)
            enriched_docs.append(
                f"{metadata.get('name')} | "
                f"₱{metadata.get('price')} | "
                f"⭐{metadata.get('rating')} | "
                f"BestSeller={metadata.get('best_seller')}"
            )
        context = "\n".join(enriched_docs)

        prompt = f"""
            User question: {query}

            Use ONLY this info:
            {context}
            Rules:
                - If asked for best sellers, prioritize items where Best Seller = true
                - If multiple, rank by rating
                - Be concise
            Answer clearly and short.
        """

        # llm
        answer = self.chat(prompt)
        log.info('answer: %s', answer)
        return {
            "intent": intent_result.get("response"),
            "answer": answer.get("response"),
            "usage": answer.get("usage"),
            "sources": docs
        }   