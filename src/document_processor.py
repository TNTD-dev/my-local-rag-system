"""
Document Processor (Legacy Compatibility Wrapper)

This file provides backward compatibility with the old DocumentProcessor class.
For new code, please use the container and use cases directly.
"""
from typing import List, Dict, Any

from src.container import get_container
from src.use_cases.index_document import IndexDocumentRequest
from src.use_cases.manage_documents import DeleteDocumentRequest
from src.core.logger import logger


class DocumentProcessor:
    """
    Legacy DocumentProcessor wrapper for backward compatibility
    
    Deprecated: Use Container and Use Cases directly instead
    """
    
    def __init__(self, config, rag_system=None):
        """Initialize document processor with old config"""
        logger.warning("DocumentProcessor class is deprecated. Use Container and Use Cases instead.")
        
        # Get container
        self.container = get_container(config)
        self.config = self.container.config
        self.rag_system = rag_system
        self.client = self.container.opensearch_service.client
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF (legacy method)"""
        return self.container.text_processing_service.extract_text_from_pdf(file_path)
    
    def chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """Chunk text (legacy method)"""
        return self.container.text_processing_service.chunk_text(
            text=text,
            chunk_size=chunk_size,
            overlap=overlap
        )
    
    def process_and_index_document(self, file_path: str, document_name: str = None) -> Dict[str, Any]:
        """Process and index document (legacy method)"""
        request = IndexDocumentRequest(
            file_path=file_path,
            document_name=document_name
        )
        
        response = self.container.index_document_use_case.execute(request)
        
        return {
            "success": response.success,
            "document_name": response.document_name,
            "num_chunks": response.num_chunks,
            "message": response.message
        }
    
    def delete_document(self, document_name: str) -> Dict[str, Any]:
        """Delete document (legacy method)"""
        request = DeleteDocumentRequest(document_name=document_name)
        response = self.container.manage_documents_use_case.delete_document(request)
        
        return {
            "success": response.success,
            "deleted_count": response.deleted_count,
            "message": response.message
        }
    
    def list_documents(self) -> List[str]:
        """List documents (legacy method)"""
        response = self.container.manage_documents_use_case.list_documents()
        return response.documents if response.success else []
