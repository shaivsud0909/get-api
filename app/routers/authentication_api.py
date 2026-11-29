from fastapi import APIRouter

from app.authentication.router import (
    login_endpoint,
    logout_token,
    refresh_token,
    signup,
)


authentication_router = APIRouter()

authentication_router.post("/signup")(signup)
authentication_router.post("/login")(login_endpoint)
authentication_router.post("/refresh")(refresh_token)
authentication_router.post("/logout")(logout_token)
