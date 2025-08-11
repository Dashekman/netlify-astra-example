from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import httpx
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class IdeaPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class IdeaStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    COMPLETED = "completed"

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    picture: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Session(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_token: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Idea(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    description: str
    category: Optional[str] = None
    tags: List[str] = []
    priority: IdeaPriority = IdeaPriority.MEDIUM
    status: IdeaStatus = IdeaStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class IdeaCreate(BaseModel):
    title: str
    description: str
    category: Optional[str] = None
    tags: List[str] = []
    priority: IdeaPriority = IdeaPriority.MEDIUM

class IdeaUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    priority: Optional[IdeaPriority] = None
    status: Optional[IdeaStatus] = None

class ProfileRequest(BaseModel):
    session_id: str

# Authentication dependency
async def get_current_user(x_session_id: Optional[str] = Header(None)):
    if not x_session_id:
        raise HTTPException(status_code=401, detail="Session ID required")
    
    session = await db.sessions.find_one({"session_token": x_session_id})
    if not session or session["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    
    user = await db.users.find_one({"id": session["user_id"]})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return User(**user)

# Auth routes
@api_router.post("/auth/profile")
async def create_profile(request: ProfileRequest):
    try:
        # Call Emergent auth API
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
                headers={"X-Session-ID": request.session_id}
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=401, detail="Invalid session ID")
            
            user_data = response.json()
            
            # Check if user exists
            existing_user = await db.users.find_one({"email": user_data["email"]})
            
            if not existing_user:
                # Create new user
                user = User(
                    email=user_data["email"],
                    name=user_data["name"],
                    picture=user_data.get("picture")
                )
                await db.users.insert_one(user.dict())
                user_id = user.id
            else:
                user_id = existing_user["id"]
            
            # Create session token
            session_token = str(uuid.uuid4())
            expires_at = datetime.utcnow() + timedelta(days=7)
            
            session = Session(
                user_id=user_id,
                session_token=session_token,
                expires_at=expires_at
            )
            
            await db.sessions.insert_one(session.dict())
            
            return {
                "user": user_data,
                "session_token": session_token,
                "expires_at": expires_at.isoformat()
            }
            
    except httpx.RequestError:
        raise HTTPException(status_code=500, detail="Authentication service unavailable")

@api_router.get("/auth/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

# Ideas routes
@api_router.post("/ideas", response_model=Idea)
async def create_idea(idea_data: IdeaCreate, current_user: User = Depends(get_current_user)):
    idea = Idea(**idea_data.dict(), user_id=current_user.id)
    await db.ideas.insert_one(idea.dict())
    return idea

@api_router.get("/ideas", response_model=List[Idea])
async def get_ideas(
    status: Optional[IdeaStatus] = None,
    category: Optional[str] = None,
    priority: Optional[IdeaPriority] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {"user_id": current_user.id}
    
    if status:
        query["status"] = status
    if category:
        query["category"] = category
    if priority:
        query["priority"] = priority
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"tags": {"$in": [{"$regex": search, "$options": "i"}]}}
        ]
    
    ideas = await db.ideas.find(query).sort("created_at", -1).to_list(1000)
    return [Idea(**idea) for idea in ideas]

@api_router.get("/ideas/{idea_id}", response_model=Idea)
async def get_idea(idea_id: str, current_user: User = Depends(get_current_user)):
    idea = await db.ideas.find_one({"id": idea_id, "user_id": current_user.id})
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    return Idea(**idea)

@api_router.put("/ideas/{idea_id}", response_model=Idea)
async def update_idea(
    idea_id: str, 
    idea_update: IdeaUpdate, 
    current_user: User = Depends(get_current_user)
):
    idea = await db.ideas.find_one({"id": idea_id, "user_id": current_user.id})
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    
    update_data = {k: v for k, v in idea_update.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    await db.ideas.update_one(
        {"id": idea_id, "user_id": current_user.id},
        {"$set": update_data}
    )
    
    updated_idea = await db.ideas.find_one({"id": idea_id, "user_id": current_user.id})
    return Idea(**updated_idea)

@api_router.delete("/ideas/{idea_id}")
async def delete_idea(idea_id: str, current_user: User = Depends(get_current_user)):
    result = await db.ideas.delete_one({"id": idea_id, "user_id": current_user.id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Idea not found")
    return {"message": "Idea deleted successfully"}

@api_router.get("/categories")
async def get_categories(current_user: User = Depends(get_current_user)):
    pipeline = [
        {"$match": {"user_id": current_user.id, "category": {"$ne": None}}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    categories = await db.ideas.aggregate(pipeline).to_list(100)
    return [{"name": cat["_id"], "count": cat["count"]} for cat in categories]

@api_router.get("/tags")
async def get_tags(current_user: User = Depends(get_current_user)):
    pipeline = [
        {"$match": {"user_id": current_user.id}},
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    tags = await db.ideas.aggregate(pipeline).to_list(100)
    return [{"name": tag["_id"], "count": tag["count"]} for tag in tags]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()