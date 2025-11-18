"""
Maps Service using OpenStreetMap Nominatim API
No API key required - completely free location services
"""
import time
import math
import requests
from typing import List, Dict, Optional, Tuple
from urllib.parse import quote


class MapsService:
    """
    Maps service using OpenStreetMap Nominatim API
    No API key required, but has rate limit: 1 request per second
    """
    
    NOMINATIM_BASE_URL = "https://nominatim.openstreetmap.org"
    OVERPASS_BASE_URL = "https://overpass-api.de/api/interpreter"
    
    def __init__(self):
        self.last_request_time = 0
        self.min_request_interval = 1.0  # 1 second between requests (rate limit)
    
    def _rate_limit(self):
        """Respect Nominatim rate limit (1 request per second)"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def search_nearby_places(
        self,
        lat: float,
        lng: float,
        query: str,
        radius: int = 5000,
        limit: int = 10
    ) -> List[Dict]:
        """
        Search for nearby places using Nominatim
        
        Args:
            lat: Latitude
            lng: Longitude
            query: Search query (e.g., "pharmacy", "hospital", "clinic")
            radius: Search radius in meters
            limit: Maximum number of results
        
        Returns:
            List of place dictionaries
        """
        self._rate_limit()
        
        try:
            # Use Overpass API for more detailed POI searches
            # This is better for finding specific types of places
            overpass_query = f"""
            [out:json][timeout:25];
            (
              node["amenity"="pharmacy"](around:{radius},{lat},{lng});
              node["amenity"="hospital"](around:{radius},{lat},{lng});
              node["amenity"="clinic"](around:{radius},{lat},{lng});
              node["amenity"="doctors"](around:{radius},{lat},{lng});
              way["amenity"="pharmacy"](around:{radius},{lat},{lng});
              way["amenity"="hospital"](around:{radius},{lat},{lng});
              way["amenity"="clinic"](around:{radius},{lat},{lng});
              way["amenity"="doctors"](around:{radius},{lat},{lng});
            );
            out center;
            """
            
            # Try Overpass API first (more detailed)
            try:
                response = requests.post(
                    self.OVERPASS_BASE_URL,
                    data={'data': overpass_query},
                    headers={'User-Agent': 'ArogyaSahayak/1.0'},
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    places = []
                    
                    for element in data.get('elements', []):
                        if element.get('type') == 'node':
                            place_lat = element.get('lat')
                            place_lng = element.get('lon')
                        elif element.get('type') == 'way':
                            center = element.get('center', {})
                            place_lat = center.get('lat')
                            place_lng = center.get('lon')
                        else:
                            continue
                        
                        # Validate coordinates - skip if invalid
                        if not place_lat or not place_lng:
                            continue
                        try:
                            place_lat = float(place_lat)
                            place_lng = float(place_lng)
                        except (ValueError, TypeError):
                            continue
                        
                        # Skip if coordinates are invalid (0,0 or out of range)
                        if place_lat == 0 and place_lng == 0:
                            continue
                        if not (-90 <= place_lat <= 90) or not (-180 <= place_lng <= 180):
                            continue
                        
                        # Calculate distance
                        distance = self._calculate_distance(lat, lng, place_lat, place_lng)
                        
                        # Filter out results that are too far (more than radius + 10%)
                        max_distance_km = (radius / 1000) * 1.1  # Allow 10% tolerance
                        if distance > max_distance_km:
                            continue
                        
                        tags = element.get('tags', {})
                        name = tags.get('name', tags.get('operator', 'Unknown'))
                        
                        # Skip if name is too generic or empty
                        if not name or name.lower() in ['unknown', 'none', '']:
                            continue
                        
                        # Generate OpenStreetMap link
                        map_link = self._generate_map_link(place_lat, place_lng, lat, lng)
                        
                        place = {
                            'name': name,
                            'lat': place_lat,
                            'lng': place_lng,
                            'distance': distance,
                            'address': self._format_address(tags),
                            'type': tags.get('amenity', 'unknown'),
                            'phone': tags.get('phone', ''),
                            'opening_hours': tags.get('opening_hours', ''),
                            'status': 'open',  # Assume open (OSM doesn't provide real-time status)
                            'map_link': map_link
                        }
                        places.append(place)
                    
                    # Sort by distance
                    places.sort(key=lambda x: x['distance'])
                    return places[:limit]
                    
            except Exception as e:
                print(f"Overpass API error: {e}, falling back to Nominatim")
            
            # Fallback to Nominatim search
            self._rate_limit()
            params = {
                'q': query,
                'format': 'json',
                'lat': lat,
                'lon': lng,
                'radius': radius / 1000,  # Convert to km
                'limit': limit,
                'addressdetails': 1
            }
            
            response = requests.get(
                f"{self.NOMINATIM_BASE_URL}/search",
                params=params,
                headers={'User-Agent': 'ArogyaSahayak/1.0'},  # Required by Nominatim
                timeout=10
            )
            
            if response.status_code == 200:
                results = response.json()
                places = []
                
                for item in results:
                    try:
                        place_lat = float(item.get('lat', 0))
                        place_lng = float(item.get('lon', 0))
                    except (ValueError, TypeError):
                        continue
                    
                    # Validate coordinates - skip if invalid
                    if place_lat == 0 and place_lng == 0:
                        continue
                    if not (-90 <= place_lat <= 90) or not (-180 <= place_lng <= 180):
                        continue
                    
                    distance = self._calculate_distance(lat, lng, place_lat, place_lng)
                    
                    # Filter out results that are too far (more than radius + 10%)
                    max_distance_km = (radius / 1000) * 1.1  # Allow 10% tolerance
                    if distance > max_distance_km:
                        continue
                    
                    address = item.get('display_name', '')
                    name = item.get('display_name', '').split(',')[0] if address else 'Unknown'
                    
                    # Skip if name is too generic
                    if not name or name.lower() in ['unknown', 'none', '']:
                        continue
                    
                    # Generate OpenStreetMap link
                    map_link = self._generate_map_link(place_lat, place_lng, lat, lng)
                    
                    place = {
                        'name': name,
                        'lat': place_lat,
                        'lng': place_lng,
                        'distance': distance,
                        'address': address,
                        'type': query,
                        'phone': '',
                        'status': 'open',
                        'map_link': map_link
                    }
                    places.append(place)
                
                places.sort(key=lambda x: x['distance'])
                return places[:limit]
            
            return []
            
        except Exception as e:
            print(f"Error searching places: {e}")
            return []
    
    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two coordinates using Haversine formula (in km)"""
        R = 6371  # Earth radius in km
        
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        
        a = (math.sin(dlat/2)**2 + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlng/2)**2)
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def _format_address(self, tags: Dict) -> str:
        """Format complete address from OSM tags"""
        address_parts = []
        
        # Street address
        if tags.get('addr:housenumber') and tags.get('addr:street'):
            address_parts.append(f"{tags['addr:housenumber']} {tags['addr:street']}")
        elif tags.get('addr:street'):
            address_parts.append(tags['addr:street'])
        
        # Neighborhood/locality
        if tags.get('addr:suburb'):
            address_parts.append(tags['addr:suburb'])
        elif tags.get('addr:neighbourhood'):
            address_parts.append(tags['addr:neighbourhood'])
        
        # City
        if tags.get('addr:city'):
            address_parts.append(tags['addr:city'])
        elif tags.get('addr:town'):
            address_parts.append(tags['addr:town'])
        elif tags.get('addr:village'):
            address_parts.append(tags['addr:village'])
        
        # State/Region
        if tags.get('addr:state'):
            address_parts.append(tags['addr:state'])
        elif tags.get('addr:province'):
            address_parts.append(tags['addr:province'])
        
        # Postal code
        if tags.get('addr:postcode'):
            address_parts.append(tags['addr:postcode'])
        
        # Country (if available)
        if tags.get('addr:country'):
            address_parts.append(tags['addr:country'])
        
        return ', '.join(address_parts) if address_parts else 'Address not available'
    
    def _generate_map_link(self, lat: float, lng: float, user_lat: float = None, user_lng: float = None) -> str:
        """
        Generate OpenStreetMap directions URL
        
        Args:
            lat: Destination latitude
            lng: Destination longitude
            user_lat: User's current latitude (optional, for directions)
            user_lng: User's current longitude (optional, for directions)
        
        Returns:
            OpenStreetMap URL for directions or location
        """
        if user_lat is not None and user_lng is not None:
            # Generate directions URL from user location to facility
            return f"https://www.openstreetmap.org/directions?from={user_lat},{user_lng}&to={lat},{lng}"
        else:
            # Generate location URL
            return f"https://www.openstreetmap.org/?mlat={lat}&mlon={lng}&zoom=18"
    
    def search_pharmacies(self, lat: float, lng: float, radius: int = 5000) -> List[Dict]:
        """Search for nearby pharmacies"""
        return self.search_nearby_places(lat, lng, "pharmacy", radius, limit=5)
    
    def search_clinics(self, lat: float, lng: float, radius: int = 5000) -> List[Dict]:
        """Search for nearby clinics"""
        return self.search_nearby_places(lat, lng, "clinic", radius, limit=5)
    
    def search_hospitals(self, lat: float, lng: float, radius: int = 5000) -> List[Dict]:
        """Search for nearby hospitals"""
        return self.search_nearby_places(lat, lng, "hospital", radius, limit=3)

