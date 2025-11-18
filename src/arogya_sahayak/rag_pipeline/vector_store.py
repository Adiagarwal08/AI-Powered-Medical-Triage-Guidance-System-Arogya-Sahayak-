"""
Vector store implementation for medical knowledge base
"""
from typing import List, Dict, Any
from pathlib import Path

from langchain_community.vectorstores import Chroma, FAISS
# Try new import path first (langchain >= 0.1.0)
try:
    from langchain_core.documents import Document
except ImportError:
    # Fallback for older langchain versions
    from langchain.schema import Document

from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.llm import create_embeddings


class MedicalVectorStore:
    """Vector store for medical knowledge retrieval"""
    
    def __init__(self):
        self.embeddings = create_embeddings()
        self.vector_store = None
        self._initialize_store()
    
    def _initialize_store(self):
        """Initialize vector store based on configuration"""
        Path(settings.vector_db_path).parent.mkdir(parents=True, exist_ok=True)
        
        if settings.vector_db_type.lower() == "chroma":
            self.vector_store = Chroma(
                persist_directory=settings.vector_db_path,
                embedding_function=self.embeddings
            )
        else:  # FAISS
            # FAISS doesn't have persist_directory, we'll handle persistence differently
            self.vector_store = None  # Will be created when documents are added
    
    def add_documents(self, documents: List[Document]):
        """Add documents to the vector store"""
        if settings.vector_db_type.lower() == "chroma":
            if self.vector_store is None:
                self.vector_store = Chroma.from_documents(
                    documents=documents,
                    embedding=self.embeddings,
                    persist_directory=settings.vector_db_path
                )
            else:
                self.vector_store.add_documents(documents)
                self.vector_store.persist()
        else:  # FAISS
            if self.vector_store is None:
                self.vector_store = FAISS.from_documents(
                    documents=documents,
                    embedding=self.embeddings
                )
            else:
                self.vector_store.add_documents(documents)
            # Save FAISS index
            self.vector_store.save_local(settings.vector_db_path)
    
    def similarity_search(self, query: str, k: int = None) -> List[Document]:
        """Search for similar documents"""
        if self.vector_store is None:
            return []
        
        k = k or settings.top_k_retrieval
        return self.vector_store.similarity_search(query, k=k)
    
    def similarity_search_with_score(self, query: str, k: int = None) -> List[tuple]:
        """Search for similar documents with similarity scores"""
        if self.vector_store is None:
            return []
        
        k = k or settings.top_k_retrieval
        return self.vector_store.similarity_search_with_score(query, k=k)
    
    def load_existing_store(self):
        """Load existing vector store from disk"""
        if not Path(settings.vector_db_path).exists():
            return False
        
        try:
            if settings.vector_db_type.lower() == "chroma":
                self.vector_store = Chroma(
                    persist_directory=settings.vector_db_path,
                    embedding_function=self.embeddings
                )
            else:  # FAISS
                self.vector_store = FAISS.load_local(
                    settings.vector_db_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            return True
        except Exception as e:
            print(f"Error loading vector store: {e}")
            return False

