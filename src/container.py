"""Dependency injection container for RAG system"""
from typing import Optional

from src.config.base_config import AppConfig
from src.services.embedding_service import EmbeddingService
from src.services.opensearch_service import OpenSearchService
from src.services.llm_service import LLMService
from src.services.text_processing_service import TextProcessingService
from src.repositories.document_repository import DocumentRepository
from src.use_cases.index_document import IndexDocumentUseCase
from src.use_cases.query_documents import QueryDocumentsUseCase
from src.use_cases.manage_documents import ManageDocumentsUseCase
from src.core.logger import logger


class Container:
    """Dependency injection container for the RAG system"""
    
    def __init__(self, config: Optional[AppConfig] = None):
        """
        Initialize container with configuration
        
        Args:
            config: Application configuration (loads from env if not provided)
        """
        # Load configuration
        self.config = config or AppConfig.load()
        
        # Initialize services (lazy loading)
        self._embedding_service: Optional[EmbeddingService] = None
        self._opensearch_service: Optional[OpenSearchService] = None
        self._llm_service: Optional[LLMService] = None
        self._text_processing_service: Optional[TextProcessingService] = None
        
        # Initialize repository (lazy loading)
        self._document_repository: Optional[DocumentRepository] = None
        
        # Initialize use cases (lazy loading)
        self._index_document_use_case: Optional[IndexDocumentUseCase] = None
        self._query_documents_use_case: Optional[QueryDocumentsUseCase] = None
        self._manage_documents_use_case: Optional[ManageDocumentsUseCase] = None
        
        logger.info("Dependency injection container initialized")
    
    # Services
    
    @property
    def embedding_service(self) -> EmbeddingService:
        """Get embedding service instance"""
        if self._embedding_service is None:
            logger.info("Initializing embedding service")
            self._embedding_service = EmbeddingService(self.config.embedding)
        return self._embedding_service
    
    @property
    def opensearch_service(self) -> OpenSearchService:
        """Get OpenSearch service instance"""
        if self._opensearch_service is None:
            logger.info("Initializing OpenSearch service")
            self._opensearch_service = OpenSearchService(self.config.opensearch)
        return self._opensearch_service
    
    @property
    def llm_service(self) -> LLMService:
        """Get LLM service instance"""
        if self._llm_service is None:
            logger.info("Initializing LLM service")
            self._llm_service = LLMService(self.config.ollama)
        return self._llm_service
    
    @property
    def text_processing_service(self) -> TextProcessingService:
        """Get text processing service instance"""
        if self._text_processing_service is None:
            logger.info("Initializing text processing service")
            self._text_processing_service = TextProcessingService(self.config.chunking)
        return self._text_processing_service
    
    # Repository
    
    @property
    def document_repository(self) -> DocumentRepository:
        """Get document repository instance"""
        if self._document_repository is None:
            logger.info("Initializing document repository")
            self._document_repository = DocumentRepository(
                opensearch_service=self.opensearch_service,
                index_name=self.config.opensearch.index_name
            )
        return self._document_repository
    
    # Use Cases
    
    @property
    def index_document_use_case(self) -> IndexDocumentUseCase:
        """Get index document use case instance"""
        if self._index_document_use_case is None:
            logger.info("Initializing index document use case")
            self._index_document_use_case = IndexDocumentUseCase(
                text_processor=self.text_processing_service,
                embedding_service=self.embedding_service,
                document_repository=self.document_repository
            )
        return self._index_document_use_case
    
    @property
    def query_documents_use_case(self) -> QueryDocumentsUseCase:
        """Get query documents use case instance"""
        if self._query_documents_use_case is None:
            logger.info("Initializing query documents use case")
            self._query_documents_use_case = QueryDocumentsUseCase(
                embedding_service=self.embedding_service,
                llm_service=self.llm_service,
                document_repository=self.document_repository
            )
        return self._query_documents_use_case
    
    @property
    def manage_documents_use_case(self) -> ManageDocumentsUseCase:
        """Get manage documents use case instance"""
        if self._manage_documents_use_case is None:
            logger.info("Initializing manage documents use case")
            self._manage_documents_use_case = ManageDocumentsUseCase(
                document_repository=self.document_repository
            )
        return self._manage_documents_use_case
    
    # Utility methods
    
    def health_check(self) -> dict:
        """
        Perform health check on all services
        
        Returns:
            Dictionary with health status
        """
        health = {
            "opensearch": False,
            "embedding_model": False,
            "llm_model": False
        }
        
        try:
            # Check OpenSearch
            health["opensearch"] = self.opensearch_service.health_check()
            
            # Check embedding model (already loaded if service is initialized)
            health["embedding_model"] = self._embedding_service is not None and self._embedding_service.model is not None
            
            # Check LLM model
            health["llm_model"] = self.llm_service.check_model_available()
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
        
        return health
    
    def reset(self):
        """Reset all cached instances (useful for testing)"""
        logger.info("Resetting container instances")
        self._embedding_service = None
        self._opensearch_service = None
        self._llm_service = None
        self._text_processing_service = None
        self._document_repository = None
        self._index_document_use_case = None
        self._query_documents_use_case = None
        self._manage_documents_use_case = None


# Global container instance (singleton pattern)
_container: Optional[Container] = None


def get_container(config: Optional[AppConfig] = None) -> Container:
    """
    Get or create the global container instance
    
    Args:
        config: Optional configuration (only used on first call)
        
    Returns:
        Container instance
    """
    global _container
    
    if _container is None:
        logger.info("Creating global container instance")
        _container = Container(config)
    
    return _container


def reset_container():
    """Reset the global container instance"""
    global _container
    _container = None
    logger.info("Global container reset")

