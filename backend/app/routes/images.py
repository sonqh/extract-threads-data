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
        {"images": {"$exists": True, "$ne": []}}
    ).skip(skip).limit(limit).to_list(limit)
    
    images = []
    for post in posts_with_images:
        for img in post.get("images", []):
            images.append({
                "post_id": post["post_id"],
                "caption": post.get("caption", ""),
                "src": img["src"],
                "imgbb_url": img.get("imgbb_url"),
                "alt": img.get("alt", "")
            })
    
    return images

@router.get("/without-url")
async def get_images_without_imgbb():
    """Get images that haven't been uploaded to ImgBB yet"""
    db = get_database()
    
    posts = await db.posts.find({
        "images": {
            "$elemMatch": {
                "$or": [
                    {"imgbb_url": {"$exists": False}},
                    {"imgbb_url": None},
                    {"imgbb_url": ""}
                ]
            }
        }
    }).to_list(1000)
    
    images = []
    for post in posts:
        for img in post.get("images", []):
            if not img.get("imgbb_url"):
                images.append({
                    "post_id": post["post_id"],
                    "src": img["src"],
                    "caption": post.get("caption", "")[:50]
                })
    
    return {
        "count": len(images),
        "images": images
    }

@router.put("/{post_id}/image")
async def update_image_url(post_id: int, image_src: str, imgbb_url: str):
    """Update ImgBB URL for a specific image in a post"""
    db = get_database()
    
    result = await db.posts.update_one(
        {
            "post_id": post_id,
            "images.src": image_src
        },
        {
            "$set": {"images.$.imgbb_url": imgbb_url}
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Post or image not found")
    
    return {"message": "Image URL updated successfully"}
