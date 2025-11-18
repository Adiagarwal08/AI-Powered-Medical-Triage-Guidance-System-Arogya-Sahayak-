"""
Local Services Agent - Google ADK implementation for finding nearby medical facilities
"""
import time
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.arogya_sahayak.models import FacilityInfo, FacilityList, AgentLog
from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.utils import get_timestamp, log_to_db, log_to_json
from src.arogya_sahayak.agents.adk_base import ADKAgent

# Try to import maps service
try:
    from src.arogya_sahayak.maps.maps_service import MapsService
    MAPS_AVAILABLE = True
except ImportError:
    MAPS_AVAILABLE = False
    print("Note: Maps service not available. Install requests package if needed.")


class LocalServicesAgent(ADKAgent):
    """ADK Agent for finding nearby open medical facilities"""
    
    def __init__(self):
        # Initialize Google ADK BaseAgent (no LLM needed for this agent)
        super().__init__(
            name="LocalServicesAgent",
            description="Agent specialized in finding nearby medical facilities including pharmacies, clinics, and hospitals using location-based services"
        )
        
        self.maps_service = None
        
        # Use OpenStreetMap service
        if MAPS_AVAILABLE:
            try:
                self.maps_service = MapsService()
                print("Using OpenStreetMap service")
            except Exception as e:
                print(f"Warning: Could not initialize maps service: {e}")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task (ADK pattern)
        
        Args:
            input_data: Must contain 'location' dict with 'lat' and 'lng' keys
        
        Returns:
            FacilityList as dictionary
        """
        location = input_data.get("location", {})
        radius = input_data.get("radius", 5000)
        facilities = self.find_nearby_facilities(location, radius)
        return facilities.model_dump()
    
    def find_nearby_facilities(
        self, 
        location: Dict[str, float], 
        radius: int = 5000
    ) -> FacilityList:
        """
        Find nearby medical facilities
        
        Args:
            location: Dict with 'lat' and 'lng' keys
            radius: Search radius in meters (default 5km)
        
        Returns:
            FacilityList with nearby facilities
        """
        start_time = time.time()
        
        try:
            if not self.maps_service:
                # Use mock data if no maps service is available
                print("⚠️  No maps service available, using mock data")
                return self.find_facilities_mock(location)
            
            # Use OpenStreetMap service
            return self._find_facilities_osm(location, radius)
            
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            log_entry = AgentLog(
                agent="LocalServicesAgent",
                query=f"Location: {location}",
                output=None,
                timestamp=get_timestamp(),
                duration_ms=duration_ms,
                error=error_msg
            )
            log_to_db(log_entry)
            log_to_json(log_entry)
            
            return FacilityList(location=location)
    
    def _find_facilities_osm(self, location: Dict[str, float], radius: int) -> FacilityList:
        """Find facilities using OpenStreetMap service"""
        start_time = time.time()
        lat = location.get('lat')
        lng = location.get('lng')
        
        if not lat or not lng or not self.maps_service:
            return FacilityList(location=location)
        
        facilities = FacilityList(location=location)
        
        # Helper function to deduplicate places by name and distance
        def deduplicate_places(places):
            seen = set()
            unique_places = []
            for place in places:
                name = place.get('name', 'Unknown').strip()
                distance = round(place.get('distance', 0), 1)
                key = (name.lower(), distance)
                if key not in seen:
                    seen.add(key)
                    unique_places.append(place)
            return unique_places
        
        # Find pharmacies
        pharmacy_results = self.maps_service.search_pharmacies(lat, lng, radius)
        pharmacy_results = deduplicate_places(pharmacy_results)
        facilities.nearest_24x7_pharmacies = [
            FacilityInfo(
                name=place.get('name', 'Unknown'),
                distance=round(place.get('distance', 0), 2),
                status=place.get('status', 'open'),
                address=place.get('address', ''),
                phone=place.get('phone', ''),
                rating=None,  # OSM doesn't provide ratings
                map_link=place.get('map_link')
            )
            for place in pharmacy_results
        ]
        
        # Find clinics
        clinic_results = self.maps_service.search_clinics(lat, lng, radius)
        clinic_results = deduplicate_places(clinic_results)
        facilities.nearest_clinics = [
            FacilityInfo(
                name=place.get('name', 'Unknown'),
                distance=round(place.get('distance', 0), 2),
                status=place.get('status', 'open'),
                address=place.get('address', ''),
                phone=place.get('phone', ''),
                rating=None,
                map_link=place.get('map_link')
            )
            for place in clinic_results
        ]
        
        # Find hospitals
        hospital_results = self.maps_service.search_hospitals(lat, lng, radius)
        hospital_results = deduplicate_places(hospital_results)
        facilities.nearest_hospitals = [
            FacilityInfo(
                name=place.get('name', 'Unknown'),
                distance=round(place.get('distance', 0), 2),
                status=place.get('status', 'open'),
                address=place.get('address', ''),
                phone=place.get('phone', ''),
                rating=None,
                map_link=place.get('map_link')
            )
            for place in hospital_results
        ]
        
        # Log activity
        duration_ms = (time.time() - start_time) * 1000
        log_entry = AgentLog(
            agent="LocalServicesAgent",
            query=f"Location: {location} (OSM)",
            output=facilities.model_dump(),
            timestamp=get_timestamp(),
            duration_ms=duration_ms
        )
        log_to_db(log_entry)
        log_to_json(log_entry)
        
        return facilities
    
    def find_facilities_mock(self, location: Dict[str, float]) -> FacilityList:
        """Mock implementation when no maps service is available"""
        return FacilityList(
            location=location,
            nearest_24x7_pharmacies=[
                FacilityInfo(
                    name="Apollo Pharmacy",
                    distance=1.2,
                    status="open",
                    address="123 Main Street",
                    phone="+91-1234567890",
                    rating=4.5
                ),
                FacilityInfo(
                    name="MedPlus",
                    distance=2.1,
                    status="open",
                    address="456 Park Avenue",
                    phone="+91-0987654321",
                    rating=4.2
                )
            ],
            nearest_clinics=[
                FacilityInfo(
                    name="City Clinic",
                    distance=0.8,
                    status="open",
                    address="789 Health Road",
                    rating=4.3
                )
            ]
        )

