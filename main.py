"""
Main entry point for Arogya Sahayak
"""
import sys
import json
from pathlib import Path

from src.arogya_sahayak.orchestrator import ArogyaSahayakOrchestrator
from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.utils import ensure_data_dir
import os


REPORTS_DIR = Path(__file__).resolve().parent / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _geocode_location(location_str: str) -> dict:
    """
    Geocode a location string (city name, address, specific places) to coordinates
    Returns dict with 'lat', 'lng', and 'display_name' or None if geocoding fails
    Uses free OpenStreetMap Nominatim service with improved search
    """
    # Use free Nominatim geocoding
    try:
        import requests
        import time
        
        # Rate limit: 1 request per second for Nominatim
        time.sleep(1)
        
        url = "https://nominatim.openstreetmap.org/search"
        
        # Clean and format the location string
        location_clean = location_str.strip()
        
        # Try multiple search strategies
        search_queries = [
            location_clean,  # Original query
            f"{location_clean}, India",  # Add India for better results
            location_clean.replace(',', ' '),  # Remove commas
        ]
        
        headers = {
            'User-Agent': 'ArogyaSahayak/1.0'  # Required by Nominatim
        }
        
        best_result = None
        best_score = 0
        
        for query in search_queries:
            try:
                params = {
                    'q': query,
                    'format': 'json',
                    'limit': 5,  # Get multiple results to find best match
                    'addressdetails': 1,  # Get detailed address info
                    'countrycodes': 'in',  # Prefer India results
                    'extratags': 1  # Get extra tags for better matching
                }
                
                response = requests.get(url, params=params, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        # Score results based on relevance
                        for result in data:
                            importance = float(result.get('importance', 0))
                            display_name = result.get('display_name', '').lower()
                            query_lower = location_clean.lower()
                            
                            # Calculate relevance score
                            score = importance
                            
                            # Boost score if query words appear in display name
                            query_words = set(query_lower.split())
                            display_words = set(display_name.split())
                            common_words = query_words.intersection(display_words)
                            if common_words:
                                score += len(common_words) * 0.1
                            
                            # Boost if it's a place of interest (has amenity tag)
                            if result.get('type') in ['hospital', 'clinic', 'pharmacy', 'doctor']:
                                score += 0.2
                            
                            if score > best_score:
                                best_score = score
                                best_result = result
                        
                        # If we found a good result, use it
                        if best_result and best_score > 0.3:
                            break
                
                # Small delay between queries
                time.sleep(0.5)
                
            except Exception as e:
                continue
        
        if best_result:
            lat = float(best_result.get('lat', 0))
            lng = float(best_result.get('lon', 0))
            display_name = best_result.get('display_name', location_str)
            
            print(f"  [OK] Geocoded '{location_str}' to: {display_name} ({lat:.4f}, {lng:.4f})")
            return {
                "lat": lat,
                "lng": lng,
                "display_name": display_name
            }
        
    except Exception as e:
        print(f"  Note: Geocoding failed: {e}")
    
    return None


def main():
    """Main CLI interface"""
    print("=" * 60)
    print("Arogya Sahayak - AI-Powered Medical Triage System")
    print("=" * 60)
    print()
    
    # Check API key (not required if using Google Gemini)
    if not settings.openai_api_key and os.getenv("LLM_PROVIDER", "openai").lower() == "openai":
        print("WARNING: OPENAI_API_KEY not set. Some features may not work.")
        print("   Please set OPENAI_API_KEY in your .env file, or use LLM_PROVIDER=google")
        print()
    
    # Ensure data directories exist
    ensure_data_dir()
    
    # Initialize orchestrator
    orchestrator = ArogyaSahayakOrchestrator()
    
    # Interactive mode
    print("Enter your symptoms (or 'quit' to exit):")
    print()
    
    while True:
        try:
            symptoms = input("Symptoms: ").strip()
            
            if symptoms.lower() in ['quit', 'exit', 'q']:
                print("\nThank you for using Arogya Sahayak. Stay healthy!")
                break
            
            if not symptoms:
                continue
            
            # Optional: Get location
            print("\nLocation (optional - press Enter to skip):")
            print("  Format: lat,lng (e.g., 28.6139,77.2090) OR city name (e.g., Dharuhera, Haryana)")
            location_input = input("  Location: ").strip()
            
            location = None
            if location_input:
                # Try to parse as coordinates first
                if ',' in location_input:
                    parts = location_input.split(',')
                    if len(parts) == 2:
                        try:
                            # Try parsing as lat,lng
                            lat, lng = map(float, parts)
                            # Validate coordinates
                            if -90 <= lat <= 90 and -180 <= lng <= 180:
                                location = {"lat": lat, "lng": lng}
                                print(f"  ✓ Using coordinates: lat={lat}, lng={lng}")
                            else:
                                print(f"  WARNING: Coordinates out of range. lat must be -90 to 90, lng must be -180 to 180")
                        except ValueError:
                            # If not coordinates, try geocoding as city name
                            location_result = _geocode_location(location_input)
                            if location_result:
                                location = {"lat": location_result.get("lat"), "lng": location_result.get("lng")}
                    else:
                        # Multiple commas - likely a city name with state
                        location_result = _geocode_location(location_input)
                        if location_result:
                            location = {"lat": location_result.get("lat"), "lng": location_result.get("lng")}
                else:
                    # Single word or phrase - try geocoding
                    location_result = _geocode_location(location_input)
                    if location_result:
                        location = {"lat": location_result.get("lat"), "lng": location_result.get("lng")}
                
                if not location:
                    print("  WARNING: Could not determine location. Using default location (Delhi).")
            
            print("\nProcessing your query...")
            print("-" * 60)
            
            # Process query
            result = orchestrator.process_query(symptoms, location)
            
            # Display results
            if result.get("error"):
                print(f"\nERROR: {result['error']}")
            elif result.get("is_emergency"):
                print("\n*** EMERGENCY ALERT ***")
                print("=" * 60)
                alert = result.get("emergency_alert", {})
                print(f"\n{alert.get('immediate_action', 'Emergency detected')}")
                print(f"\nEmergency Number: {alert.get('emergency_number', '108')}")
                if alert.get("red_flags_detected"):
                    print(f"\nRed Flags: {', '.join(alert['red_flags_detected'])}")
            else:
                print("\nMedical Guidance Report")
                print("=" * 60)
                print(result.get("markdown_report", "No report generated"))
            
            # Option to save report
            print("\n" + "-" * 60)
            save = input("Save report to file? (y/n): ").strip().lower()
            if save == 'y':
                likely_condition = result.get('triage_result', {}).get('likely_condition', 'unknown')
                filename = f"report_{(likely_condition or 'unknown').replace(' ', '_')}.md"
                output_path = REPORTS_DIR / filename
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(result.get("markdown_report", ""))
                print(f"SUCCESS: Report saved to {output_path}")
            
            print("\n" + "=" * 60)
            print()
            
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
            break
        except Exception as e:
            print(f"\nERROR: Unexpected error: {e}")
            print("Please try again or contact support.")


if __name__ == "__main__":
    main()

