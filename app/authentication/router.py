from urllib.parse import urlencode

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import secrets

from app.database.connection import get_db
from app.authentication.schema import UserLogin, UserSignup
from app.authentication.service import google_login, initiate_google_login, login, logout_session, refresh_session, signup_user
from core.config import settings
from core.limiter import limiter

authentication_router = APIRouter()


@limiter.limit("5/minute")
async def signup(
    request: Request,
    data: UserSignup,
    db: Session = Depends(get_db),
):
    user = await signup_user(data, db)

    return {
        "id": user.id,
        "email": user.email,
        "phone_number": user.phone_number,
        "country_code": user.country_code,
        "role": user.role,
        "is_active": user.is_active,
        "is_verified": user.is_verified,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
        "last_login_at": user.last_login_at,
    }


@limiter.limit("5/minute")
async def login_endpoint(
    request: Request,
    data: UserLogin,
    response: Response,
    db: Session = Depends(get_db),
):
    return await login(data, db, response)


async def login_google():
    try:
        state=secrets.token_urlsafe(32)
        return await initiate_google_login(state)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to initiate Google login")  



async def google_callback(
    response: Response,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    oauth_state: str | None = Cookie(
        default=None,
        alias=settings.GOOGLE_STATE_COOKIE_NAME,
    ),
    db: Session = Depends(get_db),
):
    if error:
        raise HTTPException(status_code=400, detail=f"Google login failed: {error}")

    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state")

    if not oauth_state or state != oauth_state:
        raise HTTPException(status_code=400, detail="Invalid state")

    return await google_login(code, db, response)



@limiter.limit("10/minute")
async def refresh_token(
    request: Request,
    response: Response,
    refresh_token: str | None = Cookie(
        default=None,
        alias=settings.REFRESH_TOKEN_COOKIE_NAME,
    ),
    db: Session = Depends(get_db),
):
    return await refresh_session(refresh_token, db, response)


async def logout_token(response: Response):
    return await logout_session(response)