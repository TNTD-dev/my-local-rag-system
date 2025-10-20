# 🤖 RAG System - Local Retrieval-Augmented Generation

A professional, production-ready RAG (Retrieval-Augmented Generation) system built with clean architecture principles. Upload PDF documents and ask questions powered by OpenSearch, Sentence Transformers, and Ollama.

## ✨ Features

- **📄 PDF Processing**: Extract and process PDF documents automatically
- **🔍 Hybrid Search**: Combines text-based and vector-based search using OpenSearch
- **🧠 AI-Powered Answers**: Generate contextual answers using Ollama LLMs
- **💾 Smart Caching**: Efficient embedding caching for improved performance
- **🏗️ Clean Architecture**: Modular design with dependency injection
- **📊 Comprehensive Logging**: Detailed logging for debugging and monitoring
- **✅ Type-Safe**: Pydantic-based configuration with validation
- **🧪 Well-Tested**: Unit and integration tests included

## 🏛️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Layer 1: UI (app.py)                   │ ← User tương tác
├─────────────────────────────────────────────────────────┤
│            Layer 2: Use Cases (Business Logic)          │ ← Quy trình nghiệp vụ
├─────────────────────────────────────────────────────────┤
│              Layer 3: Repository (Data Access)          │ ← Truy cập dữ liệu
├─────────────────────────────────────────────────────────┤
│               Layer 4: Services (Operations)            │ ← Thực hiện công việc
├─────────────────────────────────────────────────────────┤
│        Layer 5: Config + Core (Foundation)              │ ← Nền tảng
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Docker (for OpenSearch)
- Ollama installed locally

### 1. Clone Repository

```bash
git clone <repository-url>
cd my-local-rag-system
```

### 2. Setup OpenSearch

```bash
docker run -d \
  -p 9200:9200 \
  -e "discovery.type=single-node" \
  -e "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m" \
  opensearchproject/opensearch:latest
```

### 3. Install Dependencies

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
```

### 5. Setup Ollama

```bash
# Install Ollama from https://ollama.ai

# Pull model
ollama pull llama3.2:1b
```

### 6. Run Application

```bash
streamlit run app.py
```

Visit `http://localhost:8501` in your browser!

## ⚙️ Configuration

Configure the system via environment variables in `.env`:

```bash
# OpenSearch
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
OPENSEARCH_INDEX=documents

# Embedding
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# Chunking
CHUNK_SIZE=500
CHUNK_OVERLAP=100

# LLM
OLLAMA_MODEL=llama3.2:1b
OLLAMA_TEMPERATURE=0.7
OLLAMA_TOP_K=5

# Application
UPLOAD_FOLDER=uploaded_files
MAX_FILE_SIZE_MB=10
LOG_LEVEL=INFO
```

## 📁 Project Structure

```
my-local-rag-system/
├── app.py                      # Streamlit application
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
├── .env.example               # Environment template
│
├── src/
│   ├── __init__.py
│   ├── container.py           # Dependency injection
│   │
│   ├── core/                  # Core infrastructure
│   │   ├── exceptions.py
│   │   ├── logger.py
│   │   └── constants.py
│   │
│   ├── config/                # Configuration
│   │   └── base_config.py
│   │
│   ├── services/              # Business services
│   │   ├── embedding_service.py
│   │   ├── opensearch_service.py
│   │   ├── llm_service.py
│   │   └── text_processing_service.py
│   │
│   ├── repositories/          # Data access
│   │   └── document_repository.py
│   │
│   └── use_cases/             # Business logic
│       ├── index_document.py
│       ├── query_documents.py
│       └── manage_documents.py
│
├── logs/                      # Application logs
├── uploaded_files/            # Uploaded documents
└── notebooks/                 # Jupyter notebooks
```


## 📚 Usage Examples

### Programmatic Usage

```python
from src.container import get_container
from src.use_cases.index_document import IndexDocumentRequest
from src.use_cases.query_documents import QueryDocumentsRequest

# Get container
container = get_container()

# Index a document
request = IndexDocumentRequest(
    file_path="document.pdf",
    document_name="My Document"
)
response = container.index_document_use_case.execute(request)

# Query documents
query_request = QueryDocumentsRequest(
    question="What is the main topic?",
    top_k=5
)
query_response = container.query_documents_use_case.execute(query_request)
print(query_response.answer)
```

## 🔧 Troubleshooting

### OpenSearch Connection Issues

```bash
# Check OpenSearch is running
curl http://localhost:9200

# Check logs
docker logs <container-id>
```

### Ollama Issues

```bash
# Check Ollama is running
ollama list

# Pull model if missing
ollama pull llama3.2:1b
```

### Common Errors

1. **Module not found**: Ensure virtual environment is activated
2. **OpenSearch connection refused**: Check OpenSearch is running
3. **Out of memory**: Reduce batch size or use smaller model

## 📈 Performance Tips

1. **Enable Caching**: Set `EMBEDDING_CACHE_ENABLED=true` (default)
2. **Adjust Chunk Size**: Larger chunks = fewer embeddings but less precise
3. **Choose Appropriate Model**: Smaller models = faster but less accurate
4. **Use GPU**: Install PyTorch with CUDA for faster embeddings

