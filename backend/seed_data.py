import asyncio
from db.database import async_session, init_db, Base, engine
from models.building import Building, IndoorNode
from sqlalchemy import select

# --- DATA ---
BUILDINGS_DATA = [
    {"id": "bennett", "name": "Bennett University", "lat": 28.4506, "lng": 77.5843, "score": 92, "has_lift": True, "description": "Greater Noida Campus"},
    {"id": "india_gate", "name": "India Gate", "lat": 28.6129, "lng": 77.2295, "score": 100, "has_lift": True, "description": "National Monument"},
    {"id": "lotus_temple", "name": "Lotus Temple", "lat": 28.5535, "lng": 77.2588, "score": 85, "has_lift": True},
    {"id": "akshardham", "name": "Akshardham Temple", "lat": 28.6127, "lng": 77.2773, "score": 90, "has_lift": True},
    {"id": "red_fort", "name": "Red Fort", "lat": 28.6562, "lng": 77.2410, "score": 75, "has_lift": False},
]

INDOOR_NODES = [
  {"id": "f0_entrance", "building_id": "bennett", "name": "Main Entrance", "floor": 0, "type": "entrance", "x": 400, "y": 550, "score": 100, "w": 120, "h": 40},
  {"id": "f0_reception", "building_id": "bennett", "name": "Reception", "floor": 0, "type": "room", "x": 400, "y": 450, "score": 95, "w": 120, "h": 60},
  {"id": "f0_library", "building_id": "bennett", "name": "Library", "floor": 0, "type": "room", "x": 200, "y": 200, "score": 92, "w": 160, "h": 100},
  {"id": "f1_lab1", "building_id": "bennett", "name": "Computer Lab 1", "floor": 1, "type": "room", "x": 200, "y": 200, "score": 85, "w": 160, "h": 100},
  {"id": "f2_seminar", "building_id": "bennett", "name": "Seminar Hall", "floor": 2, "type": "room", "x": 200, "y": 200, "score": 83, "w": 160, "h": 100},
]

async def seed():
    print("Starting Neon Database Seeding...")
    # 1. Initialize DB (Create Tables)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with async_session() as session:
        # Check if already seeded
        existing = await session.execute(select(Building))
        if existing.scalars().first():
            print("Database already seeded. Skipping.")
            return

        print("Inserting Buildings...")
        for b in BUILDINGS_DATA:
            session.add(Building(**b))
        
        print("Inserting Indoor Nodes...")
        for n in INDOOR_NODES:
            session.add(IndoorNode(**n))
            
        await session.commit()
    print("Seeding Complete! Neon is now live with NavAI data.")

if __name__ == "__main__":
    asyncio.run(seed())
