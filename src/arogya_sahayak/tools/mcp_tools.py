"""
MCP Tool Integration for CrewAI Agents
Provides MCP-wrapped tools for PubMed and OpenStreetMap
"""
from typing import List, Optional
try:
    from crewai.tools.mcp_tool_wrapper import MCPToolWrapper
except ImportError:
    # Fallback if MCPToolWrapper is not available
    MCPToolWrapper = None
from pydantic import BaseModel, Field

# Import the underlying functions (not the tool decorators)
from src.arogya_sahayak.tools.pubmed_tool import PubMedTool
from src.arogya_sahayak.maps.maps_service import MapsService

# Create singleton instances
_pubmed_tool_instance = None
_maps_service_instance = None

def _get_pubmed_tool():
    """Get or create PubMed tool instance"""
    global _pubmed_tool_instance
    if _pubmed_tool_instance is None:
        _pubmed_tool_instance = PubMedTool()
    return _pubmed_tool_instance

def _get_maps_service():
    """Get or create MapsService instance"""
    global _maps_service_instance
    if _maps_service_instance is None:
        _maps_service_instance = MapsService()
    return _maps_service_instance

# Plain function wrappers for StructuredTool
def _pubmed_search_func(query: str, max_results: int = 5) -> str:
    """Plain function wrapper for PubMed search"""
    pubmed_tool = _get_pubmed_tool()
    return pubmed_tool.search_summaries(query, max_results=max_results)

def _osm_places_func(lat: float, lng: float, query: str, radius: int = 5000, limit: int = 10) -> str:
    """Plain function wrapper for OSM place search"""
    maps_service = _get_maps_service()
    places = maps_service.search_nearby_places(lat, lng, query, radius, limit)
    
    if not places:
        return f"No {query} found within {radius/1000:.1f} km of the specified location."
    
    result = f"Found {len(places)} {query}(s) nearby:\n\n"
    for i, place in enumerate(places, 1):
        result += f"{i}. **{place.get('name', 'Unknown')}**\n"
        result += f"   - Distance: {place.get('distance', 0):.1f} km\n"
        result += f"   - Address: {place.get('address', 'Address not available')}\n"
        if place.get('phone'):
            result += f"   - Phone: {place.get('phone')}\n"
        if place.get('opening_hours'):
            result += f"   - Hours: {place.get('opening_hours')}\n"
        if place.get('map_link'):
            result += f"   - Map: {place.get('map_link')}\n"
        result += "\n"
    
    return result

def _osm_pharmacies_func(lat: float, lng: float, radius: int = 5000) -> str:
    """Plain function wrapper for OSM pharmacy search"""
    return _osm_places_func(lat, lng, "pharmacy", radius, limit=5)

def _osm_hospitals_func(lat: float, lng: float, radius: int = 5000) -> str:
    """Plain function wrapper for OSM hospital search"""
    return _osm_places_func(lat, lng, "hospital", radius, limit=3)

def _osm_clinics_func(lat: float, lng: float, radius: int = 5000) -> str:
    """Plain function wrapper for OSM clinic search"""
    return _osm_places_func(lat, lng, "clinic", radius, limit=5)


# For direct tool usage (when MCP server is not available)
# We'll use LangChain tools directly but structure them for MCP compatibility
from langchain_core.tools import StructuredTool
from pydantic import BaseModel as PydanticBaseModel


class PubMedSearchInput(PydanticBaseModel):
    """Input schema for PubMed search"""
    query: str = Field(description="Search query (symptoms, condition, treatment, medication name, etc.)")
    max_results: int = Field(default=5, description="Maximum number of results (default: 5)")


class OSMPlaceSearchInput(PydanticBaseModel):
    """Input schema for OSM place search"""
    lat: float = Field(description="Latitude of the search location")
    lng: float = Field(description="Longitude of the search location")
    query: str = Field(description="Type of place (e.g., 'pharmacy', 'hospital', 'clinic', 'doctors')")
    radius: int = Field(default=5000, description="Search radius in meters (default: 5000)")
    limit: int = Field(default=10, description="Maximum number of results (default: 10)")


class OSMPharmacySearchInput(PydanticBaseModel):
    """Input schema for OSM pharmacy search"""
    lat: float = Field(description="Latitude of the search location")
    lng: float = Field(description="Longitude of the search location")
    radius: int = Field(default=5000, description="Search radius in meters (default: 5000)")


