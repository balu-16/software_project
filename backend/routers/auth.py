from fastapi import APIRouter, HTTPException

from schemas.auth_schema import SignupRequest, LoginRequest, AuthResponse
from services.auth_service import create_user, authenticate_user, create_access_token
from core.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(tags=["Auth"])


@router.post("/auth/signup", response_model=AuthResponse)
async def signup(req: SignupRequest):
    try:
        user = await create_user(req.name, req.email, req.password)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        logger.error(
            "Signup failed",
            extra={"extra_data": {"error": str(e)}},
        )
        raise HTTPException(status_code=500, detail="Signup failed")

    token = create_access_token({"sub": user["email"], "name": user["name"]})
    return AuthResponse(token=token, user={"name": user["name"], "email": user["email"]})


@router.post("/auth/login", response_model=AuthResponse)
async def login(req: LoginRequest):
    user = await authenticate_user(req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user["email"], "name": user["name"]})
    return AuthResponse(token=token, user={"name": user["name"], "email": user["email"]})
