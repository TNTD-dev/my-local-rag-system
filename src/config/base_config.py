"""Configuration management with Pydantic"""
import os
from typing import Optional
from pathlib import Path
from pydantic import BaseModel, Field, validator
from dotenv import load_dotenv

from src.core.constants import (
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_OLLAMA_MODEL,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_CHUNK_OVERLAP,
    MIN_CHUNK_SIZE,
    DEFAULT_OPENSEARCH_HOST,
    DEFAULT_OPENSEARCH_PORT,
    DEFAULT_OPENSEARCH_INDEX,
    DEFAULT_OPENSEARCH_TIMEOUT,
    DEFAULT_OPENSEARCH_MAX_RETRIES,
    DEFAULT_UPLOAD_FOLDER,
    DEFAULT_MAX_FILE_SIZE_MB,
    DEFAULT_LOG_LEVEL,
    DEFAULT_EMBEDDING_DIMENSION,
    DEFAULT_CACHE_SIZE,
    DEFAULT_TOP_K,
    DEFAULT_LLM_TEMPERATURE,
    DEFAULT_LLM_TIMEOUT
)

# Load environment variables from .env file
load_dotenv()


class OpenSearchConfig(BaseModel):
    """OpenSearch configuration"""
    host: str = Field(default=DEFAULT_OPENSEARCH_HOST, description="OpenSearch host")
    port: int = Field(default=DEFAULT_OPENSEARCH_PORT, ge=1, le=65535, description="OpenSearch port")
    index_name: str = Field(default=DEFAULT_OPENSEARCH_INDEX, description="Index name")
    timeout: int = Field(default=DEFAULT_OPENSEARCH_TIMEOUT, ge=1, description="Request timeout in seconds")
    max_retries: int = Field(default=DEFAULT_OPENSEARCH_MAX_RETRIES, ge=0, description="Max retry attempts")
    
    @classmethod
    def from_env(cls) -> "OpenSearchConfig":
        """Create config from environment variables"""
        return cls(
            host=os.getenv("OPENSEARCH_HOST", DEFAULT_OPENSEARCH_HOST),
            port=int(os.getenv("OPENSEARCH_PORT", str(DEFAULT_OPENSEARCH_PORT))),
            index_name=os.getenv("OPENSEARCH_INDEX", DEFAULT_OPENSEARCH_INDEX),
            timeout=int(os.getenv("OPENSEARCH_TIMEOUT", str(DEFAULT_OPENSEARCH_TIMEOUT))),
            max_retries=int(os.getenv("OPENSEARCH_MAX_RETRIES", str(DEFAULT_OPENSEARCH_MAX_RETRIES)))
        )


