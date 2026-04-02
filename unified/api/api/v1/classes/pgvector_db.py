from langchain_postgres.vectorstores import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from thursday.settings import PGVECTOR_DB_CONFIG
from logging import getLogger
from pydantic import BaseModel
from typing import Optional

log = getLogger('thursday.api.v1.classes.pgvector_db')

class StoreDocumentsRequest(BaseModel):
    collection_name: str
    documents: list[str]
    id_prefix: Optional[str] = None
    metadatas: Optional[list[dict]] = []


class PGVectorDB:
    def __init__(self, embeddings, collection_name: str):
        self.embeddings = embeddings
        self.collection_name = collection_name
        self.vectorstore = PGVector(
            embeddings=embeddings,
            collection_name=collection_name,
            connection=self._build_connection_string(),
        )

    def _build_connection_string(self) -> str:
        cfg = PGVECTOR_DB_CONFIG
        return (
            f"postgresql+psycopg://{cfg.get('username')}:{cfg.get('password')}"
            f"@{cfg.get('host')}:{cfg.get('port', 5432)}/{cfg.get('database')}"
        )
    def store(self, request: StoreDocumentsRequest):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=50,
        )
        log.info('request: %s', request)

        all_texts = []
        all_metadatas = []
        all_ids = []

        for i, (doc, metadata) in enumerate(zip(request.get('documents', []), request.get('metadatas', []))):
            chunks = splitter.split_text(doc)

            for j, chunk in enumerate(chunks):
                all_texts.append(chunk)
                all_metadatas.append({
                    **metadata,               # keep original metadata
                    "chunk_index": j,         # track chunk position
                    "total_chunks": len(chunks),
                })
                if request.get('id_prefix', ''):
                    all_ids.append(f"{request.get('id_prefix', '')}_{i}_chunk_{j}")

        self.vectorstore.add_texts(
            texts=all_texts,
            metadatas=all_metadatas,
            ids=all_ids if all_ids else None,
        )
        log.info('all_texts: %s', all_texts)
        log.info('all_metadatas: %s', all_metadatas)
        log.info('all_ids: %s', all_ids)
        return {"stored": len(all_texts), "original_docs": len(request.get('documents', []))}
    
    def search(self, query: str, k: int = 5):
        return self.vectorstore.similarity_search(query, k=k)

    def as_retriever(self, k: int = 5):
        return self.vectorstore.as_retriever(search_kwargs={"k": k})
    
    def delete(self):
        log.info('deleting collection: %s', self)
        return self.vectorstore.delete_collection()
    
    def delete_by_ids(self, ids: list[str]):
        log.info('deleting ids: %s', ids)
        return self.vectorstore.delete(ids=ids)
