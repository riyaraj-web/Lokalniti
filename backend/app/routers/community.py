from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
import json
import redis.asyncio as redis

from app.database import get_db
from app.schemas.post import PostCreate, PostResponse, PostUpdate, PostUpvote
from app.models.post import Post
from app.models.user import User
from app.services.ai import ai_service
from app.config import settings

router = APIRouter(prefix="/community", tags=["Community"])

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, List[WebSocket]] = {}
        self.redis_client: redis.Redis = None
    
    async def init_redis(self):
        if not self.redis_client:
            self.redis_client = await redis.from_url(settings.REDIS_URL)
    
    async def connect(self, websocket: WebSocket, pincode: str):
        await websocket.accept()
        if pincode not in self.active_connections:
            self.active_connections[pincode] = []
        self.active_connections[pincode].append(websocket)
    
    def disconnect(self, websocket: WebSocket, pincode: str):
        if pincode in self.active_connections:
            self.active_connections[pincode].remove(websocket)
    
    async def broadcast_to_pincode(self, pincode: str, message: dict):
        if pincode in self.active_connections:
            for connection in self.active_connections[pincode]:
                try:
                    await connection.send_json(message)
                except:
                    pass
    
    async def publish_post(self, pincode: str, post_data: dict):
        await self.init_redis()
        if self.redis_client:
            await self.redis_client.publish(
                f"posts:{pincode}",
                json.dumps(post_data)
            )

manager = ConnectionManager()


@router.websocket("/ws/{pincode}")
async def websocket_endpoint(websocket: WebSocket, pincode: str):
    """WebSocket endpoint for real-time community updates"""
    await manager.connect(websocket, pincode)
    
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_json({"type": "heartbeat", "status": "ok"})
    except WebSocketDisconnect:
        manager.disconnect(websocket, pincode)


@router.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    user_phone: str,  # In production, extract from JWT token
    db: AsyncSession = Depends(get_db)
):
    """Create a new community post"""
    
    # Get user by phone (in production, use JWT)
    result = await db.execute(
        select(User).where(User.phone == user_phone)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # AI verification
    ai_verified = await ai_service.verify_post_content(post_data.content)
    
    # Create post
    new_post = Post(
        user_id=user.id,
        shop_id=post_data.shop_id,
        content=post_data.content,
        category=post_data.category,
        ai_verified=ai_verified
    )
    
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    
    # Broadcast to WebSocket clients
    post_dict = {
        "id": str(new_post.id),
        "user_id": str(new_post.user_id),
        "content": new_post.content,
        "category": new_post.category,
        "upvotes": new_post.upvotes,
        "ai_verified": new_post.ai_verified,
        "created_at": new_post.created_at.isoformat()
    }
    
    await manager.publish_post(post_data.pincode, post_dict)
    await manager.broadcast_to_pincode(post_data.pincode, {
        "type": "new_post",
        "data": post_dict
    })
    
    return PostResponse.model_validate(new_post)


@router.get("/posts/{pincode}", response_model=List[PostResponse])
async def get_posts_by_pincode(
    pincode: str,
    category: str = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Get community posts for a pincode"""
    
    # Get users in this pincode
    user_result = await db.execute(
        select(User.id).where(User.pincode == pincode)
    )
    user_ids = [row[0] for row in user_result.all()]
    
    if not user_ids:
        return []
    
    # Get posts from these users
    query = select(Post).where(Post.user_id.in_(user_ids))
    
    if category:
        query = query.where(Post.category == category)
    
    query = query.order_by(desc(Post.ai_verified), desc(Post.created_at)).limit(limit)
    
    result = await db.execute(query)
    posts = result.scalars().all()
    
    return [PostResponse.model_validate(post) for post in posts]


@router.post("/posts/{post_id}/upvote")
async def upvote_post(
    post_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Upvote a post"""
    
    result = await db.execute(
        select(Post).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    post.upvotes += 1
    await db.commit()
    
    return {"message": "Post upvoted", "upvotes": post.upvotes}


@router.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: str,
    user_phone: str,  # In production, extract from JWT
    db: AsyncSession = Depends(get_db)
):
    """Delete a post (only by owner)"""
    
    result = await db.execute(
        select(Post).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Verify ownership (in production, check JWT user_id)
    user_result = await db.execute(
        select(User).where(User.phone == user_phone)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or post.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post"
        )
    
    await db.delete(post)
    await db.commit()
    
    return None
