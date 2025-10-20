# 🏛️ Architecture Documentation

## Overview

This RAG system follows **Clean Architecture** principles with clear separation of concerns and dependency inversion.

## Layer Architecture

### 1. **Core Layer** (Innermost)

The foundation of the system with no external dependencies.

```
src/core/
├── exceptions.py    # Custom exception hierarchy
├── logger.py        # Logging configuration
└── constants.py     # System-wide constants
```

**Responsibilities:**
- Define business exceptions
- Configure logging infrastructure
- Define constants used across layers

**Dependencies:** None (pure Python)

### 2. **Configuration Layer**

Type-safe configuration management with validation.

```
src/config/
└── base_config.py   # Pydantic-based configuration classes
```

**Key Components:**
- `OpenSearchConfig`: Database configuration
- `EmbeddingConfig`: Model and caching settings
- `ChunkingConfig`: Text processing parameters
- `OllamaConfig`: LLM settings
- `AppConfig`: Main application configuration

**Benefits:**
- Type-safe with Pydantic validation
- Environment variable support
- Easy to test with mock configs

### 3. **Services Layer**

Business services implementing specific capabilities.

```
src/services/
├── embedding_service.py         # Embedding generation
├── opensearch_service.py        # Database operations
├── llm_service.py              # LLM inference
└── text_processing_service.py  # PDF & text processing
```

**Design Principles:**
- Single Responsibility: Each service has one purpose
- Dependency Injection: Services receive config via constructor
- Interface Segregation: Services expose only needed methods

**Example:**

```python
class EmbeddingService:
    def __init__(self, config: EmbeddingConfig):
        self.config = config
        self.model = SentenceTransformer(config.model_name)
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts)
```

### 4. **Repository Layer**

Data access abstraction following Repository Pattern.

```
src/repositories/
└── document_repository.py  # Document CRUD operations
```

**Responsibilities:**
- Abstract OpenSearch operations
- Provide clean data access interface
- Handle data transformation

**Benefits:**
- Easy to swap database implementations
- Testable with mocks
- Hides database-specific details

### 5. **Use Cases Layer**

Business logic orchestration.

```
src/use_cases/
├── index_document.py      # Document indexing workflow
├── query_documents.py     # Query & answer generation
└── manage_documents.py    # Document management
```

**Structure:**

```python
@dataclass
class IndexDocumentRequest:
    file_path: str
    document_name: Optional[str]

@dataclass
class IndexDocumentResponse:
    success: bool
    message: str
    num_chunks: int

class IndexDocumentUseCase:
    def __init__(self, text_processor, embedder, repository):
        # Dependencies injected
        
    def execute(self, request) -> IndexDocumentResponse:
        # Orchestrate business logic
```

**Benefits:**
- Clear input/output contracts
- Testable business logic
- Reusable across different UIs (Streamlit, API, CLI)

### 6. **Container (Dependency Injection)**

Manages object creation and lifetime.

```python
class Container:
    @property
    def embedding_service(self) -> EmbeddingService:
        if self._embedding_service is None:
            self._embedding_service = EmbeddingService(
                self.config.embedding
            )
        return self._embedding_service
```

**Benefits:**
- Centralized dependency management
- Lazy initialization
- Easy to mock for testing
- Singleton pattern where appropriate

### 7. **UI Layer** (Outermost)

User interface - can be Streamlit, FastAPI, CLI, etc.

```
app.py  # Streamlit UI
```

**Responsibilities:**
- Handle user interactions
- Display results
- Delegate to use cases

**Key Point:** UI depends on use cases, not vice versa.

## Dependency Flow

```
UI Layer
    ↓ depends on
Use Cases
    ↓ depends on
Repositories + Services
    ↓ depends on
Configuration + Core
```

**Golden Rule:** Dependencies point inward. Inner layers never depend on outer layers.

## Data Flow

### Document Indexing Flow

