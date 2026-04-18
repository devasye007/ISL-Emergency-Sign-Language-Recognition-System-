import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Configuration
DB_PATH = "backend/rag/chroma_db"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

class EmergencyRetriever:
    def __init__(self):
        self.db = None
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
        self._load_db()

    def _load_db(self):
        """Load the existing vector database."""
        if os.path.exists(DB_PATH):
            self.db = Chroma(
                persist_directory=DB_PATH,
                embedding_function=self.embeddings
            )
            print(f"[Retriever] Loaded vector DB from {DB_PATH}")
        else:
            print(f"[Retriever] WARNING: No vector DB found at {DB_PATH}. Run ingest.py first.")

    def get_emergency_advice(self, gesture_label: str) -> str:
        """
        Query the vector DB using the gesture label.
        Returns the most relevant advice found.
        """
        if not self.db:
            return ""

        # Query for relevant chunks
        query = f"Emergency advice and procedures for {gesture_label.replace('_', ' ')}"
        results = self.db.similarity_search(query, k=1)
        
        if results:
            return results[0].page_content
        return ""

# Singleton to avoid reloading embeddings multiple times
retriever = EmergencyRetriever()
