import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Configuration
DOCS_PATH = "backend/rag/docs"
DB_PATH = "backend/rag/chroma_db"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def ingest_docs():
    """Load documents, split them, and store in ChromaDB."""
    print(f"[RAG Ingest] Loading documents from {DOCS_PATH}...")
    
    # Support for txt and pdf
    text_loader = DirectoryLoader(DOCS_PATH, glob="**/*.txt", loader_cls=TextLoader)
    pdf_loader = DirectoryLoader(DOCS_PATH, glob="**/*.pdf", loader_cls=PyPDFLoader)
    
    documents = text_loader.load() + pdf_loader.load()
    
    if not documents:
        print("[RAG Ingest] No documents found!")
        return

    print(f"[RAG Ingest] Spliting {len(documents)} documents...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = text_splitter.split_documents(documents)

    print(f"[RAG Ingest] Generating embeddings and creating vector store (this may take a moment)...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    
    # Create and persist the DB
    vector_db = Chroma.from_documents(
        documents=texts,
        embedding=embeddings,
        persist_directory=DB_PATH
    )
    
    print(f"[RAG Ingest] Successfully created vector DB at {DB_PATH}")

if __name__ == "__main__":
    ingest_docs()
