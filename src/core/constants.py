"""Constants for RAG system"""

# Default model names
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_OLLAMA_MODEL = "llama3.2:1b"

# Default chunking parameters
DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 100
MIN_CHUNK_SIZE = 50

# Default OpenSearch settings
DEFAULT_OPENSEARCH_HOST = "localhost"
DEFAULT_OPENSEARCH_PORT = 9200
DEFAULT_OPENSEARCH_INDEX = "documents"
DEFAULT_OPENSEARCH_TIMEOUT = 30
DEFAULT_OPENSEARCH_MAX_RETRIES = 3

# Search settings
DEFAULT_TOP_K = 5
DEFAULT_SEARCH_PIPELINE = "nlp-search-pipeline"

# File upload settings
DEFAULT_UPLOAD_FOLDER = "uploaded_files"
DEFAULT_MAX_FILE_SIZE_MB = 10
ALLOWED_FILE_EXTENSIONS = {".pdf"}

# Embedding settings
DEFAULT_EMBEDDING_DIMENSION = 384
DEFAULT_CACHE_SIZE = 1000
DEFAULT_CACHE_TTL = 3600  # 1 hour

# LLM settings
DEFAULT_LLM_TEMPERATURE = 0.7
DEFAULT_LLM_TIMEOUT = 120

# Prompt templates
RAG_PROMPT_TEMPLATE = """You are a helpful AI assistant. Use the following context to answer the question.
If you cannot find the answer in the context, say so.

Context:
{context}

Question: {query}

Answer: """

# Logging
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FILE = "logs/app.log"

