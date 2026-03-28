"""Route Pydantic schemas (no ORM — routes are fetched from external APIs)."""

from pydantic import BaseModel


class RouteStep(BaseModel):
    instruction: str
    distance: str  # e.g. "200 m"
    duration: str  # e.g. "3 min"
    maneuver: str  # left | right | straight | uturn | arrive
    latitude: float
    longitude: float


class RouteRequest(BaseModel):
    origin: str
    destination: str
    wheelchair: bool = False
    avoid_stairs: bool = False
    max_slope: float = 8.0  # percent


class RouteResponse(BaseModel):
    steps: list[RouteStep]
    total_distance: str
    total_duration: str
    is_accessible: bool = True
