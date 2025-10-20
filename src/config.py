"""
Config (Legacy Compatibility Wrapper)

This file provides backward compatibility with the old Config class.
For new code, please use src.config.base_config.AppConfig instead.
"""
from src.config.base_config import AppConfig
from src.core.logger import logger


class Config:
    """
    Legacy Config wrapper for backward compatibility
    
    Deprecated: Use AppConfig.load() instead
    """
    
    def __init__(self):
        """Initialize config with old interface"""
        logger.warning("Config class is deprecated. Use AppConfig.load() instead.")
        
        # Load new config
        app_config = AppConfig.load()
        
        # Map to old attributes for compatibility
        self.OPENSEARCH_HOST = app_config.opensearch.host
        self.OPENSEARCH_PORT = app_config.opensearch.port
        self.OPENSEARCH_INDEX = app_config.opensearch.index_name
        
        self.EMBEDDING_MODEL_NAME = app_config.embedding.model_name
        self.EMBEDDING_DIMENSION = app_config.embedding.dimension
        self.ASSYMETRIC_EMBEDDING = app_config.embedding.asymmetric  # Note: typo preserved for compatibility
        
        self.TEXT_CHUNK_SIZE = app_config.chunking.chunk_size
        self.TEXT_CHUNK_OVERLAP = app_config.chunking.chunk_overlap
        
        self.OLLAMA_MODEL_NAME = app_config.ollama.model_name
        
        self.UPLOAD_FOLDER = app_config.upload_folder
        self.MAX_FILE_SIZE = app_config.max_file_size_mb * 1024 * 1024  # Convert MB to bytes
