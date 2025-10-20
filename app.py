"""RAG Chatbot - Streamlit Application (Refactored)"""
import streamlit as st
import os
import tempfile
from pathlib import Path

from src.container import get_container
from src.use_cases.index_document import IndexDocumentRequest
from src.use_cases.query_documents import QueryDocumentsRequest
from src.use_cases.manage_documents import DeleteDocumentRequest
from src.core.logger import logger
from src.core.exceptions import RAGSystemException

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "container" not in st.session_state:
    st.session_state.container = None
if "messages" not in st.session_state:
    st.session_state.messages = []


@st.cache_resource
def initialize_container():
    """Initialize dependency injection container"""
    try:
        logger.info("Initializing application container")
        container = get_container()
        
        # Perform health check
        health = container.health_check()
        if not health["opensearch"]:
            st.warning("⚠️ OpenSearch connection failed. Please check your configuration.")
        
        return container
    except Exception as e:
        logger.error(f"Failed to initialize container: {e}")
        st.error(f"Failed to initialize system: {e}")
        return None


def render_sidebar(container):
    """Render sidebar with document management"""
    with st.sidebar:
        st.header("📁 Document Management")
        
        # File upload section
        uploaded_file = st.file_uploader(
            "Upload a PDF document",
            type=['pdf'],
            help="Upload a PDF file to add to the knowledge base"
        )
        
        if uploaded_file is not None:
            # Show file info
            file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
            st.caption(f"File size: {file_size_mb:.2f} MB")
            
            if st.button("📤 Process Document", use_container_width=True):
                # Validate file size
                max_size = container.config.max_file_size_mb
                if file_size_mb > max_size:
                    st.error(f"File too large! Maximum size: {max_size} MB")
                    return
                
                with st.spinner("Processing document..."):
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_file_path = tmp_file.name
                    
                    try:
                        # Index document using use case
                        request = IndexDocumentRequest(
                            file_path=tmp_file_path,
                            document_name=uploaded_file.name
                        )
                        
                        response = container.index_document_use_case.execute(request)
                        
                        if response.success:
                            st.success(f"✅ {response.message}")
                            st.info(f"Created {response.num_chunks} chunks")
                            st.rerun()
                        else:
                            st.error(f"❌ {response.message}")
                            
                    except Exception as e:
                        logger.error(f"Error processing document: {e}")
                        st.error(f"Error: {str(e)}")
                    finally:
                        # Clean up temporary file
                        try:
                            os.unlink(tmp_file_path)
                        except:
                            pass
        
        st.divider()
        
        # List uploaded documents
        st.subheader("📚 Uploaded Documents")
        
        # Get documents using use case
        list_response = container.manage_documents_use_case.list_documents()
        
        if list_response.success and list_response.documents:
            st.caption(f"Total: {list_response.count} documents")
            
            for doc in list_response.documents:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"📄 {doc}")
                with col2:
                    if st.button("🗑️", key=f"delete_{doc}", help="Delete document"):
                        # Delete document using use case
                        delete_request = DeleteDocumentRequest(document_name=doc)
                        delete_response = container.manage_documents_use_case.delete_document(delete_request)
                        
                        if delete_response.success:
                            st.success(f"✅ Deleted {doc}")
                            st.rerun()
                        else:
                            st.error(f"❌ {delete_response.message}")
        else:
            st.info("No documents uploaded yet")
        
        st.divider()
        
        # System status
        st.subheader("🔧 System Status")
        
        # Check OpenSearch
        if container.opensearch_service.health_check():
            st.success("✅ OpenSearch connected")
        else:
            st.error("❌ OpenSearch disconnected")
        
        # Check search pipeline
        pipeline_exists = container.opensearch_service.check_pipeline_exists("nlp-search-pipeline")
        if pipeline_exists:
            st.success("✅ Search pipeline ready")
        else:
            st.warning("⚠️ Search pipeline not found")
        
        # Show statistics
        stats = container.manage_documents_use_case.get_document_stats()
        if stats.get("success"):
            st.metric("Total Chunks", stats.get("total_chunks", 0))


def render_chat(container):
    """Render main chat interface"""
    st.header("💬 Chat with Your Documents")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show sources for assistant messages
            if message["role"] == "assistant" and "sources" in message:
                sources = message["sources"]
                if sources:
                    with st.expander(f"📖 Sources ({len(sources)})"):
                        for i, source in enumerate(sources):
                            score = source.get('_score', 0)
                            source_data = source.get('_source', {})
                            doc_name = source_data.get('document_name', 'Unknown')
                            text = source_data.get('text', '')
                            
                            st.markdown(f"**Source {i+1}** - {doc_name} (Relevance: {score:.3f})")
                            st.text(text[:300] + "..." if len(text) > 300 else text)
                            st.divider()
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Check if documents exist
        list_response = container.manage_documents_use_case.list_documents()
        if not list_response.documents:
            st.warning("⚠️ Please upload some documents first!")
            return
        
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking..."):
                try:
                    # Query using use case
                    request = QueryDocumentsRequest(
                        question=prompt,
                        top_k=container.config.ollama.top_k
                    )
                    
                    response = container.query_documents_use_case.execute(request)
                    
                    if response.success:
                        # Display response
                        st.markdown(response.answer)
                        
                        # Add assistant message with sources
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response.answer,
                            "sources": response.sources
                        })
                    else:
                        error_msg = f"Error: {response.error}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_msg,
                            "sources": []
                        })
                        
                except RAGSystemException as e:
                    error_msg = f"System error: {e.message}"
                    logger.error(error_msg)
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "sources": []
                    })
                    
                except Exception as e:
                    error_msg = f"Unexpected error: {str(e)}"
                    logger.error(error_msg, exc_info=True)
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "sources": []
                    })
    
    # Action buttons
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


def main():
    """Main application"""
    st.title("🤖 RAG Chatbot")
    st.markdown("*Powered by OpenSearch, Sentence Transformers, and Ollama*")
    
    # Initialize container
    if st.session_state.container is None:
        with st.spinner("Initializing RAG system..."):
            st.session_state.container = initialize_container()
    
    if st.session_state.container is None:
        st.error("❌ Failed to initialize RAG system. Please check your configuration and try again.")
        st.stop()
    
    container = st.session_state.container
    
    # Render UI
    render_sidebar(container)
    render_chat(container)
    
    # Footer
    st.divider()
    st.caption("RAG System v2.0 - Refactored with Clean Architecture")


if __name__ == "__main__":
    main()
