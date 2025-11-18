"""
CrewAI Tool for Medical RAG retrieval
CrewAI uses LangChain tools, so we use function-based tool decorator for compatibility
"""
from typing import Optional
from langchain_core.tools import tool
from src.arogya_sahayak.rag_pipeline.retriever import MedicalRetriever

# Create a singleton retriever instance
_retriever_instance = None

def _get_retriever():
    """Get or create retriever instance"""
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = MedicalRetriever()
    return _retriever_instance


@tool
def retrieve_medical_knowledge(query: str, context_type: str = "general") -> str:
    """
    Retrieve relevant medical information from the knowledge base using RAG (Retrieval Augmented Generation).
    Use this tool to get evidence-based information about symptoms, conditions, treatments, and first-aid procedures.
    
    The tool searches a comprehensive medical knowledge base and returns relevant context that can be used
    for symptom assessment, triage decisions, and treatment planning.
    
    Args:
        query: Medical query or symptom description
        context_type: Type of context - 'triage' (for symptom assessment), 'first_aid' (for first-aid instructions), or 'general' (general medical information)
    
    Returns:
        Relevant medical context from the knowledge base
    """
    try:
        retriever = _get_retriever()
        context = retriever.retrieve_with_context(query, context_type=context_type)
        if not context or context == "No relevant medical information found in knowledge base.":
            return "No relevant medical information found in the knowledge base for this query."
        return context
    except Exception as e:
        return f"Error retrieving medical knowledge: {str(e)}"


# Alias for backward compatibility
MedicalRAGTool = retrieve_medical_knowledge

