from sqlalchemy import Column, String, Float, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from db.database import Base

class Building(Base):
    __tablename__ = "buildings"
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    score = Column(Integer, default=100)
    has_lift = Column(Boolean, default=True)
    description = Column(String, nullable=True)
    
    # Relationship to nodes (rooms/lifts/etc)
    nodes = relationship("IndoorNode", back_populates="building", cascade="all, delete-orphan")

class IndoorNode(Base):
    __tablename__ = "indoor_nodes"
    
    id = Column(String, primary_key=True)
    building_id = Column(String, ForeignKey("buildings.id"), nullable=False)
    floor = Column(Integer, nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False) # "room", "lift", "stairs", "entrance", "corridor"
    x = Column(Float, nullable=False)
    y = Column(Float, nullable=False)
    w = Column(Float, nullable=True)
    h = Column(Float, nullable=True)
    score = Column(Integer, default=100)
    
    building = relationship("Building", back_populates="nodes")
