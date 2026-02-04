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
    await db.pending_review.delete_many({})
    print("🗑️  Cleared existing posts and pending reviews")
    
    valid_posts = []
    pending_posts = []
    
    # Process and validate posts
    for post in posts:
        post['created_at'] = datetime.utcnow()
        
        # --- PRIMARY CONSTRAINT VALIDATION ---
        # Decision Matrix: Has Image + Has Caption + Has Shopee Link
        
        missing_fields = []
        
        # 1. Check Image
        has_image = False
        if post.get('images') and len(post['images']) > 0:
            # Check if valid JPG (as per README requirement)
            first_img = post['images'][0]
            if first_img.get('src', '').endswith('.jpg'):
                has_image = True
        
        if not has_image:
            missing_fields.append('image')
            
        # 2. Check Caption
        has_caption = False
        if post.get('caption') and isinstance(post['caption'], str) and len(post['caption'].strip()) > 0:
            has_caption = True
            
        if not has_caption:
            missing_fields.append('caption')
            
        # 3. Check Shopee Link
        has_shopee_link = False
        if post.get('products') and len(post['products']) > 0:
            for product in post['products']:
                if product.get('platform') == 'Shopee' or 'shopee' in product.get('url', '').lower():
                    has_shopee_link = True
                    break
        
        if not has_shopee_link:
            missing_fields.append('shopee_link')
            
        # Decision & Transformation
        if has_image and has_caption and has_shopee_link:
            # Transform to match Consumer App Schema
            post_type = "TEXT"
            if post.get("images"):
                post_type = "CAROUSEL" if len(post["images"]) > 1 else "IMAGE"
                
            timestamp_dt = None
            if post.get("timestamp"):
                try:
                    # Example: "Jan 17, 2026 9:21 am"
                    timestamp_dt = datetime.strptime(post.get("timestamp"), "%b %d, %Y %I:%M %p")
                except:
                    pass

            transformed_post = {
                "excelId": str(post.get("post_id")),
                "content": post.get("caption"),
                "status": "DRAFT",
                "postType": post_type,
                "comment": post.get("comment"),
                "imageUrls": [img.get("src") for img in post.get("images", [])],
                "scheduledAt": timestamp_dt,
                "commentStatus": "PENDING" if post.get("comment") else "NONE",
                "createdAt": datetime.utcnow(),
                "updatedAt": datetime.utcnow(),
                # Keep raw products for reference if needed, or map to somewhere else
                "legacy_products": post.get("products")
            }
            valid_posts.append(transformed_post)
        else:
            # Add validation metadata for pending review
            post['validation_status'] = "incomplete"
            post['missing_fields'] = missing_fields
            post['review_status'] = "pending"
            post['flagged_at'] = datetime.utcnow()
            pending_posts.append(post)

    # Insert Valid Posts
    if valid_posts:
        result_valid = await db.posts.insert_many(valid_posts)
        print(f"✅ Imported {len(result_valid.inserted_ids)} COMPLETE posts to 'posts' collection")
    
    # Insert Pending Posts
    if pending_posts:
        result_pending = await db.pending_review.insert_many(pending_posts)
        print(f"⚠️  Routed {len(result_pending.inserted_ids)} INCOMPLETE posts to 'pending_review' collection")

    # Print Detailed Statistics
    print("\n" + "="*50)
    print("📊 IMPORT STATISTICS")
    print("="*50)
    print(f"Total Parsed Posts: {len(posts)}")
    print(f"✅ Valid Posts (Accepted): {len(valid_posts)}")
    print(f"❌ Incomplete Posts (Pending): {len(pending_posts)}")
    
    if pending_posts:
        print("\nReason Breakdown for Pending:")
        missing_counts = {}
        for p in pending_posts:
            reasons = tuple(sorted(p['missing_fields']))
            missing_counts[reasons] = missing_counts.get(reasons, 0) + 1
            
        for reason, count in missing_counts.items():
            print(f"   - Missing {list(reason)}: {count}")

    # Standard DB stats for verification
    total_images_valid = 0
    if valid_posts:
        total_images_valid = await db.posts.aggregate([
             {"$unwind": "$imageUrls"},
             {"$count": "total"}
        ]).to_list(1)
        total_images_valid = total_images_valid[0]['total'] if total_images_valid else 0

    total_products_valid = await db.posts.count_documents({"legacy_products": {"$ne": []}})
    
    print(f"📊 Statistics (Main Collection):")
    print(f"   - Total valid posts: {len(valid_posts)}")
    print(f"   - Total images in main: {total_images_valid}")
    print(f"   - Posts with products: {total_products_valid}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(import_posts_to_mongodb())
