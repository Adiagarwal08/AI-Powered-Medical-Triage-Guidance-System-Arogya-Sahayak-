"""
MCP Server for Arogya Sahayak Tools
Exposes PubMed and OpenStreetMap tools via Model Context Protocol
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from src.arogya_sahayak.tools.pubmed_tool import PubMedTool
from src.arogya_sahayak.maps.maps_service import MapsService


# Create server instance
server = Server("arogya-sahayak-tools")

# Tool instances
pubmed_tool = PubMedTool()
maps_service = MapsService()


@server.list_tools()
async def list_tools() -> List[Tool]:
    """List all available tools"""
    return [
        Tool(
            name="search_pubmed",
            description="Search PubMed for medical references, case studies, treatment guidelines, and medication information. Free API, no key required.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (symptoms, condition, treatment, medication name, etc.)"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 5)",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="search_nearby_places",
            description="Search for nearby places using OpenStreetMap (free, no API key required). Find healthcare facilities, pharmacies, clinics, and hospitals.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {
                        "type": "number",
                        "description": "Latitude of the search location"
                    },
                    "lng": {
                        "type": "number",
                        "description": "Longitude of the search location"
                    },
                    "query": {
                        "type": "string",
                        "description": "Type of place (e.g., 'pharmacy', 'hospital', 'clinic', 'doctors')"
                    },
                    "radius": {
                        "type": "integer",
                        "description": "Search radius in meters (default: 5000)",
                        "default": 5000
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 10)",
                        "default": 10
                    }
                },
                "required": ["lat", "lng", "query"]
            }
        ),
        Tool(
            name="search_pharmacies",
            description="Search for nearby pharmacies using OpenStreetMap.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {
                        "type": "number",
                        "description": "Latitude of the search location"
                    },
                    "lng": {
                        "type": "number",
                        "description": "Longitude of the search location"
                    },
                    "radius": {
                        "type": "integer",
                        "description": "Search radius in meters (default: 5000)",
                        "default": 5000
                    }
                },
                "required": ["lat", "lng"]
            }
        ),
        Tool(
            name="search_hospitals",
            description="Search for nearby hospitals using OpenStreetMap.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {
                        "type": "number",
                        "description": "Latitude of the search location"
                    },
                    "lng": {
                        "type": "number",
                        "description": "Longitude of the search location"
                    },
                    "radius": {
                        "type": "integer",
                        "description": "Search radius in meters (default: 5000)",
                        "default": 5000
                    }
                },
                "required": ["lat", "lng"]
            }
        ),
        Tool(
            name="search_clinics",
            description="Search for nearby clinics using OpenStreetMap.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {
                        "type": "number",
                        "description": "Latitude of the search location"
                    },
                    "lng": {
                        "type": "number",
                        "description": "Longitude of the search location"
                    },
                    "radius": {
                        "type": "integer",
                        "description": "Search radius in meters (default: 5000)",
                        "default": 5000
                    }
                },
                "required": ["lat", "lng"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Execute a tool call"""
    try:
        if name == "search_pubmed":
            query = arguments.get("query", "")
            max_results = arguments.get("max_results", 5)
            result = pubmed_tool.search_summaries(query, max_results=max_results)
            return [TextContent(type="text", text=result)]
        
        elif name == "search_nearby_places":
            lat = arguments.get("lat")
            lng = arguments.get("lng")
            query = arguments.get("query", "")
            radius = arguments.get("radius", 5000)
            limit = arguments.get("limit", 10)
            
            places = maps_service.search_nearby_places(lat, lng, query, radius, limit)
            
            if not places:
                result = f"No {query} found within {radius/1000:.1f} km of the specified location."
            else:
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
            
            return [TextContent(type="text", text=result)]
        
        elif name == "search_pharmacies":
            lat = arguments.get("lat")
            lng = arguments.get("lng")
            radius = arguments.get("radius", 5000)
            places = maps_service.search_pharmacies(lat, lng, radius)
            
            if not places:
                result = f"No pharmacies found within {radius/1000:.1f} km."
            else:
                result = f"Found {len(places)} pharmacy(ies) nearby:\n\n"
                for i, place in enumerate(places, 1):
                    result += f"{i}. **{place.get('name', 'Unknown')}**\n"
                    result += f"   - Distance: {place.get('distance', 0):.1f} km\n"
                    result += f"   - Address: {place.get('address', 'Address not available')}\n"
                    if place.get('map_link'):
                        result += f"   - Map: {place.get('map_link')}\n"
                    result += "\n"
            
            return [TextContent(type="text", text=result)]
        
        elif name == "search_hospitals":
            lat = arguments.get("lat")
            lng = arguments.get("lng")
            radius = arguments.get("radius", 5000)
            places = maps_service.search_hospitals(lat, lng, radius)
            
            if not places:
                result = f"No hospitals found within {radius/1000:.1f} km."
            else:
                result = f"Found {len(places)} hospital(s) nearby:\n\n"
                for i, place in enumerate(places, 1):
                    result += f"{i}. **{place.get('name', 'Unknown')}**\n"
                    result += f"   - Distance: {place.get('distance', 0):.1f} km\n"
                    result += f"   - Address: {place.get('address', 'Address not available')}\n"
                    if place.get('map_link'):
                        result += f"   - Map: {place.get('map_link')}\n"
                    result += "\n"
            
            return [TextContent(type="text", text=result)]
        
        elif name == "search_clinics":
            lat = arguments.get("lat")
            lng = arguments.get("lng")
            radius = arguments.get("radius", 5000)
            places = maps_service.search_clinics(lat, lng, radius)
            
            if not places:
                result = f"No clinics found within {radius/1000:.1f} km."
            else:
                result = f"Found {len(places)} clinic(s) nearby:\n\n"
                for i, place in enumerate(places, 1):
                    result += f"{i}. **{place.get('name', 'Unknown')}**\n"
                    result += f"   - Distance: {place.get('distance', 0):.1f} km\n"
                    result += f"   - Address: {place.get('address', 'Address not available')}\n"
                    if place.get('map_link'):
                        result += f"   - Map: {place.get('map_link')}\n"
                    result += "\n"
            
            return [TextContent(type="text", text=result)]
        
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error executing tool {name}: {str(e)}")]


async def run_mcp_server():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(run_mcp_server())

