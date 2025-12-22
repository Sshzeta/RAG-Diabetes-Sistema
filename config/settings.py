"""
Configuración del sistema RAG
Utiliza pydantic-settings para gestionar variables de entorno
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """Configuración principal del sistema RAG"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # OpenAI Configuration
    openai_api_key: str

    # Qdrant Configuration
    qdrant_url: str
    qdrant_api_key: str
    qdrant_collection_name: str = "diabetes_knowledge_base"

    # Embedding Configuration
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 256

    # LLM Configuration
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.1

    # Retriever Configuration
    retriever_top_k: int = 5
    retriever_score_threshold: float = 0.7

    # Chunking Configuration (SemanticChunker)
    chunk_size: int = 1000
    chunk_overlap: int = 200


# Instancia global de configuración
settings = Settings()
