from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel

from db.database import get_db
from models.user import User

router = APIRouter(prefix="/api/users", tags=["Users"])

class ProfileRequest(BaseModel):
    username: str
    disability_profile: str

@router.post("/profile")
async def save_profile(req: ProfileRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()
    
    if not user:
        user = User(username=req.username, disability_profile=req.disability_profile)
        db.add(user)
    else:
        user.disability_profile = req.disability_profile
        
    await db.commit()
    await db.refresh(user)
    
    return {"status": "success", "profile": user.disability_profile}
