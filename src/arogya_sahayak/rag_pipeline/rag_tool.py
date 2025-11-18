"""
RAG Tool for medical knowledge retrieval
"""
from typing import List
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from src.arogya_sahayak.rag_pipeline.utils_rag import RAGRetriever


class RAGToolInput(BaseModel):
    """Input schema for RAG Tool"""
    query: str = Field(description="Medical query or symptom description")
    k: int = Field(default=3, description="Number of documents to retrieve")


class RAGTool(BaseTool):
    """Tool for retrieving medical knowledge using RAG"""
    
    name: str = "retrieve_medical_knowledge"
    description: str = """
    Retrieve relevant medical information from the knowledge base using RAG.
    Use this to get evidence-based information about symptoms, conditions, and treatments.
    """
    args_schema: type = RAGToolInput
    
    def __init__(self, retriever: RAGRetriever = None):
        super().__init__()
        self.retriever = retriever or RAGRetriever()
        # Initialize on first use
        try:
            self.retriever.initialize()
        except:
            pass  # Will initialize when needed
    
    def _run(self, query: str, k: int = 3) -> str:
        """Execute the tool"""
        try:
            documents = self.retriever.retrieve(query, k=k)
            if not documents:
                return "No relevant information found in knowledge base."
            
            # Format retrieved documents
            context = self.retriever.format_context(documents)
            return f"Retrieved medical information:\n\n{context}"
        
        except Exception as e:
            return f"Error retrieving knowledge: {str(e)}"
    
    async def _arun(self, query: str, k: int = 3) -> str:
        """Async execution"""
        return self._run(query, k)

