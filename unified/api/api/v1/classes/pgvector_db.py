from langchain_postgres.vectorstores import PGVector
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from thursday.settings import PGVECTOR_DB_CONFIG
from logging import getLogger

log = getLogger('thursday.api.v1.classes.pgvector_db')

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
    def store(self, args):
        # Build IDs from prefix if provided
        log.info('args: %s', args)
        ids = None
        if args.get('id_prefix', None):
            ids = [f"{args.get('id_prefix')}_{i}" for i in range(len(args.get('documents')))]

        result = self.vectorstore.add_texts(
            texts=args.get('documents', []),
            metadatas=args.get('metadatas', []) or [{} for _ in args.get('documents', [])],
            ids=ids,
        )
        log.info('result: %s', result)
    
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