class OSMHospitalSearchInput(PydanticBaseModel):
    """Input schema for OSM hospital search"""
    lat: float = Field(description="Latitude of the search location")
    lng: float = Field(description="Longitude of the search location")
    radius: int = Field(default=5000, description="Search radius in meters (default: 5000)")


class OSMClinicSearchInput(PydanticBaseModel):
    """Input schema for OSM clinic search"""
    lat: float = Field(description="Latitude of the search location")
    lng: float = Field(description="Longitude of the search location")
    radius: int = Field(default=5000, description="Search radius in meters (default: 5000)")


# Create structured tools for direct use (MCP-compatible structure)
def create_pubmed_mcp_tool():
    """Create PubMed MCP-compatible tool"""
    return StructuredTool.from_function(
        func=_pubmed_search_func,
        name="search_pubmed",
        description="Search PubMed for medical references, case studies, treatment guidelines, and medication information. Free API, no key required.",
        args_schema=PubMedSearchInput
    )


def create_osm_places_mcp_tool():
    """Create OSM places MCP-compatible tool"""
    return StructuredTool.from_function(
        func=_osm_places_func,
        name="search_nearby_places",
        description="Search for nearby places using OpenStreetMap (free, no API key required). Find healthcare facilities, pharmacies, clinics, and hospitals.",
        args_schema=OSMPlaceSearchInput
    )


def create_osm_pharmacies_mcp_tool():
    """Create OSM pharmacies MCP-compatible tool"""
    return StructuredTool.from_function(
        func=_osm_pharmacies_func,
        name="search_pharmacies",
        description="Search for nearby pharmacies using OpenStreetMap.",
        args_schema=OSMPharmacySearchInput
    )


def create_osm_hospitals_mcp_tool():
    """Create OSM hospitals MCP-compatible tool"""
    return StructuredTool.from_function(
        func=_osm_hospitals_func,
        name="search_hospitals",
        description="Search for nearby hospitals using OpenStreetMap.",
        args_schema=OSMHospitalSearchInput
    )


def create_osm_clinics_mcp_tool():
    """Create OSM clinics MCP-compatible tool"""
    return StructuredTool.from_function(
        func=_osm_clinics_func,
        name="search_clinics",
        description="Search for nearby clinics using OpenStreetMap.",
        args_schema=OSMClinicSearchInput
    )


def get_all_mcp_tools():
    """Get all MCP-compatible tools"""
    return [
        create_pubmed_mcp_tool(),
        create_osm_places_mcp_tool(),
        create_osm_pharmacies_mcp_tool(),
        create_osm_hospitals_mcp_tool(),
        create_osm_clinics_mcp_tool()
    ]


def get_pubmed_tool():
    """Get PubMed tool"""
    return create_pubmed_mcp_tool()


def get_osm_tools():
    """Get all OSM tools"""
    return [
        create_osm_places_mcp_tool(),
        create_osm_pharmacies_mcp_tool(),
        create_osm_hospitals_mcp_tool(),
        create_osm_clinics_mcp_tool()
    ]


# For MCP server-based integration (when HTTP server is available)
def create_mcp_wrapped_tools(mcp_server_url: str = "http://localhost:8000/mcp"):
    """
    Create MCP-wrapped tools using CrewAI's MCPToolWrapper
    
    Args:
        mcp_server_url: URL of the MCP server
    
    Returns:
        List of MCPToolWrapper instances
    """
    if MCPToolWrapper is None:
        raise ImportError("MCPToolWrapper is not available. Please ensure crewai[google-genai] is installed.")
    
    mcp_server_params = {"url": mcp_server_url}
    
    tools = []
    
    # PubMed tool
    pubmed_tool_schema = {
        "description": "Search PubMed for medical references, case studies, treatment guidelines, and medication information.",
        "args_schema": PubMedSearchInput
    }
    tools.append(
        MCPToolWrapper(
            mcp_server_params=mcp_server_params,
            tool_name="search_pubmed",
            tool_schema=pubmed_tool_schema,
            server_name="arogya-sahayak"
        )
    )
    
    # OSM tools
    osm_tool_schema = {
        "description": "Search for nearby places using OpenStreetMap.",
        "args_schema": OSMPlaceSearchInput
    }
    tools.append(
        MCPToolWrapper(
            mcp_server_params=mcp_server_params,
            tool_name="search_nearby_places",
            tool_schema=osm_tool_schema,
            server_name="arogya-sahayak"
        )
    )
    
    return tools

