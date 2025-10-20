"""Text processing service for PDF extraction and chunking"""
import re
from typing import List, Optional
from pathlib import Path
from PyPDF2 import PdfReader

from src.config.base_config import ChunkingConfig
from src.core.exceptions import FileProcessingError, ChunkingError
from src.core.logger import logger


class TextProcessingService:
    """Service for text processing operations"""
    
    def __init__(self, config: ChunkingConfig):
        """
        Initialize text processing service
        
        Args:
            config: Chunking configuration
        """
        self.config = config
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        try:
            logger.info(f"Extracting text from PDF: {file_path}")
            
            # Validate file exists
            if not Path(file_path).exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Validate file extension
            if not file_path.lower().endswith('.pdf'):
                raise ValueError(f"Not a PDF file: {file_path}")
            
            # Extract text
            reader = PdfReader(file_path)
            text = ""
            
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                text += page_text + "\n"
                logger.debug(f"Extracted {len(page_text)} characters from page {page_num}")
            
            logger.info(f"Successfully extracted {len(text)} characters from PDF")
            return text
            
        except FileNotFoundError as e:
            logger.error(f"File not found: {e}")
            raise FileProcessingError(
                "PDF file not found",
                details={"file_path": file_path}
            )
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {e}")
            raise FileProcessingError(
                "Failed to extract text from PDF",
                details={"file_path": file_path, "error": str(e)}
            )
    
    def chunk_text(
        self,
        text: str,
        chunk_size: Optional[int] = None,
        overlap: Optional[int] = None
    ) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Input text to chunk
            chunk_size: Size of each chunk (uses default if not provided)
            overlap: Overlap between chunks (uses default if not provided)
            
        Returns:
            List of text chunks
        """
        chunk_size = chunk_size or self.config.chunk_size
        overlap = overlap or self.config.chunk_overlap
        
        try:
            logger.info(f"Chunking text of length {len(text)} with chunk_size={chunk_size}, overlap={overlap}")
            
            # Clean text
            text = self._clean_text(text)
            
            if not text:
                logger.warning("Empty text after cleaning")
                return []
            
            chunks = []
            start = 0
            
            while start < len(text):
                end = start + chunk_size
                chunk = text[start:end]
                
                # Try to break at word boundary
                if end < len(text):
                    last_space = chunk.rfind(' ')
                    # Only break at word if it's not too far back
                    if last_space > chunk_size * 0.8:
                        chunk = chunk[:last_space]
                        end = start + last_space
                
                chunk = chunk.strip()
                
                # Only add chunk if it meets minimum size
                if len(chunk) >= self.config.min_chunk_size:
                    chunks.append(chunk)
                
                # Move to next chunk with overlap
                start = end - overlap
                
                # Prevent infinite loop
                if start >= len(text):
                    break
            
            logger.info(f"Created {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Failed to chunk text: {e}")
            raise ChunkingError(
                "Failed to chunk text",
                details={"error": str(e), "text_length": len(text)}
            )
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        # Replace multiple whitespaces with single space
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might cause issues
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]', '', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def validate_file_size(self, file_path: str, max_size_mb: int) -> bool:
        """
        Validate file size
        
        Args:
            file_path: Path to file
            max_size_mb: Maximum file size in MB
            
        Returns:
            True if valid, False otherwise
        """
        try:
            file_size_mb = Path(file_path).stat().st_size / (1024 * 1024)
            
            if file_size_mb > max_size_mb:
                logger.warning(f"File too large: {file_size_mb:.2f}MB > {max_size_mb}MB")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to validate file size: {e}")
            return False

