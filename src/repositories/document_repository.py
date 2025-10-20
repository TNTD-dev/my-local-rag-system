"""Document repository for data access operations"""
from typing import List, Dict, Any, Optional
import numpy as np

from src.services.opensearch_service import OpenSearchService
from src.core.exceptions import OpenSearchIndexError
from src.core.logger import logger
from src.core.constants import DEFAULT_SEARCH_PIPELINE


class DocumentRepository:
    """Repository for document data access operations"""
    
    def __init__(self, opensearch_service: OpenSearchService, index_name: str):
        """
        Initialize document repository
        
        Args:
            opensearch_service: OpenSearch service instance
            index_name: Index name for documents
        """
        self.os_service = opensearch_service
        self.index_name = index_name
    
    def save_chunks(
        self,
        chunks: List[str],
        embeddings: np.ndarray,
        document_name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Save document chunks with embeddings
        
        Args:
            chunks: List of text chunks
            embeddings: Embedding vectors for chunks
            document_name: Name of the document
            metadata: Additional metadata
            
        Returns:
            Result dictionary
        """
        try:
            # Prepare documents for indexing
            documents = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                doc = {
                    "_index": self.index_name,
                    "_source": {
                        "text": chunk,
                        "document_name": document_name,
                        "chunk_id": i,
                        "embedding": embedding.tolist() if hasattr(embedding, 'tolist') else embedding
                    }
                }
                
                # Add metadata if provided
                if metadata:
                    doc["_source"].update(metadata)
                
                documents.append(doc)
            
            # Bulk index
            result = self.os_service.bulk_index(documents)
            
            logger.info(f"Saved {result['indexed']} chunks for document: {document_name}")
            
            return {
                "success": True,
                "document_name": document_name,
                "num_chunks": len(chunks),
                "indexed": result['indexed'],
                "failed": result['failed']
            }
            
        except Exception as e:
            logger.error(f"Failed to save chunks: {e}")
            raise OpenSearchIndexError(
                "Failed to save document chunks",
                details={
                    "document_name": document_name,
                    "num_chunks": len(chunks),
                    "error": str(e)
                }
            )
    
    def delete_by_document_name(self, document_name: str) -> Dict[str, Any]:
        """
        Delete all chunks of a document
        
        Args:
            document_name: Name of document to delete
            
        Returns:
            Result dictionary
        """
        try:
            query = {
                "query": {
                    "term": {
                        "document_name": document_name
                    }
                }
            }
            
            result = self.os_service.delete_by_query(query, self.index_name)
            
            logger.info(f"Deleted {result['deleted']} chunks for document: {document_name}")
            
            return {
                "success": True,
                "document_name": document_name,
                "deleted_count": result['deleted']
            }
            
        except Exception as e:
            logger.error(f"Failed to delete document: {e}")
            raise OpenSearchIndexError(
                "Failed to delete document",
                details={
                    "document_name": document_name,
                    "error": str(e)
                }
            )
    
    def list_all_documents(self) -> List[str]:
        """
        List all unique document names in the index
        
        Returns:
            List of document names
        """
        try:
            query = {
                "aggs": {
                    "documents": {
                        "terms": {
                            "field": "document_name",
                            "size": 1000
                        }
                    }
                },
                "size": 0
            }
            
            response = self.os_service.search(query, self.index_name)
            
            documents = []
            buckets = response.get("aggregations", {}).get("documents", {}).get("buckets", [])
            
            for bucket in buckets:
                documents.append(bucket["key"])
            
            logger.info(f"Found {len(documents)} documents in index")
            return documents
            
        except Exception as e:
            logger.error(f"Failed to list documents: {e}")
            return []
    
    def hybrid_search(
        self,
        query_text: str,
        query_embedding: List[float],
        top_k: int = 5,
        use_pipeline: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search (text + vector)
        
        Args:
            query_text: Text query
            query_embedding: Query embedding vector
            top_k: Number of results to return
            use_pipeline: Whether to use search pipeline
            
        Returns:
            List of matching documents
        """
        try:
            query_body = {
                "_source": {"exclude": ["embedding"]},
                "query": {
                    "hybrid": {
                        "queries": [
                            {"match": {"text": {"query": query_text}}},
                            {
                                "knn": {
                                    "embedding": {
                                        "vector": query_embedding,
                                        "k": top_k,
                                    }
                                }
                            },
                        ]
                    }
                },
                "size": top_k,
            }
            
            if use_pipeline and self.os_service.check_pipeline_exists(DEFAULT_SEARCH_PIPELINE):
                response = self.os_service.search_with_pipeline(
                    query_body,
                    DEFAULT_SEARCH_PIPELINE,
                    self.index_name
                )
            else:
                response = self.os_service.search(query_body, self.index_name)
            
            hits = response.get("hits", {}).get("hits", [])
            logger.info(f"Hybrid search returned {len(hits)} results")
            
            return hits
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            raise OpenSearchIndexError(
                "Hybrid search failed",
                details={
                    "query_text": query_text[:100],
                    "top_k": top_k,
                    "error": str(e)
                }
            )
    
    def get_document_count(self) -> int:
        """
        Get total number of chunks in index
        
        Returns:
            Number of chunks
        """
        try:
            response = self.os_service.client.count(index=self.index_name)
            count = response.get("count", 0)
            logger.info(f"Index contains {count} chunks")
            return count
        except Exception as e:
            logger.error(f"Failed to get document count: {e}")
            return 0
    
    def get_chunks_by_document(self, document_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all chunks for a specific document
        
        Args:
            document_name: Name of document
            limit: Maximum number of chunks to return
            
        Returns:
            List of chunks
        """
        try:
            query = {
                "query": {
                    "term": {
                        "document_name": document_name
                    }
                },
                "sort": [{"chunk_id": "asc"}],
                "size": limit
            }
            
            response = self.os_service.search(query, self.index_name)
            hits = response.get("hits", {}).get("hits", [])
            
            logger.info(f"Retrieved {len(hits)} chunks for document: {document_name}")
            return hits
            
        except Exception as e:
            logger.error(f"Failed to get chunks for document: {e}")
            return []

