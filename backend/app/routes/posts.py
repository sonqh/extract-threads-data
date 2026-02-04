"""Posts API routes"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.models.database import get_database
from app.models.schemas import PostModel, PostCreate, PostUpdate

router = APIRouter()

@router.get("/", response_model=List[dict])
async def get_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    has_images: Optional[bool] = None,
    has_products: Optional[bool] = None
):
    """Get all posts with pagination and filters"""
    db = get_database()
    
    query = {}
    if has_images is not None:
        query["imageUrls"] = {"$exists": True, "$ne": []} if has_images else []
    # Legacy product support
    if has_products is not None:
        query["legacy_products"] = {"$exists": True, "$ne": []} if has_products else []
    
    posts = await db.posts.find(query).skip(skip).limit(limit).to_list(limit)
    
    # Convert ObjectId to string
    for post in posts:
        post["_id"] = str(post["_id"])
    
    return posts

@router.get("/{post_id}")
async def get_post(post_id: str):
    """Get a single post by excelId or _id"""
    db = get_database()
    # Try excelId first
    post = await db.posts.find_one({"excelId": post_id})
    if not post:
        try:
            from bson import ObjectId
            post = await db.posts.find_one({"_id": ObjectId(post_id)})
        except:
            pass
            
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    post["_id"] = str(post["_id"])
    return post

@router.post("/", status_code=201)
async def create_post(post: PostCreate):
    """Create a new post"""
    db = get_database()
    
    # Get next excelId (simple increment for demo)
    # In real app, might want UUID
    last_post = await db.posts.find_one(sort=[("createdAt", -1)])
    
    # Simple ID generation logic
    try:
        next_id = str(int(last_post["excelId"]) + 1) if last_post and last_post.get("excelId") and last_post["excelId"].isdigit() else "1"
    except:
        next_id = "1"
    
    post_dict = post.dict()
    post_dict["excelId"] = next_id
    post_dict["status"] = "DRAFT" 
    post_dict["createdAt"] = datetime.utcnow()
    post_dict["updatedAt"] = datetime.utcnow()
    
    result = await db.posts.insert_one(post_dict)
    
    return {"id": str(result.inserted_id), "excelId": next_id}

@router.put("/{post_id}")
async def update_post(post_id: str, post: PostUpdate):
    """Update a post"""
    db = get_database()
    
    update_data = {k: v for k, v in post.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    update_data["updatedAt"] = datetime.utcnow()

    # Try update by excelId
    result = await db.posts.update_one(
        {"excelId": post_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        # Try by ObjectId
        try:
            from bson import ObjectId
            result = await db.posts.update_one(
                {"_id": ObjectId(post_id)},
                {"$set": update_data}
            )
        except:
            pass

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return {"message": "Post updated successfully"}

@router.delete("/{post_id}")
async def delete_post(post_id: str):
    """Delete a post"""
    db = get_database()
    
    result = await db.posts.delete_one({"excelId": post_id})
    if result.deleted_count == 0:
         try:
            from bson import ObjectId
            result = await db.posts.delete_one({"_id": ObjectId(post_id)})
         except:
             pass
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return {"message": "Post deleted successfully"}

@router.get("/search/content")
async def search_by_content(q: str = Query(..., min_length=1)):
    """Search posts by content"""
    db = get_database()
    
    posts = await db.posts.find({
        "content": {"$regex": q, "$options": "i"}
    }).to_list(100)
    
    for post in posts:
        post["_id"] = str(post["_id"])
    
    return posts
