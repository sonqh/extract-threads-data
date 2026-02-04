"""Products API routes"""

from fastapi import APIRouter, HTTPException, Query
from typing import List
from app.models.database import get_database

router = APIRouter()

@router.get("/")
async def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200)
):
    """Get all unique products"""
    db = get_database()
    
    # Get unique products
    pipeline = [
        {"$unwind": "$legacy_products"},
        {
            "$group": {
                "_id": "$legacy_products.url",
                "url": {"$first": "$legacy_products.url"},
                "platform": {"$first": "$legacy_products.platform"},
                "product_code": {"$first": "$legacy_products.product_code"},
                "post_count": {"$sum": 1}
            }
        },
        {"$skip": skip},
        {"$limit": limit}
    ]
    
    products = await db.posts.aggregate(pipeline).to_list(limit)
    
    return products

@router.get("/platform/{platform}")
async def get_products_by_platform(platform: str):
    """Get products filtered by platform (e.g., Shopee)"""
    db = get_database()
    
    posts = await db.posts.find({
        "legacy_products.platform": platform
    }).to_list(1000)
    
    products = []
    for post in posts:
        for product in post.get("legacy_products", []):
            if product.get("platform") == platform:
                products.append({
                    "post_id": post.get("excelId") or str(post["_id"]),
                    "content": post.get("content", "")[:50],
                    "url": product["url"],
                    "product_code": product.get("product_code")
                })
    
    return {
        "platform": platform,
        "count": len(products),
        "products": products
    }

@router.get("/stats")
async def get_product_stats():
    """Get product statistics"""
    db = get_database()
    
    pipeline = [
        {"$unwind": "$legacy_products"},
        {
            "$group": {
                "_id": "$legacy_products.platform",
                "count": {"$sum": 1}
            }
        }
    ]
    
    stats = await db.posts.aggregate(pipeline).to_list(100)
    
    total = await db.posts.count_documents({"legacy_products": {"$ne": []}})
    
    return {
        "total_posts_with_products": total,
        "by_platform": stats
    }
