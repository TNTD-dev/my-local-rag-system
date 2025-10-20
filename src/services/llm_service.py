"""LLM service for generating responses using Ollama"""
from typing import Dict, Any, List, Optional
import ollama

from src.config.base_config import OllamaConfig
from src.core.exceptions import LLMGenerationError
from src.core.logger import logger
from src.core.constants import RAG_PROMPT_TEMPLATE


class LLMService:
    """Service for LLM operations using Ollama"""
    
    def __init__(self, config: OllamaConfig):
        """
        Initialize LLM service
        
        Args:
            config: Ollama configuration
        """
        self.config = config
    
    def generate_response(
        self,
        query: str,
        context_documents: List[Dict[str, Any]],
        model_name: Optional[str] = None,
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate response based on query and context documents
        
        Args:
            query: User query
            context_documents: Retrieved documents for context
            model_name: Model name (uses default if not provided)
            temperature: Generation temperature (uses default if not provided)
            
        Returns:
            Generated response text
        """
        model_name = model_name or self.config.model_name
        temperature = temperature or self.config.temperature
        
        try:
            # Format context from documents
            context = self._format_context(context_documents)
            
            # Create prompt
            prompt = RAG_PROMPT_TEMPLATE.format(context=context, query=query)
            
            logger.info(f"Generating response with model: {model_name}")
            logger.debug(f"Prompt length: {len(prompt)} characters")
            
            # Generate response
            response_text = ""
            for chunk in ollama.generate(
                model=model_name,
                prompt=prompt,
                stream=True,
                options={"temperature": temperature}
            ):
                response_text += chunk['response']
            
            logger.info(f"Generated response of length: {len(response_text)} characters")
            return response_text
            
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            raise LLMGenerationError(
                "Failed to generate LLM response",
                details={
                    "error": str(e),
                    "model": model_name,
                    "query_length": len(query)
                }
            )
    
    def generate_response_streaming(
        self,
        query: str,
        context_documents: List[Dict[str, Any]],
        model_name: Optional[str] = None,
        temperature: Optional[float] = None
    ):
        """
        Generate response with streaming (generator)
        
        Args:
            query: User query
            context_documents: Retrieved documents for context
            model_name: Model name (uses default if not provided)
            temperature: Generation temperature (uses default if not provided)
            
        Yields:
            Response chunks
        """
        model_name = model_name or self.config.model_name
        temperature = temperature or self.config.temperature
        
        try:
            # Format context from documents
            context = self._format_context(context_documents)
            
            # Create prompt
            prompt = RAG_PROMPT_TEMPLATE.format(context=context, query=query)
            
            logger.info(f"Generating streaming response with model: {model_name}")
            
            # Generate response with streaming
            for chunk in ollama.generate(
                model=model_name,
                prompt=prompt,
                stream=True,
                options={"temperature": temperature}
            ):
                yield chunk['response']
                
        except Exception as e:
            logger.error(f"Failed to generate streaming response: {e}")
            raise LLMGenerationError(
                "Failed to generate streaming LLM response",
                details={
                    "error": str(e),
                    "model": model_name
                }
            )
    
    def _format_context(self, documents: List[Dict[str, Any]]) -> str:
        """
        Format documents into context string
        
        Args:
            documents: List of retrieved documents
            
        Returns:
            Formatted context string
        """
        if not documents:
            return "No relevant context found."
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.get('_source', {})
            text = source.get('text', '')
            doc_name = source.get('document_name', 'Unknown')
            
            context_parts.append(f"Document {i} (Source: {doc_name}):\n{text}\n")
        
        return "\n".join(context_parts)
    
    def check_model_available(self, model_name: Optional[str] = None) -> bool:
        """
        Check if model is available
        
        Args:
            model_name: Model name to check
            
        Returns:
            True if available, False otherwise
        """
        model_name = model_name or self.config.model_name
        
        try:
            models = ollama.list()
            available_models = [m['name'] for m in models.get('models', [])]
            return model_name in available_models
        except Exception as e:
            logger.warning(f"Failed to check model availability: {e}")
            return False

