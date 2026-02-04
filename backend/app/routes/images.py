"""Images API routes"""

from fastapi import APIRouter, HTTPException, Query
from typing import List
from app.models.database import get_database

router = APIRouter()

@router.get("/")
async def get_images(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200)
):
    """Get all images from posts"""
    db = get_database()
    
    posts_with_images = await db.posts.find(
        {"imageUrls": {"$exists": True, "$ne": []}}
    ).skip(skip).limit(limit).to_list(limit)
    
    images = []
    for post in posts_with_images:
        for img_url in post.get("imageUrls", []):
            images.append({
                "post_id": post.get("excelId") or str(post["_id"]),
                "content": post.get("content", ""),
                "src": img_url,
                # Simple heuristic: if it contains 'imgbb', treat as uploaded
                "imgbb_url": img_url if "ibb.co" in img_url else None,
                "alt": ""
            })
    
    return images

@router.get("/without-url")
async def get_images_without_imgbb():
    """Get images that look like local paths (don't start with http/https)"""
    db = get_database()
    
    # Find posts where at least one image URL doesn't start with http
    posts = await db.posts.find({
        "imageUrls": {
            "$elemMatch": {
                "$not": {"$regex": "^http"}
            }
        }
    }).to_list(1000)
    
    images = []
    for post in posts:
        for img_url in post.get("imageUrls", []):
            if not img_url.startswith("http"):
                images.append({
                    "post_id": post.get("excelId") or str(post["_id"]),
                    "src": img_url,
                    "content": post.get("content", "")[:50]
                })
    
    return {
        "count": len(images),
        "images": images
    }

@router.put("/{post_id}/image")
async def update_image_url(post_id: str, image_src: str, imgbb_url: str):
    """Update URL for a specific image in a post (replace old URL with new)"""
    db = get_database()
    
    # Try by excelId
    query = {"excelId": post_id, "imageUrls": image_src}
    update = {"$set": {"imageUrls.$": imgbb_url}}
    
    result = await db.posts.update_one(query, update)
    
    if result.matched_count == 0:
        # Try by ObjectId
        try:
            from bson import ObjectId
            query = {"_id": ObjectId(post_id), "imageUrls": image_src}
            result = await db.posts.update_one(query, update)
        except:
            pass

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Post or image not found")
    
    return {"message": "Image URL updated successfully"}
