"""Obstacle reporting service."""

from datetime import datetime

# In-memory store for hackathon; production would use the database.
_active_obstacles: list[dict] = []


async def report_obstacle(
    latitude: float,
    longitude: float,
    description: str,
    reported_by: str | None = None,
) -> dict:
    """Record a new obstacle report.

    Returns the created obstacle record.
    """
    obstacle = {
        "id": len(_active_obstacles) + 1,
        "latitude": latitude,
        "longitude": longitude,
        "description": description,
        "reported_by": reported_by,
        "reported_at": datetime.utcnow().isoformat(),
        "resolved": False,
    }
    _active_obstacles.append(obstacle)
    return obstacle


async def get_active_obstacles(
    latitude: float | None = None,
    longitude: float | None = None,
    radius_m: float = 500,
) -> list[dict]:
    """Return all unresolved obstacles, optionally filtered by proximity.

    For hackathon, returns all active obstacles without geo-filtering.
    """
    return [o for o in _active_obstacles if not o["resolved"]]
