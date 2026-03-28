from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from models.building import Building, IndoorNode
from typing import List

router = APIRouter(prefix="/api/buildings", tags=["buildings"])

@router.get("/")
async def get_buildings(db: AsyncSession = Depends(get_db)):
    """Fetch all navigable buildings for the Delhi map."""
    result = await db.execute(select(Building))
    return result.scalars().all()

@router.get("/{building_id}/nodes")
async def get_building_nodes(building_id: str, db: AsyncSession = Depends(get_db)):
    """Fetch all indoor nodes (rooms, lifts, etc) for a specific building."""
    result = await db.execute(select(IndoorNode).where(IndoorNode.building_id == building_id))
    nodes = result.scalars().all()
    if not nodes:
        raise HTTPException(status_code=404, detail="No nodes found for this building")
    return nodes
