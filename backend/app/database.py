from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import os
from dotenv import load_dotenv
import logging
from fastapi import HTTPException
from typing import Optional

load_dotenv()

# MongoDB configuration
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "fraud_detection_db")

# Global database client and database
mongodb_client = None
database = None

async def connect_to_mongo():
    """Create database connection"""
    global mongodb_client, database
    try:
        mongodb_client = AsyncIOMotorClient(MONGODB_URL)
        database = mongodb_client[DATABASE_NAME]
        
        # Test the connection
        await mongodb_client.admin.command('ismaster')
        logging.info("Connected to MongoDB successfully")
    except ConnectionFailure as e:
        logging.warning(f"Could not connect to MongoDB: {e}")
        logging.warning("Running in development mode without database")
        # For development, we'll continue without database
        mongodb_client = None
        database = None

async def close_mongo_connection():
    """Close database connection"""
    global mongodb_client
    if mongodb_client:
        mongodb_client.close()
        logging.info("Disconnected from MongoDB")

def get_database():
    """Get database instance"""
    global database
    if database is None:
        raise HTTPException(
            status_code=503, 
            detail="Database not available. Please ensure MongoDB is running."
        )
    return database