"""Use case for managing documents (list, delete, etc.)"""
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from src.repositories.document_repository import DocumentRepository
from src.core.exceptions import OpenSearchIndexError
from src.core.logger import logger


@dataclass
class DeleteDocumentRequest:
    """Request for deleting a document"""
    document_name: str


@dataclass
class DeleteDocumentResponse:
    """Response from deleting a document"""
    success: bool
    message: str
    document_name: str
    deleted_count: int = 0
    error: Optional[str] = None


@dataclass
class ListDocumentsResponse:
    """Response from listing documents"""
    success: bool
    documents: List[str]
    count: int
    error: Optional[str] = None


class ManageDocumentsUseCase:
    """Use case for managing documents in the system"""
    
    def __init__(self, document_repository: DocumentRepository):
        """
        Initialize use case
        
        Args:
            document_repository: Document repository
        """
        self.document_repository = document_repository
    
    def list_documents(self) -> ListDocumentsResponse:
        """
        List all documents in the system
        
        Returns:
            List documents response
        """
        try:
            logger.info("Listing all documents")
            documents = self.document_repository.list_all_documents()
            
            return ListDocumentsResponse(
                success=True,
                documents=documents,
                count=len(documents)
            )
            
        except Exception as e:
            logger.error(f"Failed to list documents: {e}")
            return ListDocumentsResponse(
                success=False,
                documents=[],
                count=0,
                error=str(e)
            )
    
    def delete_document(self, request: DeleteDocumentRequest) -> DeleteDocumentResponse:
        """
        Delete a document from the system
        
        Args:
            request: Delete document request
            
        Returns:
            Delete document response
        """
        try:
            logger.info(f"Deleting document: {request.document_name}")
            
            result = self.document_repository.delete_by_document_name(
                request.document_name
            )
            
            if result['deleted_count'] == 0:
                return DeleteDocumentResponse(
                    success=False,
                    message=f"No chunks found for document: {request.document_name}",
                    document_name=request.document_name,
                    deleted_count=0,
                    error="Document not found"
                )
            
            return DeleteDocumentResponse(
                success=True,
                message=f"Successfully deleted {result['deleted_count']} chunks from {request.document_name}",
                document_name=request.document_name,
                deleted_count=result['deleted_count']
            )
            
        except OpenSearchIndexError as e:
            logger.error(f"Failed to delete document: {e}")
            return DeleteDocumentResponse(
                success=False,
                message=f"Failed to delete document: {e.message}",
                document_name=request.document_name,
                error=str(e)
            )
            
        except Exception as e:
            logger.error(f"Unexpected error during deletion: {e}")
            return DeleteDocumentResponse(
                success=False,
                message=f"Unexpected error: {str(e)}",
                document_name=request.document_name,
                error=str(e)
            )
    
    def get_document_stats(self) -> Dict[str, Any]:
        """
        Get statistics about documents in the system
        
        Returns:
            Dictionary with statistics
        """
        try:
            documents = self.document_repository.list_all_documents()
            total_chunks = self.document_repository.get_document_count()
            
            return {
                "success": True,
                "total_documents": len(documents),
                "total_chunks": total_chunks,
                "documents": documents
            }
            
        except Exception as e:
            logger.error(f"Failed to get document stats: {e}")
            return {
                "success": False,
                "error": str(e)
            }

