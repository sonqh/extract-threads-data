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
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(images.router, prefix="/api/images", tags=["images"])
app.include_router(products.router, prefix="/api/products", tags=["products"])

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
        images_count = await db.database.images.count_documents({})
        products_count = await db.database.products.count_documents({})
        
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
