from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_groq import ChatGroq
import os
from logging import getLogger
from langchain_ollama import ChatOllama, OllamaEmbeddings

log = getLogger('api.v1.classes.llm_provider')

PROVIDERS = {
    "gemini": {
        "llm_class": ChatGoogleGenerativeAI,
        "embeddings_class": GoogleGenerativeAIEmbeddings,
        "api_key": os.getenv("GEMINI_API_KEY"),
        "models": {
            "llm": {
                "gemini-2.5-flash-lite": {"description": "Gemini 2.5 Flash-Lite"},
                "gemini-2.5-flash": {"description": "Gemini 2.5 Flash"},
                "gemini-2.5-pro": {"description": "Gemini 2.5 Pro"},
                "gemini-2.5-pro-exp": {"description": "Gemini 2.5 Pro Exp"},
            },
            "embeddings": {
                "gemini-2.5-flash-lite": {"description": "Gemini 2.5 Flash-Lite"},
                "gemini-2.5-flash": {"description": "Gemini 2.5 Flash"},
                "gemini-2.5-pro": {"description": "Gemini 2.5 Pro"},
                "gemini-2.5-pro-exp": {"description": "Gemini 2.5 Pro Exp"},
            },
            "defaults": {
                "llm": "gemini-2.5-flash-lite",
                "embeddings": "models/gemini-embedding-001",
            },
        }
    },
    "ollama": {
        "llm_class": ChatOllama,
        "embedding_class": OllamaEmbeddings,
        "api_key": None,
        "models": [
            {"name": "mxbai-embed-large", "description": "MXBai Embed Large"},
            {"name": "nomic-embed-text", "description": "Nomic Embed Text"},
        ]
    },
    "openai": {
        "llm_class": ChatOpenAI,
        "embeddings_class": OpenAIEmbeddings,
        "api_key": os.getenv("OPENAI_API_KEY"),
        "models": {
            "defaults": {
                "llm": "gpt-4o",
                "embeddings": "text-embedding-3-large",
            },
            "llm": {
                "gpt-4o": {"description": "GPT-4o"},
                "gpt-4o-mini": {"description": "GPT-4o Mini"},
                "gpt-4": {"description": "GPT-4"},
                "gpt-3.5-turbo": {"description": "GPT-3.5 Turbo"},
            },
            "embeddings": {
                "text-embedding-3-large": {"description": "Text Embedding 3 Large"},
                "text-embedding-3-small": {"description": "Text Embedding 3 Small"},
            }
        }
    }
}

def get_provider(provider: str):
    if provider not in PROVIDERS.keys():
        raise ValueError(f"Invalid provider: {provider}")
    return PROVIDERS.get(provider)


class LLMProvider:
    def __init__(self, name: str ="gemini", temperature: float = 0.7):
        self.name = name
        self.provider = get_provider(name)
        self.temperature = temperature
        log.info('LLMProvider initialized: %s', self.provider)

    def instance(self, model: str = None):
        model = model if model else self.provider.get('models', {}).get('defaults', {}).get('llm')
        return self.provider.get('llm_class')(
            model=model,
            temperature=self.temperature,
            api_key=self.provider.get('api_key')
        )

    def embed(self, model: str = None):
        model = model if model else self.provider.get('models', {}).get('defaults', {}).get('embeddings')
        log.info('embeddings model: %s', model)
        return self.provider.get('embeddings_class')(
            model=model,
            api_key=self.provider.get('api_key')
        )
