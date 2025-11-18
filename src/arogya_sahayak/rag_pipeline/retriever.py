"""
RAG retriever for medical knowledge
"""
from typing import List, Dict, Any
# Try new import path first (langchain >= 0.1.0)
try:
    from langchain_core.documents import Document
except ImportError:
    # Fallback for older langchain versions
    from langchain.schema import Document
# Try new import path first (langchain >= 0.1.0)
try:
    from langchain_core.prompts import ChatPromptTemplate
except ImportError:
    # Fallback for older langchain versions
    from langchain.prompts import ChatPromptTemplate

from src.arogya_sahayak.rag_pipeline.vector_store import MedicalVectorStore
from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.llm import create_llm


class MedicalRetriever:
    """RAG retriever for medical knowledge base"""
    
    def __init__(self):
        self.vector_store = MedicalVectorStore()
        self.llm = create_llm()
    
    def retrieve(self, query: str, context_type: str = "general") -> List[Document]:
        """
        Retrieve relevant documents based on query
        
        Args:
            query: User query or symptom description
            context_type: Type of context needed ('triage', 'first_aid', 'general')
        """
        # Enhance query based on context type
        enhanced_query = self._enhance_query(query, context_type)
        
        # Retrieve documents
        documents = self.vector_store.similarity_search(enhanced_query)
        
        return documents
    
    def retrieve_with_context(self, query: str, context_type: str = "general") -> str:
        """
        Retrieve and format documents as context string
        
        Returns:
            Formatted context string for LLM
        """
        documents = self.retrieve(query, context_type)
        
        if not documents:
            return "No relevant medical information found in knowledge base."
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"[Source {i}]\n{doc.page_content}\n")
        
        return "\n".join(context_parts)
    
    def _enhance_query(self, query: str, context_type: str) -> str:
        """Enhance query based on context type"""
        if context_type == "triage":
            return f"symptom assessment triage: {query}"
        elif context_type == "first_aid":
            return f"first aid self-care home treatment: {query}"
        else:
            return query
    
    def load_knowledge_base(self):
        """Load existing knowledge base"""
        return self.vector_store.load_existing_store()