```
User uploads PDF
    ↓
Streamlit UI
    ↓
IndexDocumentUseCase.execute()
    ↓
├─→ TextProcessingService.extract_text_from_pdf()
├─→ TextProcessingService.chunk_text()
├─→ EmbeddingService.generate_embeddings()
└─→ DocumentRepository.save_chunks()
    ↓
OpenSearchService.bulk_index()
    ↓
OpenSearch Database
```

### Query Flow

```
User asks question
    ↓
Streamlit UI
    ↓
QueryDocumentsUseCase.execute()
    ↓
├─→ EmbeddingService.generate_embedding(question)
├─→ DocumentRepository.hybrid_search()
│   └─→ OpenSearchService.search_with_pipeline()
└─→ LLMService.generate_response(question, context)
    ↓
Return answer to UI
```

## Design Patterns Used

### 1. **Dependency Injection**
All dependencies are injected via constructors, not created internally.

### 2. **Repository Pattern**
Abstracts data access behind a clean interface.

### 3. **Use Case Pattern**
Each business operation is a separate use case class.

### 4. **Singleton (via Container)**
Services are created once and reused.

### 5. **Strategy Pattern**
Different embedding or LLM strategies can be swapped.

### 6. **Factory Pattern (in Container)**
Container acts as a factory for creating dependencies.

## Error Handling Strategy

### Exception Hierarchy

```
RAGSystemException (base)
├── OpenSearchConnectionError
├── OpenSearchIndexError
├── DocumentProcessingError
│   ├── FileProcessingError
│   └── ChunkingError
├── EmbeddingGenerationError
├── LLMGenerationError
├── ConfigurationError
└── ValidationError
```

### Error Handling Flow

1. **Services**: Catch low-level errors, throw custom exceptions
2. **Use Cases**: Catch service exceptions, return error responses
3. **UI**: Display error messages to user

**Example:**

```python
try:
    embeddings = self.embedding_service.generate_embeddings(texts)
except Exception as e:
    raise EmbeddingGenerationError(
        "Failed to generate embeddings",
        details={"error": str(e), "num_texts": len(texts)}
    )
```

## Testing Strategy

### Unit Tests
- Test individual services in isolation
- Mock all dependencies
- Fast execution

```python
def test_embedding_service(mock_model):
    service = EmbeddingService(config)
    result = service.generate_embedding("test")
    assert isinstance(result, np.ndarray)
```

### Integration Tests
- Test complete flows
- Use test containers for databases
- Slower but more comprehensive

```python
def test_index_document_flow(container):
    request = IndexDocumentRequest(...)
    response = container.index_document_use_case.execute(request)
    assert response.success
```

## Performance Considerations

### 1. **Caching**
- Embedding cache (LRU with TTL)
- Reduces repeated computation

### 2. **Lazy Loading**
- Services loaded only when needed
- Reduces startup time

### 3. **Batch Processing**
- Embeddings generated in batches
- More efficient GPU usage

### 4. **Connection Pooling**
- OpenSearch client maintains connection pool
- Reduces connection overhead

## Scalability

### Horizontal Scaling
- Stateless design allows multiple instances
- OpenSearch can be clustered
- Use Redis for shared cache

### Vertical Scaling
- Increase chunk batch size
- Use larger embedding models
- More RAM for caching

## Security Considerations

1. **Environment Variables**: Sensitive data in `.env`, not code
2. **Input Validation**: Pydantic validates all inputs
3. **File Size Limits**: Prevent DoS via large files
4. **SQL Injection**: Not applicable (NoSQL)
5. **Logging**: No sensitive data in logs

## Future Enhancements

1. **API Layer**: Add FastAPI for REST API
2. **Async Processing**: Background job queue for indexing
3. **Multi-tenancy**: Separate indexes per user
4. **Authentication**: Add user authentication
5. **Monitoring**: Prometheus metrics
6. **Distributed Tracing**: OpenTelemetry integration

## Conclusion

This architecture provides:
- ✅ **Maintainability**: Clear structure, easy to understand
- ✅ **Testability**: Each layer independently testable
- ✅ **Flexibility**: Easy to swap implementations
- ✅ **Scalability**: Ready for production use
- ✅ **Type Safety**: Pydantic ensures correctness

---

**Last Updated**: 2024-10-19

