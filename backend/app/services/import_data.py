"""Service to import data from parsed JSON files to MongoDB"""

import json
import asyncio
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

async def import_posts_to_mongodb():
    """Import posts from JSON file to MongoDB"""
    
    # Connect to MongoDB
    mongodb_url = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongodb_url)
    db = client[os.getenv("MONGODB_DB", "instagram_data")]
    
    # Path to JSON file
    json_path = Path(__file__).parent.parent.parent.parent / "your_instagram_activity/threads/parsed_data/image_caption_product_mapping.json"
    
    if not json_path.exists():
        print(f"❌ JSON file not found: {json_path}")
        return
    
    print(f"📂 Reading data from: {json_path}")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    posts = data.get('posts', [])
    
    if not posts:
        print("❌ No posts found in JSON file")
        return
    
    print(f"📊 Found {len(posts)} posts")
    
    # Clear existing data
    await db.posts.delete_many({})
    print("🗑️  Cleared existing posts")
    
    # Add created_at timestamp
    for post in posts:
        post['created_at'] = datetime.utcnow()
    
    # Insert posts
    result = await db.posts.insert_many(posts)
    
    print(f"✅ Imported {len(result.inserted_ids)} posts to MongoDB")
    
    # Print statistics
    total_images = await db.posts.aggregate([
        {"$unwind": "$images"},
        {"$count": "total"}
    ]).to_list(1)
    
    total_products = await db.posts.count_documents({"products": {"$ne": []}})
    
    print(f"📊 Statistics:")
    print(f"   - Total posts: {len(posts)}")
    print(f"   - Total images: {total_images[0]['total'] if total_images else 0}")
    print(f"   - Posts with products: {total_products}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(import_posts_to_mongodb())
