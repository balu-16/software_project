from datetime import datetime, timedelta, timezone
from typing import Optional

from passlib.context import CryptContext
from jose import jwt, JWTError

from core.config import settings
from core.database import get_db
from core.logger import get_logger

logger = get_logger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRY_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


async def create_user(name: str, email: str, password: str) -> dict:
    db = get_db()
    existing = await db.users.find_one({"email": email.lower()})
    if existing:
        raise ValueError("Email already registered")

    hashed = hash_password(password)
    user_doc = {
        "name": name,
        "email": email.lower(),
        "password": hashed,
        "created_at": datetime.now(timezone.utc),
    }
    result = await db.users.insert_one(user_doc)
    logger.info(
        "User created",
        extra={"extra_data": {"email": email.lower()}},
    )
    return {
        "id": str(result.inserted_id),
        "name": name,
        "email": email.lower(),
    }


async def authenticate_user(email: str, password: str) -> Optional[dict]:
    db = get_db()
    user = await db.users.find_one({"email": email.lower()})
    if not user:
        return None
    if not verify_password(password, user["password"]):
        return None
    logger.info(
        "User authenticated",
        extra={"extra_data": {"email": email.lower()}},
    )
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
    }
