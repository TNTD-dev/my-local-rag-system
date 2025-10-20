"""Embedding service for generating text embeddings"""
from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from cachetools import TTLCache
import hashlib

from src.config.base_config import EmbeddingConfig
from src.core.exceptions import EmbeddingGenerationError
from src.core.logger import logger


class EmbeddingService:
    """Service for generating text embeddings"""
    
    def __init__(self, config: EmbeddingConfig):
        """
        Initialize embedding service
        
        Args:
            config: Embedding configuration
        """
        self.config = config
        self.model: Optional[SentenceTransformer] = None
        self.cache = None
        
        if config.cache_enabled:
            self.cache = TTLCache(maxsize=config.cache_size, ttl=3600)
        
        self._load_model()
    
    def _load_model(self):
        """Load the embedding model"""
        try:
            logger.info(f"Loading embedding model: {self.config.model_name}")
            self.model = SentenceTransformer(self.config.model_name)
            logger.info(f"Successfully loaded embedding model")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise EmbeddingGenerationError(
                f"Failed to load model: {self.config.model_name}",
                details={"error": str(e)}
            )
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key from text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector
        """
        # Check cache first
        if self.cache is not None:
            cache_key = self._get_cache_key(text)
            if cache_key in self.cache:
                logger.debug(f"Retrieved embedding from cache")
                return self.cache[cache_key]
        
        try:
            # Prepare text
            if self.config.asymmetric:
                text = f"passage: {text}"
            
            # Generate embedding
            embedding = self.model.encode(text)
            
            # Store in cache
            if self.cache is not None:
                cache_key = self._get_cache_key(text)
                self.cache[cache_key] = embedding
            
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise EmbeddingGenerationError(
                "Failed to generate embedding",
                details={"error": str(e), "text_length": len(text)}
            )
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of input texts
            
        Returns:
            Array of embedding vectors
        """
        if not texts:
            return np.array([])
        
        try:
            # Prepare texts
            if self.config.asymmetric:
                texts = [f"passage: {text}" for text in texts]
            
            # Generate embeddings in batch (more efficient)
            logger.info(f"Generating embeddings for {len(texts)} texts")
            embeddings = self.model.encode(texts, show_progress_bar=False)
            logger.info(f"Successfully generated {len(embeddings)} embeddings")
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            raise EmbeddingGenerationError(
                "Failed to generate embeddings",
                details={"error": str(e), "num_texts": len(texts)}
            )
    
    def get_embedding_dimension(self) -> int:
        """Get the embedding dimension"""
        return self.config.dimension

