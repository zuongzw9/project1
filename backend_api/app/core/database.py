import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from supabase import create_client, Client
import redis.asyncio as aioredis
from app.core.config import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    mongo_client: Optional[AsyncIOMotorClient] = None
    mongo_db: Optional[AsyncIOMotorDatabase] = None
    supabase_client: Optional[Client] = None
    redis_client: Optional[aioredis.Redis] = None

    @classmethod
    async def connect_mongo(cls):
        try:
            logger.info("Connecting to MongoDB...")
            cls.mongo_client = AsyncIOMotorClient(
                settings.mongodb_url,
                serverSelectionTimeoutMS=2000
            )
            cls.mongo_db = cls.mongo_client[settings.MONGO_DB_NAME]
            # Quick ping to verify
            await cls.mongo_client.admin.command('ping')
            logger.info("Connected to MongoDB successfully.")
            return True
        except Exception as e:
            logger.warning(f"Failed to connect to MongoDB: {e}")
            return False

    @classmethod
    async def close_mongo(cls):
        if cls.mongo_client:
            cls.mongo_client.close()
            logger.info("Closed MongoDB connection.")

    @classmethod
    def init_supabase(cls):
        if settings.SUPABASE_URL and (settings.SUPABASE_ANON_KEY or settings.SUPABASE_SERVICE_ROLE_KEY):
            try:
                key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY
                cls.supabase_client = create_client(settings.SUPABASE_URL, key)
                logger.info("Supabase client initialized.")
                return True
            except Exception as e:
                logger.warning(f"Failed to initialize Supabase client: {e}")
                return False
        else:
            logger.info("Supabase credentials not configured yet.")
            return False

    @classmethod
    async def connect_redis(cls):
        try:
            cls.redis_client = aioredis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                decode_responses=True,
                socket_timeout=2.0
            )
            await cls.redis_client.ping()
            logger.info("Connected to Redis successfully.")
            return True
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}")
            return False

    @classmethod
    async def close_redis(cls):
        if cls.redis_client:
            await cls.redis_client.close()
            logger.info("Closed Redis connection.")

db_manager = DatabaseManager()

def get_mongo_db() -> AsyncIOMotorDatabase:
    return db_manager.mongo_db

def get_supabase() -> Optional[Client]:
    return db_manager.supabase_client

def get_redis() -> Optional[aioredis.Redis]:
    return db_manager.redis_client

