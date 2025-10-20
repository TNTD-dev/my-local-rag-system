
from typing import Dict, Any, List
import numpy as np

from src.container import get_container
from src.use_cases.query_documents import QueryDocumentsRequest
from src.core.logger import logger


class RAGSystem:
    """
    Legacy RAGSystem wrapper for backward compatibility
    
    Deprecated: Use Container and Use Cases directly instead
    """
    
    def __init__(self, config=None):
        """Initialize RAG system with old config"""
        logger.warning("RAGSystem class is deprecated. Use Container and Use Cases instead.")
        
        # Get container
        self.container = get_container(config)
        
        # Expose services for compatibility
        self.config = self.container.config
        self.client = self.container.opensearch_service.client
        self.embedding_model = self.container.embedding_service.model
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings (legacy method)"""
        return self.container.embedding_service.generate_embeddings(texts)
    
    def hybrid_search(self, query_text: str, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """Perform hybrid search (legacy method)"""
        return self.container.document_repository.hybrid_search(
            query_text=query_text,
            query_embedding=query_embedding,
            top_k=top_k
        )
    
    def generate_response(self, query: str, results: List[Dict], model_name: str = None) -> str:
        """Generate response (legacy method)"""
        return self.container.llm_service.generate_response(
            query=query,
            context_documents=results,
            model_name=model_name
        )
    
    def query(self, question: str, top_k: int = 3) -> Dict[str, Any]:
        """Main query method (legacy)"""
        request = QueryDocumentsRequest(question=question, top_k=top_k)
        response = self.container.query_documents_use_case.execute(request)
        
        return {
            "question": response.question,
            "response": response.answer,
            "sources": response.sources,
            "num_sources": response.num_sources
        }
    
    def check_pipeline_exists(self) -> bool:
        """Check if search pipeline exists (legacy)"""
        return self.container.opensearch_service.check_pipeline_exists("nlp-search-pipeline")
