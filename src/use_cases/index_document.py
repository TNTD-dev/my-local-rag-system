"""Use case for indexing documents"""
from dataclasses import dataclass
from typing import Optional, Dict, Any

from src.services.text_processing_service import TextProcessingService
from src.services.embedding_service import EmbeddingService
from src.repositories.document_repository import DocumentRepository
from src.core.exceptions import DocumentProcessingError
from src.core.logger import logger


@dataclass
class IndexDocumentRequest:
    """Request for indexing a document"""
    file_path: str
    document_name: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class IndexDocumentResponse:
    """Response from indexing a document"""
    success: bool
    message: str
    document_name: str = ""
    num_chunks: int = 0
    error: Optional[str] = None


class IndexDocumentUseCase:
    """Use case for indexing a document into the system"""
    
    def __init__(
        self,
        text_processor: TextProcessingService,
        embedding_service: EmbeddingService,
        document_repository: DocumentRepository
    ):
        """
        Initialize use case
        
        Args:
            text_processor: Text processing service
            embedding_service: Embedding service
            document_repository: Document repository
        """
        self.text_processor = text_processor
        self.embedding_service = embedding_service
        self.document_repository = document_repository
    
    def execute(self, request: IndexDocumentRequest) -> IndexDocumentResponse:
        """
        Execute the document indexing use case
        
        Args:
            request: Index document request
            
        Returns:
            Index document response
        """
        try:
            logger.info(f"Starting document indexing: {request.file_path}")
            
            # Determine document name
            document_name = request.document_name
            if not document_name:
                import os
                document_name = os.path.basename(request.file_path)
            
            # Step 1: Extract text from PDF
            logger.info(f"Extracting text from PDF")
            text = self.text_processor.extract_text_from_pdf(request.file_path)
            
            if not text or len(text.strip()) < 10:
                return IndexDocumentResponse(
                    success=False,
                    message="Failed to extract meaningful text from PDF",
                    document_name=document_name,
                    error="Empty or too short text"
                )
            
            # Step 2: Chunk text
            logger.info(f"Chunking text")
            chunks = self.text_processor.chunk_text(text)
            
            if not chunks:
                return IndexDocumentResponse(
                    success=False,
                    message="Failed to create text chunks",
                    document_name=document_name,
                    error="No chunks created"
                )
            
            # Step 3: Generate embeddings
            logger.info(f"Generating embeddings for {len(chunks)} chunks")
            embeddings = self.embedding_service.generate_embeddings(chunks)
            
            # Step 4: Save to repository
            logger.info(f"Saving chunks to repository")
            result = self.document_repository.save_chunks(
                chunks=chunks,
                embeddings=embeddings,
                document_name=document_name,
                metadata=request.metadata
            )
            
            # Return success response
            return IndexDocumentResponse(
                success=True,
                message=f"Successfully indexed {len(chunks)} chunks from {document_name}",
                document_name=document_name,
                num_chunks=len(chunks)
            )
            
        except DocumentProcessingError as e:
            logger.error(f"Document processing error: {e}")
            return IndexDocumentResponse(
                success=False,
                message=f"Failed to process document: {e.message}",
                document_name=request.document_name or "",
                error=str(e)
            )
            
        except Exception as e:
            logger.error(f"Unexpected error during indexing: {e}", exc_info=True)
            return IndexDocumentResponse(
                success=False,
                message=f"Unexpected error: {str(e)}",
                document_name=request.document_name or "",
                error=str(e)
            )

