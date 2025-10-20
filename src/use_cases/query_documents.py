"""Use case for querying documents"""
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from src.services.embedding_service import EmbeddingService
from src.services.llm_service import LLMService
from src.repositories.document_repository import DocumentRepository
from src.core.exceptions import RAGSystemException
from src.core.logger import logger


@dataclass
class QueryDocumentsRequest:
    """Request for querying documents"""
    question: str
    top_k: int = 5
    use_pipeline: bool = True


@dataclass
class QueryDocumentsResponse:
    """Response from querying documents"""
    success: bool
    question: str
    answer: str
    sources: List[Dict[str, Any]]
    num_sources: int
    error: Optional[str] = None


class QueryDocumentsUseCase:
    """Use case for querying documents and generating answers"""
    
    def __init__(
        self,
        embedding_service: EmbeddingService,
        llm_service: LLMService,
        document_repository: DocumentRepository
    ):
        """
        Initialize use case
        
        Args:
            embedding_service: Embedding service
            llm_service: LLM service
            document_repository: Document repository
        """
        self.embedding_service = embedding_service
        self.llm_service = llm_service
        self.document_repository = document_repository
    
    def execute(self, request: QueryDocumentsRequest) -> QueryDocumentsResponse:
        """
        Execute the query documents use case
        
        Args:
            request: Query documents request
            
        Returns:
            Query documents response
        """
        try:
            logger.info(f"Processing query: {request.question[:100]}...")
            
            # Step 1: Generate query embedding
            logger.info("Generating query embedding")
            query_embedding = self.embedding_service.generate_embedding(request.question)
            
            # Step 2: Search for relevant documents
            logger.info(f"Searching for top {request.top_k} relevant documents")
            results = self.document_repository.hybrid_search(
                query_text=request.question,
                query_embedding=query_embedding.tolist(),
                top_k=request.top_k,
                use_pipeline=request.use_pipeline
            )
            
            if not results:
                logger.warning("No relevant documents found")
                return QueryDocumentsResponse(
                    success=True,
                    question=request.question,
                    answer="I couldn't find any relevant information to answer your question. Please make sure documents are uploaded to the system.",
                    sources=[],
                    num_sources=0
                )
            
            # Step 3: Generate response using LLM
            logger.info("Generating response with LLM")
            answer = self.llm_service.generate_response(
                query=request.question,
                context_documents=results
            )
            
            # Return successful response
            return QueryDocumentsResponse(
                success=True,
                question=request.question,
                answer=answer,
                sources=results,
                num_sources=len(results)
            )
            
        except RAGSystemException as e:
            logger.error(f"RAG system error: {e}")
            return QueryDocumentsResponse(
                success=False,
                question=request.question,
                answer=f"Error: {e.message}",
                sources=[],
                num_sources=0,
                error=str(e)
            )
            
        except Exception as e:
            logger.error(f"Unexpected error during query: {e}", exc_info=True)
            return QueryDocumentsResponse(
                success=False,
                question=request.question,
                answer=f"An unexpected error occurred: {str(e)}",
                sources=[],
                num_sources=0,
                error=str(e)
            )
    
    def execute_streaming(self, request: QueryDocumentsRequest):
        """
        Execute query with streaming response
        
        Args:
            request: Query documents request
            
        Yields:
            Response chunks and metadata
        """
        try:
            logger.info(f"Processing streaming query: {request.question[:100]}...")
            
            # Step 1: Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(request.question)
            
            # Step 2: Search for relevant documents
            results = self.document_repository.hybrid_search(
                query_text=request.question,
                query_embedding=query_embedding.tolist(),
                top_k=request.top_k,
                use_pipeline=request.use_pipeline
            )
            
            # Yield sources first
            yield {
                "type": "sources",
                "data": results
            }
            
            if not results:
                yield {
                    "type": "answer_chunk",
                    "data": "No relevant documents found."
                }
                return
            
            # Step 3: Generate response with streaming
            for chunk in self.llm_service.generate_response_streaming(
                query=request.question,
                context_documents=results
            ):
                yield {
                    "type": "answer_chunk",
                    "data": chunk
                }
                
        except Exception as e:
            logger.error(f"Error in streaming query: {e}")
            yield {
                "type": "error",
                "data": str(e)
            }

