"""Route directions API — fetch accessible routes from external map APIs."""

from fastapi import APIRouter, Query

from services.route_engine import get_accessible_route

router = APIRouter(prefix="/api/routes", tags=["routes"])


@router.get("/directions")
async def get_directions(
    origin: str,
    destination: str,
    wheelchair: bool = Query(False, description="Require wheelchair-accessible route"),
    avoid_stairs: bool = Query(False, description="Avoid stairs in the route"),
    max_slope: float = Query(8.0, description="Maximum slope percentage"),
):
    """Fetch a route, optionally filtered for accessibility."""
    route = await get_accessible_route(
        origin=origin,
        destination=destination,
        wheelchair=wheelchair,
        avoid_stairs=avoid_stairs,
        max_slope=max_slope,
    )
    return route


@router.get("/nearby")
async def search_nearby(
    latitude: float,
    longitude: float,
    query: str = Query("pharmacy", description="POI type to search for"),
    radius: int = Query(1000, description="Search radius in meters"),
):
    """Search for nearby points of interest."""
    # TODO: integrate with Google Places / Mapbox Geocoding
    return {
        "query": query,
        "radius": radius,
        "results": [],
        "message": "POI search not yet implemented — connect a Places API",
    }
