"""Database connection manager"""

from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional

class Database:
    client: Optional[AsyncIOMotorClient] = None
    database = None

db = Database()

def get_database():
    """Get database instance"""
    return db.database
