"""OpenSearch service for database operations"""
from typing import List, Dict, Any, Optional
from opensearchpy import OpenSearch, helpers
from opensearchpy.exceptions import NotFoundError, RequestError

from src.config.base_config import OpenSearchConfig
from src.core.exceptions import OpenSearchConnectionError, OpenSearchIndexError
from src.core.logger import logger


class OpenSearchService:
    """Service for OpenSearch operations"""
    
    def __init__(self, config: OpenSearchConfig):
        """
        Initialize OpenSearch service
        
        Args:
            config: OpenSearch configuration
        """
        self.config = config
        self.client: Optional[OpenSearch] = None
        self._connect()
    
    def _connect(self):
        """Connect to OpenSearch"""
        try:
            logger.info(f"Connecting to OpenSearch at {self.config.host}:{self.config.port}")
            self.client = OpenSearch(
                hosts=[{"host": self.config.host, "port": self.config.port}],
                http_compress=True,
                timeout=self.config.timeout,
                max_retries=self.config.max_retries,
                retry_on_timeout=True,
            )
            
            # Verify connection
            info = self.client.info()
            logger.info(f"Successfully connected to OpenSearch {info['version']['number']}")
            
        except Exception as e:
            logger.error(f"Failed to connect to OpenSearch: {e}")
            raise OpenSearchConnectionError(
                "Failed to connect to OpenSearch",
                details={
                    "host": self.config.host,
                    "port": self.config.port,
                    "error": str(e)
                }
            )
    
    def health_check(self) -> bool:
        """
        Check if OpenSearch is healthy
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            return self.client.ping()
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False
    
    def index_exists(self, index_name: Optional[str] = None) -> bool:
        """
        Check if index exists
        
        Args:
            index_name: Index name (uses default if not provided)
            
        Returns:
            True if exists, False otherwise
        """
        index_name = index_name or self.config.index_name
        try:
            return self.client.indices.exists(index=index_name)
        except Exception as e:
            logger.error(f"Failed to check index existence: {e}")
            return False
    
    def bulk_index(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Bulk index documents
        
        Args:
            documents: List of documents to index
            
        Returns:
            Result dictionary with success/failed counts
        """
        if not documents:
            return {"success": True, "indexed": 0, "failed": 0}
        
        try:
            logger.info(f"Bulk indexing {len(documents)} documents")
            success, failed = helpers.bulk(
                self.client,
                documents,
                raise_on_error=False,
                stats_only=True
            )
            
            logger.info(f"Indexed {success} documents, {len(failed) if isinstance(failed, list) else 0} failed")
            
            return {
                "success": True,
                "indexed": success,
                "failed": len(failed) if isinstance(failed, list) else 0
            }
            
        except Exception as e:
            logger.error(f"Bulk indexing failed: {e}")
            raise OpenSearchIndexError(
                "Failed to bulk index documents",
                details={"error": str(e), "num_documents": len(documents)}
            )
    
    def search(self, query_body: Dict[str, Any], index_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute search query
        
        Args:
            query_body: OpenSearch query body
            index_name: Index name (uses default if not provided)
            
        Returns:
            Search results
        """
        index_name = index_name or self.config.index_name
        
        try:
            logger.debug(f"Executing search on index: {index_name}")
            response = self.client.search(
                index=index_name,
                body=query_body
            )
            return response
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise OpenSearchIndexError(
                "Search query failed",
                details={"error": str(e), "index": index_name}
            )
    
    def search_with_pipeline(
        self,
        query_body: Dict[str, Any],
        pipeline_name: str,
        index_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute search with a specific pipeline
        
        Args:
            query_body: OpenSearch query body
            pipeline_name: Search pipeline name
            index_name: Index name (uses default if not provided)
            
        Returns:
            Search results
        """
        index_name = index_name or self.config.index_name
        
        try:
            logger.debug(f"Executing search with pipeline: {pipeline_name}")
            response = self.client.search(
                index=index_name,
                body=query_body,
                params={"search_pipeline": pipeline_name}
            )
            return response
            
        except TypeError:
            # Fallback to search without pipeline
            logger.warning(f"Pipeline parameter not supported, falling back to regular search")
            return self.search(query_body, index_name)
            
        except Exception as e:
            logger.error(f"Search with pipeline failed: {e}")
            raise OpenSearchIndexError(
                "Search with pipeline failed",
                details={"error": str(e), "pipeline": pipeline_name}
            )
    
    def delete_by_query(self, query: Dict[str, Any], index_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Delete documents matching query
        
        Args:
            query: Delete query
            index_name: Index name (uses default if not provided)
            
        Returns:
            Result with deleted count
        """
        index_name = index_name or self.config.index_name
        
        try:
            logger.info(f"Deleting documents from index: {index_name}")
            response = self.client.delete_by_query(
                index=index_name,
                body=query
            )
            
            deleted = response.get("deleted", 0)
            logger.info(f"Deleted {deleted} documents")
            
            return {
                "success": True,
                "deleted": deleted
            }
            
        except Exception as e:
            logger.error(f"Delete by query failed: {e}")
            raise OpenSearchIndexError(
                "Failed to delete documents",
                details={"error": str(e), "index": index_name}
            )
    
    def check_pipeline_exists(self, pipeline_name: str) -> bool:
        """
        Check if search pipeline exists
        
        Args:
            pipeline_name: Pipeline name
            
        Returns:
            True if exists, False otherwise
        """
        try:
            self.client.transport.perform_request(
                "GET",
                f"/_search/pipeline/{pipeline_name}"
            )
            return True
        except NotFoundError:
            return False
        except Exception as e:
            logger.warning(f"Failed to check pipeline: {e}")
            return False

