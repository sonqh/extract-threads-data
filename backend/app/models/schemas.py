"""Pydantic models for data validation"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ImageModel(BaseModel):
    """Image data model"""
    src: str
    alt: Optional[str] = ""
    type: str = "image"
    imgbb_url: Optional[str] = None

class ProductModel(BaseModel):
    """Product data model"""
    url: str
    source: str
    path: str
    platform: Optional[str] = None
    product_code: Optional[str] = None

class PostModel(BaseModel):
    """Post data model"""
    post_id: int
    caption: Optional[str] = None
    timestamp: Optional[str] = None
    images: List[ImageModel] = []
    products: List[ProductModel] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PostCreate(BaseModel):
    """Model for creating new posts"""
    caption: Optional[str] = None
    timestamp: Optional[str] = None
    images: List[dict] = []
    products: List[dict] = []

class PostUpdate(BaseModel):
    """Model for updating posts"""
    caption: Optional[str] = None
    timestamp: Optional[str] = None
    images: Optional[List[dict]] = None
    products: Optional[List[dict]] = None
