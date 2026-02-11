from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

_client: AsyncIOMotorClient = None
_db: AsyncIOMotorDatabase = None


async def connect_db():
    global _client, _db
    _client = AsyncIOMotorClient(
        settings.MONGODB_URI,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
    )
    _db = _client[settings.MONGODB_DB_NAME]
    try:
        await _client.admin.command("ping")
        logger.info(
            "Connected to MongoDB",
            extra={"extra_data": {"db": settings.MONGODB_DB_NAME}},
        )
    except Exception as e:
        logger.error(
            "Failed to connect to MongoDB",
            extra={"extra_data": {"error": str(e)}},
        )
        raise


async def close_db():
    global _client
    if _client:
        _client.close()
        logger.info("MongoDB connection closed")


def get_db() -> AsyncIOMotorDatabase:
    return _db