class EmbeddingConfig(BaseModel):
    """Embedding model configuration"""
    model_name: str = Field(
        default=DEFAULT_EMBEDDING_MODEL,
        description="HuggingFace model name"
    )
    dimension: int = Field(default=DEFAULT_EMBEDDING_DIMENSION, ge=1, description="Embedding dimension")
    asymmetric: bool = Field(default=False, description="Use asymmetric embeddings")
    cache_enabled: bool = Field(default=True, description="Enable embedding cache")
    cache_size: int = Field(default=DEFAULT_CACHE_SIZE, ge=0, description="Cache size")
    
    @validator('dimension')
    def validate_dimension(cls, v):
        if v <= 0:
            raise ValueError("Embedding dimension must be positive")
        return v
    
    @classmethod
    def from_env(cls) -> "EmbeddingConfig":
        """Create config from environment variables"""
        return cls(
            model_name=os.getenv("EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL),
            dimension=int(os.getenv("EMBEDDING_DIMENSION", str(DEFAULT_EMBEDDING_DIMENSION))),
            asymmetric=os.getenv("EMBEDDING_ASYMMETRIC", "false").lower() == "true",
            cache_enabled=os.getenv("EMBEDDING_CACHE_ENABLED", "true").lower() == "true",
            cache_size=int(os.getenv("EMBEDDING_CACHE_SIZE", str(DEFAULT_CACHE_SIZE)))
        )


class ChunkingConfig(BaseModel):
    """Text chunking configuration"""
    chunk_size: int = Field(default=DEFAULT_CHUNK_SIZE, ge=100, le=2000, description="Chunk size in characters")
    chunk_overlap: int = Field(default=DEFAULT_CHUNK_OVERLAP, ge=0, description="Overlap between chunks")
    min_chunk_size: int = Field(default=MIN_CHUNK_SIZE, ge=1, description="Minimum chunk size")
    
    @validator('chunk_overlap')
    def validate_overlap(cls, v, values):
        if 'chunk_size' in values and v >= values['chunk_size']:
            raise ValueError("Chunk overlap must be less than chunk size")
        return v
    
    @classmethod
    def from_env(cls) -> "ChunkingConfig":
        """Create config from environment variables"""
        return cls(
            chunk_size=int(os.getenv("CHUNK_SIZE", str(DEFAULT_CHUNK_SIZE))),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", str(DEFAULT_CHUNK_OVERLAP))),
            min_chunk_size=int(os.getenv("MIN_CHUNK_SIZE", str(MIN_CHUNK_SIZE)))
        )


class OllamaConfig(BaseModel):
    """Ollama LLM configuration"""
    model_name: str = Field(default=DEFAULT_OLLAMA_MODEL, description="Ollama model name")
    base_url: Optional[str] = Field(default=None, description="Ollama API base URL")
    timeout: int = Field(default=DEFAULT_LLM_TIMEOUT, ge=1, description="Generation timeout in seconds")
    temperature: float = Field(default=DEFAULT_LLM_TEMPERATURE, ge=0.0, le=2.0, description="Generation temperature")
    top_k: int = Field(default=DEFAULT_TOP_K, ge=1, description="Number of documents to retrieve")
    
    @classmethod
    def from_env(cls) -> "OllamaConfig":
        """Create config from environment variables"""
        return cls(
            model_name=os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL),
            base_url=os.getenv("OLLAMA_BASE_URL"),
            timeout=int(os.getenv("OLLAMA_TIMEOUT", str(DEFAULT_LLM_TIMEOUT))),
            temperature=float(os.getenv("OLLAMA_TEMPERATURE", str(DEFAULT_LLM_TEMPERATURE))),
            top_k=int(os.getenv("OLLAMA_TOP_K", str(DEFAULT_TOP_K)))
        )


class AppConfig(BaseModel):
    """Main application configuration"""
    opensearch: OpenSearchConfig
    embedding: EmbeddingConfig
    chunking: ChunkingConfig
    ollama: OllamaConfig
    upload_folder: str = Field(default=DEFAULT_UPLOAD_FOLDER)
    max_file_size_mb: int = Field(default=DEFAULT_MAX_FILE_SIZE_MB, ge=1, description="Max file size in MB")
    log_level: str = Field(default=DEFAULT_LOG_LEVEL, description="Logging level")
    
    def __init__(self, **data):
        super().__init__(**data)
        # Ensure upload folder exists
        Path(self.upload_folder).mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def load(cls) -> "AppConfig":
        """Load configuration from environment"""
        return cls(
            opensearch=OpenSearchConfig.from_env(),
            embedding=EmbeddingConfig.from_env(),
            chunking=ChunkingConfig.from_env(),
            ollama=OllamaConfig.from_env(),
            upload_folder=os.getenv("UPLOAD_FOLDER", DEFAULT_UPLOAD_FOLDER),
            max_file_size_mb=int(os.getenv("MAX_FILE_SIZE_MB", str(DEFAULT_MAX_FILE_SIZE_MB))),
            log_level=os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL)
        )
    
    class Config:
        arbitrary_types_allowed = True

