import chromadb
from chromadb.utils import embedding_functions
from logging import getLogger

from thursday.settings import VECTORDB_CONFIG

log = getLogger('thursday.vectors')
import ollama
from api.v1.classes.llm_provider import LLMProvider

vector_client = chromadb.HttpClient(host=VECTORDB_CONFIG.get('host'), port=VECTORDB_CONFIG.get('port'))
log.info('vectorDB connecting: %s', vector_client)

class VectorDB:
    def __init__(self, collection_name="default_collection", embedder: LLMProvider = None):
        self.collection_name = collection_name
        self.collection = vector_client.get_or_create_collection(collection_name)
        self.embedder = embedder
        log.info('VectorDB initialized: collection=%s embedder=%s', collection_name, embedder)

    def add(self, ids=None, documents=None, metadatas=None):
        embeddings = []
        if documents:
            embeddings = self.embedder.embed_documents(documents)
        log.info('embeddings: %s', embeddings)
        return self.collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)

    def batch_add(self, docs=None):
        docs = docs or []
        ids = [d["id"] for d in docs]
        documents = [d["doc"] for d in docs]
        metadatas = [d.get("meta", {}) for d in docs]
        return self.add(ids=ids, documents=documents, metadatas=metadatas)