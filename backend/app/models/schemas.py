"""Pydantic models for data validation"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class PostType(str, Enum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"
    CAROUSEL = "CAROUSEL"
    VIDEO = "VIDEO"

class PostStatus(str, Enum):
    DRAFT = "DRAFT"
    SCHEDULED = "SCHEDULED"
    PUBLISHING = "PUBLISHING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"

class CommentStatus(str, Enum):
    NONE = "NONE"
    PENDING = "PENDING"
    POSTING = "POSTING"
    POSTED = "POSTED"
    FAILED = "FAILED"

class PostModel(BaseModel):
    """Post data model matching Consumer App"""
    _id: Optional[str] = None
    excelId: Optional[str] = None
    topic: Optional[str] = None
    content: Optional[str] = None
    status: PostStatus = PostStatus.DRAFT
    postType: PostType = PostType.TEXT
    
    comment: Optional[str] = None
    commentStatus: CommentStatus = CommentStatus.NONE
    
    imageUrls: List[str] = []
    videoUrl: Optional[str] = None
    
    scheduledAt: Optional[datetime] = None
    publishedAt: Optional[datetime] = None
    
    # Legacy / Metadata
    legacy_products: List[dict] = []
    
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True

class PostCreate(BaseModel):
    """Model for creating new posts"""
    content: str
    postType: PostType
    imageUrls: List[str] = []
    comment: Optional[str] = None
    scheduledAt: Optional[datetime] = None

class PostUpdate(BaseModel):
    """Model for updating posts"""
    content: Optional[str] = None
    status: Optional[PostStatus] = None
    imageUrls: Optional[List[str]] = None
    comment: Optional[str] = None
    scheduledAt: Optional[datetime] = None
