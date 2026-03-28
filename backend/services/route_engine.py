"""Route engine — fetch and filter accessible routes."""

import os
from dotenv import load_dotenv

load_dotenv()

MAPBOX_TOKEN = os.getenv("MAPBOX_ACCESS_TOKEN", "")


async def get_accessible_route(
    origin: str,
    destination: str,
    wheelchair: bool = False,
    avoid_stairs: bool = False,
    max_slope: float = 8.0,
) -> dict:
    """Fetch a route from an external mapping API.

    For hackathon: returns a mock response.
    For production: call Mapbox Directions API or Google Maps Directions API
    with accessibility filters.
    """
    # TODO: Replace with real Mapbox / Google Directions API call
    # Example Mapbox URL:
    #   https://api.mapbox.com/directions/v5/mapbox/walking/{origin};{destination}
    #   ?access_token={MAPBOX_TOKEN}&steps=true&geometries=geojson

    return {
        "steps": [
            {
                "instruction": f"Walk north from {origin}",
                "distance": "200 m",
                "duration": "3 min",
                "maneuver": "straight",
                "latitude": 0.0,
                "longitude": 0.0,
            },
            {
                "instruction": "Turn left",
                "distance": "150 m",
                "duration": "2 min",
                "maneuver": "left",
                "latitude": 0.0,
                "longitude": 0.0,
            },
            {
                "instruction": f"Arrive at {destination}",
                "distance": "0 m",
                "duration": "0 min",
                "maneuver": "arrive",
                "latitude": 0.0,
                "longitude": 0.0,
            },
        ],
        "total_distance": "350 m",
        "total_duration": "5 min",
        "is_accessible": wheelchair or avoid_stairs,
    }
