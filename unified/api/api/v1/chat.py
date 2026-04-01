from bson.objectid import ObjectId
from logging import getLogger
from flask import request, current_app, session, url_for, request, make_response, send_file, Response
from flasgger import Swagger, SwaggerView, Schema, fields

from common.jsonify import jsonify

from api.v1.ext import ExtSchema, DefaultResponsesWith, PostResultSchema, PostSuccessSchema, PostErrorSchema, ExtSwaggerView , \
    PAGINATION_PARAMETERS, ReferencesDictSchema, DatatableViewSchemaResponseSchema, DatatableViewSchema, DeleteSelectedViewSchema , \
    SOCKETIO_REDIS_HOST, SOCKETIO_REDIS_CHANNEL, REDIS_PASSWORD, parseValidationError, FILES_PARAMETERS

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, SystemMessage

import ollama
from api.v1.llms import get_llm

TAGS = ['Chat']
log = getLogger(f"chat.api.v1.chat")


class ChatPostViewSchema(ExtSchema):
    question = fields.Str(required=True)
    tenant_id = fields.ObjectId(required=False)
    model_name = fields.Str(required=False)


class ChatPostView(ExtSwaggerView):
    tags = TAGS
    parameters = [{
        'in': 'body',
        'name': 'body',
        'type': 'object',
        'schema': ChatPostViewSchema
    }]
    responses = DefaultResponsesWith({
        '200': {
            "description": "Chat Response" ,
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
        Chat post view
        """ 
        args = ChatPostViewSchema.postmap(request.json) 
        response = get_llm("gemini", model_name="gemini-2.5-flash-lite").rag_chat(args.get('question'), intents=["services", "products"])
        log.info('response: %s', response)
        return jsonify(response), 200
