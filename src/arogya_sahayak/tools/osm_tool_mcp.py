"""
OpenStreetMap API Tool - MCP-compatible wrapper
Free location services - no API key required
"""
from typing import List, Dict, Any
from langchain_core.tools import tool
from src.arogya_sahayak.maps.maps_service import MapsService


# Singleton instance
_maps_service_instance = None


def _get_maps_service():
    """Get or create MapsService instance"""
    global _maps_service_instance
    if _maps_service_instance is None:
        _maps_service_instance = MapsService()
    return _maps_service_instance


@tool
def search_nearby_places(lat: float, lng: float, query: str, radius: int = 5000, limit: int = 10) -> str:
    """
    Search for nearby places using OpenStreetMap (free, no API key required).
    
    This tool uses OpenStreetMap's Nominatim and Overpass APIs to find nearby
    healthcare facilities, pharmacies, clinics, and hospitals.
    
    Args:
        lat: Latitude of the search location
        lng: Longitude of the search location
        query: Type of place to search (e.g., "pharmacy", "hospital", "clinic", "doctors")
        radius: Search radius in meters (default: 5000, max recommended: 10000)
        limit: Maximum number of results to return (default: 10)
    
    Returns:
        Formatted string with nearby places including names, addresses, distances, and map links
    """
    try:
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
    except Exception as e:
        return f"Error searching nearby places: {str(e)}"


@tool
def search_pharmacies(lat: float, lng: float, radius: int = 5000) -> str:
    """
    Search for nearby pharmacies using OpenStreetMap.
    
    Args:
        lat: Latitude of the search location
        lng: Longitude of the search location
        radius: Search radius in meters (default: 5000)
    
    Returns:
        Formatted string with nearby pharmacies
    """
    return search_nearby_places(lat, lng, "pharmacy", radius, limit=5)


@tool
def search_hospitals(lat: float, lng: float, radius: int = 5000) -> str:
    """
    Search for nearby hospitals using OpenStreetMap.
    
    Args:
        lat: Latitude of the search location
        lng: Longitude of the search location
        radius: Search radius in meters (default: 5000)
    
    Returns:
        Formatted string with nearby hospitals
    """
    return search_nearby_places(lat, lng, "hospital", radius, limit=3)


@tool
def search_clinics(lat: float, lng: float, radius: int = 5000) -> str:
    """
    Search for nearby clinics using OpenStreetMap.
    
    Args:
        lat: Latitude of the search location
        lng: Longitude of the search location
        radius: Search radius in meters (default: 5000)
    
    Returns:
        Formatted string with nearby clinics
    """
    return search_nearby_places(lat, lng, "clinic", radius, limit=5)


# Export for MCP integration
OSMMCPTool = search_nearby_places
OSMPharmaciesTool = search_pharmacies
OSMHospitalsTool = search_hospitals
OSMClinicsTool = search_clinics

