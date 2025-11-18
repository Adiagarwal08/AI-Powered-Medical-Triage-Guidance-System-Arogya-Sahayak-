# 🗺️ Maps Service - OpenStreetMap

## Overview

This project uses **OpenStreetMap (OSM)** for finding nearby medical facilities. The service is **completely free**, requires **no API key** or billing setup, and uses collaborative mapping data.

## How It Works

The system uses the free OpenStreetMap service for all location-related operations:

1. **Geocoding**: Converts location names (cities, addresses) to coordinates using Nominatim
2. **Place Search**: Finds nearby medical facilities (pharmacies, clinics, hospitals) using Overpass API

## Features

✅ **Completely Free** - No API key, no billing, no credit card required  
✅ **Real Data** - Uses OpenStreetMap, a collaborative mapping project with real facility data  
✅ **Finds Medical Facilities** - Searches for pharmacies, clinics, and hospitals  
✅ **Distance Calculation** - Calculates distances from your location  

## What You Get

The free service provides:
- **Facility Names** - Real names from OpenStreetMap
- **Addresses** - Street addresses when available
- **Distances** - Calculated distances in kilometers
- **Phone Numbers** - When available in OSM data
- **Facility Types** - Pharmacies, clinics, hospitals

## Limitations

The service has the following limitations:
- ❌ Doesn't provide real-time "open now" status (assumes facilities are open)
- ❌ Doesn't provide ratings/reviews
- ❌ May have less detailed information in some areas
- ❌ Has rate limits (1 request per second) - but this is usually fine for normal use

## Technical Details

### Services Used

1. **Overpass API** - For querying OpenStreetMap data
   - URL: `https://overpass-api.de/api/interpreter`
   - Free, no API key required
   - Used for detailed POI (Point of Interest) searches

2. **Nominatim API** - For geocoding and place searches
   - URL: `https://nominatim.openstreetmap.org`
   - Free, no API key required
   - Rate limit: 1 request per second
   - Used as fallback when Overpass doesn't return results

### Implementation

The free maps service is implemented in:
- `src/maps/free_maps_service.py` - Main service class
- `src/agents/services_agent.py` - Integration with the services agent

### Rate Limiting

The service automatically respects Nominatim's rate limit of 1 request per second. This means:
- Searches may take a few seconds
- This is usually acceptable for medical triage use cases
- The system caches results to minimize API calls

## Usage

**No setup required!** The system uses OpenStreetMap by default - no API key needed.

When you run the application, you'll see:
```
✓ Using free OpenStreetMap service (no API key required)
```

## Features & Limitations

| Feature | OpenStreetMap |
|---------|---------------|
| API Key Required | ❌ No |
| Billing Required | ❌ No |
| Real-time Status | ❌ No (assumes facilities are open) |
| Ratings/Reviews | ❌ No |
| Address Details | ✅ Good |
| Phone Numbers | ⚠️ Sometimes available |
| Coverage | ✅ Good (varies by region) |
| Cost | 🆓 Free |

## Contributing to OpenStreetMap

OpenStreetMap is a collaborative project! If you find missing medical facilities in your area, you can add them:
- Visit [OpenStreetMap.org](https://www.openstreetmap.org)
- Create a free account
- Add or edit medical facilities in your area
- Your contributions help everyone using OSM data!

## Support

If you encounter issues with the free maps service:
1. Check your internet connection
2. Verify the location coordinates are valid
3. Try a different location (OSM coverage varies)
4. Check the console for error messages

The system will automatically fall back to mock data if the free service fails.

---

**Note:** This free service makes the project accessible to everyone, regardless of budget. OpenStreetMap is community-driven and continues to improve with contributions from users worldwide!

