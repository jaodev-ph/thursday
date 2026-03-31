from logging import getLogger
from api.v1.classes.llm_provider import LLMProvider
from api.v1.classes.vector_db import VectorDB

log = getLogger(f"api.v1.classes.chat")

def detect_intent(query: str):
    prompt = f"""
    Classify the following user query into one of these intents:
        - services
        - products
    Only return the intent name.
    Query: {query}
    """
    return self.instance().invoke(prompt)

def rag_chat(query):
    intent = detect_intent(query)
    log.info('intent: %s', intent)

    # embedder and vector db
    embedder = LLMProvider("gemini").embed()
    vs = VectorDB("products", embedder=embedder)

    # embed query and search
    query_embedding = embedder.embed_query(query)
    results = vs.collection.query(
        query_embeddings=[query_embedding],
        n_results=5,
        where={"category": intent}
    )

    log.info('cs_count: %s', vs.collection.count())
    log.info('results: %s', results)

    docs = results["documents"][0]
    context = "\n".join([f"- {d}" for d in docs])

    prompt = f"""
        User question: {query}

        Use ONLY this info:
        {context}

        Answer clearly and short.
    """

    # llm
    llm = LLMProvider("gemini").instance()
    answer = llm.invoke([HumanMessage(content=prompt)])

    return {
        "intent": intent,
        "answer": answer.content,
        "sources": docs
    }