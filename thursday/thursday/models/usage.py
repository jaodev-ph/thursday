import copy
from logging import getLogger
from common.time_utils import utcepoch, utcnow
from . import (
    HOST,
    DATABASE,
    USERNAME,
    PASSWORD,
    REPLICASET,
    APPSERVER_NAME,
    Model,
    Index,
    ObjectId,
    merge_dicts,
    validate,
    process_query,
)
from thursday.settings import DEFAULT_TIMEZONE
log = getLogger(f"{APPSERVER_NAME}.models.usage")

class Usage(Model):
    """
    Generic usage tracking model.

    This mirrors the CRUD patterns used by other models (e.g. `Tenant`),
    while keeping the schema flexible enough to support multiple LLM providers.
    """

    TEMPLATE = {
        "tenant_id": None,
        "conversation_id": None,
        "message_id": None,
        "provider": "",  # e.g. openai/gemini/ollama
        "model": "",  # e.g. gpt-4.1-mini / gemini-2.0-flash
        "type": "",  # e.g. chat/embedding
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "cost": 0.0,
        "meta": {},
        "active": True,
        "created_at": None,
    }

    validation = {
        "field_types": [
            ("prompt_tokens", int),
            ("completion_tokens", int),
            ("total_tokens", int),
            ("cost", float),
        ],
        "required": ["provider", "model"],
        "minlength": [
            ("provider", 2),
            ("model", 2),
        ],
    }

    class Meta:
        collection = "usages"
        host = HOST
        database = DATABASE
        username = USERNAME
        password = PASSWORD
        indices = (
            Index("tenant_id"),
            Index("conversation_id"),
            Index("message_id"),
            Index("provider"),
            Index("model"),
        )
        replicaset = REPLICASET

    @classmethod
    def search(cls, query, columns, required_filters={}):
        fields, limit, start, sort, query_text = process_query(query, columns)
        log.info("filters: %s", required_filters)
        total_records = cls.collection.count_documents(required_filters)
        result = cls.collection.find(required_filters, fields)
        records = list(result.sort(sort).skip(start).limit(limit))
        return records, total_records

    @classmethod
    def create(cls, args):
        validate(args, cls.validation)
        args = merge_dicts(copy.deepcopy(cls.TEMPLATE), args, True)
        args["created_at"] = utcnow()
        record = cls(args).save()
        return record

    def update(self, args):
        validate(args, self.validation, partial=True)
        merge_dicts(self, args, True)
        self.save()

    @classmethod
    def getDocument(cls, filters):
        if isinstance(filters, ObjectId):
            filters = {"_id": filters}
        return cls.collection.find_one(filters)

    @classmethod
    def getDocuments(cls, filters=None, projection=None, sort_by=None):
        output = cls.collection.find(filters, projection)
        if sort_by:
            output.sort(sort_by, 1)
        return output

    def remove(self):
        return super(Usage, self).remove()
