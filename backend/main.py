"""
Instagram Data Manager - FastAPI Backend
Manages extracted images, links, and comments from Meta data export
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.routes import posts, images, products
from app.models.database import db

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources"""
    # Startup
    mongodb_url = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    db.client = AsyncIOMotorClient(mongodb_url)
    db.database = db.client[os.getenv("MONGODB_DB", "instagram_data")]
    print(f"✅ Connected to MongoDB: {mongodb_url}")
    
    yield
    
    # Shutdown
    db.client.close()
    print("✅ MongoDB connection closed")

app = FastAPI(
    title="Instagram Data Manager",
    description="API to manage Instagram posts, images, and products from Meta export",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:5175"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(images.router, prefix="/api/images", tags=["images"])
app.include_router(products.router, prefix="/api/products", tags=["products"])

from fastapi.staticfiles import StaticFiles
import os

# Mount media directory to serve local images
# Assuming media is in the parent directory of backend
media_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "media")
if os.path.exists(media_path):
    app.mount("/media", StaticFiles(directory=media_path), name="media")
else:
    print(f"⚠️ Media directory not found at: {media_path}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Instagram Data Manager API",
        "version": "1.0.0"
    }

@app.get("/api/stats")
async def get_stats():
    """Get database statistics"""
    try:
        posts_count = await db.database.posts.count_documents({})
        
        # Aggregate images count
        images_result = await db.database.posts.aggregate([
            {"$unwind": "$imageUrls"},
            {"$count": "total"}
        ]).to_list(1)
        images_count = images_result[0]["total"] if images_result else 0
        
        # Aggregate products count
        products_result = await db.database.posts.aggregate([
            {"$unwind": "$legacy_products"},
            {"$count": "total"}
        ]).to_list(1)
        products_count = products_result[0]["total"] if products_result else 0
        
        return {
            "posts": posts_count,
            "images": images_count,
            "products": products_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
