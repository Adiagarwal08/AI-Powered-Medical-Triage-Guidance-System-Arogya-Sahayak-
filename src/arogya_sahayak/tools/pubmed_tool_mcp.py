"""
PubMed API Tool - MCP-compatible wrapper
Free medical reference API - no API key required
"""
from typing import List, Dict, Any
from langchain_core.tools import tool
from src.arogya_sahayak.tools.pubmed_tool import PubMedTool


# Singleton instance
_pubmed_tool_instance = None


def _get_pubmed_tool():
    """Get or create PubMed tool instance"""
    global _pubmed_tool_instance
    if _pubmed_tool_instance is None:
        _pubmed_tool_instance = PubMedTool()
    return _pubmed_tool_instance


@tool
def search_pubmed(query: str, max_results: int = 5) -> str:
    """
    Search PubMed for medical references, case studies, treatment guidelines, and medication information.
    
    This tool uses the NCBI E-utilities API (completely free, no API key required) to retrieve
    medical research articles, abstracts, and clinical guidelines from PubMed.
    
    Use this tool to:
    - Find real case studies for symptoms
    - Fetch treatment guidelines for diseases
    - Get information about medications and side effects
    - Retrieve evidence-based medical information
    
    Args:
        query: Search query (symptoms, condition, treatment, medication name, etc.)
        max_results: Maximum number of results to return (default: 5, max recommended: 10)
    
    Returns:
        Formatted string with article summaries including titles, authors, abstracts, and PubMed links
    """
    try:
        pubmed_tool = _get_pubmed_tool()
        summaries = pubmed_tool.search_summaries(query, max_results=max_results)
        return summaries
    except Exception as e:
        return f"Error searching PubMed: {str(e)}"


# Export for MCP integration
PubMedMCPTool = search_pubmed

