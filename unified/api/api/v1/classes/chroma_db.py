# import chromadb
# from chromadb.utils import embedding_functions
# from logging import getLogger

# from thursday.settings import CHROMA_DB_CONFIG

# log = getLogger('thursday.vectors')

# vector_client = chromadb.HttpClient(host=CHROMA_DB_CONFIG.get('host'), port=CHROMA_DB_CONFIG.get('port'))
# log.info('ChromaDB connecting: %s', vector_client)

# class ChromaDB:
#     def __init__(self, collection_name="default_collection", embedding=None):
#         self.collection_name = collection_name
#         self.collection = vector_client.get_or_create_collection(collection_name)
#         self.embedding = embedding
#         log.info('ChromaDB initialized: collection=%s embedding=%s', collection_name, embedding)

#     def add(self, ids=None, documents=None, metadatas=None):
#         embeddings = []
#         if documents:
#             embeddings = self.embedding.embed_documents(documents)
#         log.info('embeddings: %s', embeddings)
#         return self.collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)

#     def batch_add(self, args={}):
#         documents = args.get('documents', [])
#         metadatas = args.get('metadatas', [])
#         id_prefix = args.get('id_prefix')
#         docs = []
#         ids = []
#         metas = []
#         embeddings = []
#         for i, doc in enumerate(documents):
#             vid = f"{id_prefix}_{self.collection_name}_{i}"
#             ids.append(vid)
#             docs.append(doc)
#             metas.append(metadatas[i] if i < len(metadatas) else {})
#             embeddings = self.embedding.embed_documents(documents)
#         result = self.collection.add(
#             ids=ids,
#             documents=docs,
#             metadatas=metas,
#             embeddings=embeddings
#         )
#         return result