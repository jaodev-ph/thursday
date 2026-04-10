from bson.objectid import ObjectId
from logging import getLogger
from flask import request, current_app, session, url_for, request, make_response, send_file, Response
from flasgger import Swagger, SwaggerView, Schema, fields

from common.jsonify import jsonify

from api.v1.ext import ExtSchema, DefaultResponsesWith, PostResultSchema, PostSuccessSchema, PostErrorSchema, ExtSwaggerView , \
    PAGINATION_PARAMETERS, ReferencesDictSchema, DatatableViewSchemaResponseSchema, DatatableViewSchema, DeleteSelectedViewSchema , \
    SOCKETIO_REDIS_HOST, SOCKETIO_REDIS_CHANNEL, REDIS_PASSWORD, parseValidationError, FILES_PARAMETERS

from thursday.settings import APP_TITLE
# from api.v1.classes.chroma_db import ChromaDB, vector_client
from api.v1.classes.pgvector_db import PGVectorDB
from api.v1.llms import get_llm


TAGS = ['Chat']
log = getLogger(f"{APP_TITLE}.api.v1.embeddings")
embedding = get_llm("gemini").embedding

class EmmbeddingPostViewSchema(ExtSchema):
    collection_name = fields.String(required=True)
    id_prefix = fields.String(required=True)
    documents = fields.List(fields.String(), required=True, default=[])
    metadatas = fields.List(fields.Dict(), required=True, default=[])

class EmbeddingDeleteViewSchema(ExtSchema):
    selected_ids = fields.List(fields.String(), required=True)

class EmbeddingPostView(ExtSwaggerView):
    tags = TAGS
    parameters = [{
        'in': 'body',
        'name': 'body',
        'type': 'object',
        'schema': EmmbeddingPostViewSchema
    }]
    responses = DefaultResponsesWith({
        '200': {
            "description": "Data Embeddings" ,
            "schema": PostSuccessSchema
        },
        '404': {
            'description': 'Generic Error Message / Value Error Message',
            'schema': PostErrorSchema
        }
    })
    validation = False
    security = [{
        'ApiKeyAuth': [],
        'JWT': []
    }]
    def post(self):
        """ 
        Embedding Post View er
        """
        form = request.json
        args = EmmbeddingPostViewSchema.postmap(form)
        id_prefix = args.get('id_prefix')
        collection_name = f"tenant_{args.get('collection_name')}"
        collection = PGVectorDB(embedding, collection_name)
        result = collection.store(args)
        log.info('result: %s', result)
        return jsonify({'response': args}), 200



class EmbeddingDeleteView(ExtSwaggerView):
    tags = TAGS
    parameters = [{
        'in': 'path',
        'name': 'collection_name',
        'type': 'string',
        'required': True,
        'description': 'Collection Name'
    }, 
    {
        'in': 'body',
        'name': 'body',
        'type': 'object',
        'schema': EmbeddingDeleteViewSchema,
        'required': False,
        'description': 'Body',
    }]
    responses = DefaultResponsesWith({
        '200': {
            "description": "Data Embeddings" ,
            "schema": PostSuccessSchema
        },
        '404': {
            'description': 'Generic Error Message / Value Error Message',
            'schema': PostErrorSchema
        }
    })
    validation = False
    security = [{
        'ApiKeyAuth': [],
        'JWT': []
    }]
    def delete(self, collection_name: str = None):
        """ 
        Embedding Post View
        """
        args = EmbeddingDeleteViewSchema.postmap(request.json)
        ids = args.get('selected_ids', None)
        log.info('ids: %s', ids)
        log.info('collection_name: %s', collection_name)
        pg_vector = PGVectorDB(embedding, collection_name)
        result = None
        if ids is not None:
            result = pg_vector.delete_by_ids(ids)
        else:
            result = pg_vector.delete()
        log.info('result: %s', result)
        return jsonify({'message': "Successful Deleted", 'result': result}), 200