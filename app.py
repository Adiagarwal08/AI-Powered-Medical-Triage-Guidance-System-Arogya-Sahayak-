"""
Streamlit Web App for Arogya Sahayak
AI-Powered Medical Triage & Guidance System
"""
import streamlit as st
import sys
import os
from pathlib import Path
from typing import Dict, Optional
import time
import requests

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.arogya_sahayak.orchestrator import ArogyaSahayakOrchestrator
from src.arogya_sahayak.config.settings import settings
from src.arogya_sahayak.utils import ensure_data_dir

# Configure Streamlit page
st.set_page_config(
    page_title="Arogya Sahayak",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        padding: 1rem 0;
    }
    .emergency-alert {
        background-color: #ff4444;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def geocode_location(location_str: str) -> Optional[Dict[str, float]]:
    """
    Geocode a location string (city name, address, specific places) to coordinates
    Returns dict with 'lat', 'lng', and 'display_name' or None if geocoding fails
    Uses free OpenStreetMap Nominatim service with improved search
    """
    try:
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
            
            return {
                "lat": lat,
                "lng": lng,
                "display_name": display_name
            }
        
    except Exception as e:
        st.warning(f"Geocoding failed: {e}")
    
    return None


def parse_location_input(location_input: str) -> Optional[Dict[str, float]]:
    """
    Parse location input - can be coordinates (lat,lng) or city name
    """
    if not location_input:
        return None
    
    # Try to parse as coordinates first
    if ',' in location_input:
        parts = location_input.split(',')
        if len(parts) == 2:
            try:
                # Try parsing as lat,lng
                lat, lng = map(float, parts)
                # Validate coordinates
                if -90 <= lat <= 90 and -180 <= lng <= 180:
                    return {"lat": lat, "lng": lng}
                else:
                    st.warning("Coordinates out of range. lat must be -90 to 90, lng must be -180 to 180")
                    return None
            except ValueError:
                # If not coordinates, try geocoding as city name
                return geocode_location(location_input)
        else:
            # Multiple commas - likely a city name with state
            return geocode_location(location_input)
    else:
        # Single word or phrase - try geocoding
        return geocode_location(location_input)


def main():
    """Main Streamlit app"""
    
    # Header
    st.markdown('<h1 class="main-header">🏥 Arogya Sahayak</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #666;">AI-Powered Medical Triage & Guidance System</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for information
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown("""
        **Arogya Sahayak** provides:
        - AI-powered medical triage
        - Symptom assessment
        - Nearby facility recommendations
        - Emergency alerts
        - Personalized medical guidance
        """)
        
        st.markdown("---")
        st.header("⚙️ Configuration")
        
        # Check API key status
        api_key_status = "✅ Configured" if settings.openai_api_key else "⚠️ Not Set"
        st.markdown(f"**API Key:** {api_key_status}")
        
        if not settings.openai_api_key:
            st.info("Set `OPENAI_API_KEY` in your `.env` file, or use `LLM_PROVIDER=google`")
        
        llm_provider = os.getenv("LLM_PROVIDER", "openai").upper()
        st.markdown(f"**LLM Provider:** {llm_provider}")
        
        st.markdown("---")
        st.markdown("### 🔒 Privacy Notice")
        st.markdown("""
        This application processes your symptoms for medical triage purposes only.
        All data is processed securely and locally when possible.
        """)
    
    # Initialize orchestrator (cache it for performance)
    @st.cache_resource
    def get_orchestrator():
        ensure_data_dir()
        return ArogyaSahayakOrchestrator()
    
    # Main form
    with st.form("query_form", clear_on_submit=False):
        st.header("📝 Enter Your Information")
        
        # Symptoms input
        symptoms = st.text_area(
            "Describe your symptoms:",
            placeholder="e.g., I have been experiencing fever, cough, and body aches for the past 2 days...",
            height=100,
            help="Please provide as much detail as possible about your symptoms, duration, and any relevant information."
        )
        
        # Location input
        location_input = st.text_input(
            "Location (optional):",
            placeholder="e.g., 28.6139,77.2090 OR Delhi, India",
            help="Enter coordinates (lat,lng) or city name. If not provided, default location (Delhi) will be used."
        )
        
        # Submit button
        submitted = st.form_submit_button("🔍 Get Medical Guidance", use_container_width=True)
    
    # Process the query
    if submitted:
        if not symptoms.strip():
            st.error("⚠️ Please enter your symptoms to continue.")
        else:
            # Parse location
            location = None
            if location_input:
                with st.spinner("🔍 Locating..."):
                    location_result = parse_location_input(location_input)
                    if location_result:
                        # Extract just lat/lng for the orchestrator
                        location = {"lat": location_result.get("lat"), "lng": location_result.get("lng")}
                        display_name = location_result.get("display_name", "")
                        if display_name:
                            st.success(f"✓ Location found: {display_name} ({location['lat']:.4f}, {location['lng']:.4f})")
                        else:
                            st.success(f"✓ Location found: {location['lat']:.4f}, {location['lng']:.4f}")
                    else:
                        st.warning("⚠️ Could not determine location. Using default location (Delhi).")
            
            # Process query
            with st.spinner("🔄 Processing your query. This may take a moment..."):
                try:
                    orchestrator = get_orchestrator()
                    result = orchestrator.process_query(symptoms, location)
                    
                    # Display results
                    st.markdown("---")
                    
                    if result.get("error"):
                        st.error(f"❌ Error: {result['error']}")
                    elif result.get("is_emergency"):
                        # Emergency alert
                        st.markdown('<div class="emergency-alert">', unsafe_allow_html=True)
                        st.markdown("## 🚨 EMERGENCY ALERT")
                        st.markdown("---")
                        
                        alert = result.get("emergency_alert", {})
                        st.markdown(f"### {alert.get('immediate_action', 'Emergency detected')}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown(f"**Emergency Number:** {alert.get('emergency_number', '108')}")
                        with col2:
                            if alert.get("red_flags_detected"):
                                st.markdown(f"**Red Flags:** {', '.join(alert['red_flags_detected'])}")
                        
                        st.markdown("</div>", unsafe_allow_html=True)
                        
                        # Also show triage result
                        if result.get("triage_result"):
                            with st.expander("📊 Triage Details", expanded=False):
                                triage = result["triage_result"]
                                st.markdown(f"**Triage Level:** {triage.get('triage_level', 'Unknown')}")
                                st.markdown(f"**Likely Condition:** {triage.get('likely_condition', 'Unknown')}")
                                if triage.get('confidence'):
                                    st.markdown(f"**Confidence:** {triage['confidence']:.1%}")
                        
                    else:
                        # Regular medical guidance
                        st.markdown("## 📋 Medical Guidance Report")
                        st.markdown("---")
                        
                        # Display markdown report
                        markdown_report = result.get("markdown_report", "No report generated")
                        st.markdown(markdown_report)
                        
                        # Additional details in expanders
                        if result.get("triage_result"):
                            with st.expander("📊 Triage Assessment Details", expanded=False):
                                triage = result["triage_result"]
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.metric("Triage Level", triage.get('triage_level', 'Unknown'))
                                    st.metric("Likely Condition", triage.get('likely_condition', 'Unknown'))
                                with col2:
                                    if triage.get('confidence'):
                                        st.metric("Confidence", f"{triage['confidence']:.1%}")
                                    if triage.get('urgency_score'):
                                        st.metric("Urgency Score", f"{triage['urgency_score']:.1f}/10")
                                
                                if triage.get('recommendations'):
                                    st.markdown("**Recommendations:**")
                                    for rec in triage['recommendations']:
                                        st.markdown(f"- {rec}")
                        
                        if result.get("facilities"):
                            with st.expander("🏥 Nearby Facilities", expanded=False):
                                facilities = result["facilities"]
                                # Handle both new structure (with list of facilities) and old structure
                                facility_list = []
                                if facilities.get("facilities"):
                                    facility_list = facilities["facilities"]
                                elif facilities.get("nearest_24x7_pharmacies") or facilities.get("nearest_clinics") or facilities.get("nearest_hospitals"):
                                    facility_list = (
                                        facilities.get("nearest_24x7_pharmacies", []) +
                                        facilities.get("nearest_clinics", []) +
                                        facilities.get("nearest_hospitals", [])
                                    )
                                
                                for fac in facility_list:
                                    with st.container():
                                        st.markdown(f"### {fac.get('name', 'Unknown')}")
                                        col1, col2, col3 = st.columns(3)
                                        with col1:
                                            if fac.get('distance'):
                                                st.metric("Distance", f"{fac['distance']:.1f} km")
                                        with col2:
                                            if fac.get('category') or fac.get('type'):
                                                st.markdown(f"**Type:** {fac.get('category') or fac.get('type', 'N/A')}")
                                        with col3:
                                            if fac.get('status'):
                                                st.markdown(f"**Status:** {fac['status']}")
                                        
                                        # Complete address
                                        if fac.get('address'):
                                            st.markdown(f"**📍 Address:** {fac['address']}")
                                        
                                        # Phone number
                                        if fac.get('phone'):
                                            st.markdown(f"**📞 Phone:** {fac['phone']}")
                                        
                                        # Map link
                                        if fac.get('map_link'):
                                            st.markdown(f"**🗺️ Directions:** [Open on OpenStreetMap]({fac['map_link']})")
                                        
                                        st.markdown("---")
                        
                        # Download button
                        likely_condition = result.get('triage_result', {}).get('likely_condition', 'unknown')
                        filename = f"arogya_sahayak_report_{likely_condition.replace(' ', '_')}.md"
                        
                        st.download_button(
                            label="📥 Download Report",
                            data=markdown_report,
                            file_name=filename,
                            mime="text/markdown",
                            use_container_width=True
                        )
                    
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
                    st.exception(e)
                    st.info("💡 Please try again or contact support if the issue persists.")
    
    # Footer
    st.markdown("---")
    st.markdown(
        '<p style="text-align: center; color: #999; font-size: 0.9em;">'
        '⚠️ <strong>Disclaimer:</strong> This system provides preliminary medical guidance only. '
        'It is not a substitute for professional medical advice, diagnosis, or treatment. '
        'Always consult a qualified healthcare provider for medical concerns. '
        'In case of emergency, call 108 immediately.'
        '</p>',
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

