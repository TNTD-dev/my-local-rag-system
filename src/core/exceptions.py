"""Custom exceptions for RAG system"""

class RAGSystemException(Exception):
    """Base exception for RAG system"""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self):
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class OpenSearchConnectionError(RAGSystemException):
    """Raised when cannot connect to OpenSearch"""
    pass


class OpenSearchIndexError(RAGSystemException):
    """Raised when indexing operation fails"""
    pass


class DocumentProcessingError(RAGSystemException):
    """Raised when document processing fails"""
    pass


class EmbeddingGenerationError(RAGSystemException):
    """Raised when embedding generation fails"""
    pass


class LLMGenerationError(RAGSystemException):
    """Raised when LLM response generation fails"""
    pass


class ConfigurationError(RAGSystemException):
    """Raised when configuration is invalid"""
    pass


class ValidationError(RAGSystemException):
    """Raised when input validation fails"""
    pass


class FileProcessingError(DocumentProcessingError):
    """Raised when file processing fails"""
    pass


class ChunkingError(DocumentProcessingError):
    """Raised when text chunking fails"""
    pass

