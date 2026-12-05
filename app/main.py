from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler
from app.database.connection import Base, engine as Engine
from app.database import models
from core.config import settings
from core.limiter import limiter

from app.routers.authentication_api import authentication_router
from app.authentication.role import admin_required, any_role_required, user_required
from app.routers.admin_api import admin_router
from app.routers.config_api import config_router
from app.routers.user_api import user_router
from app.routers.payment_api import payment_router
from app.routers.shared_api import shared_router

app = FastAPI(
    title=settings.title,
    description=settings.description,
    version=settings.version,
    swagger_ui_parameters={"docExpansion": "none"},
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler) #converts the exception into an HTTP 429 response
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    from core.logs import logger

    logger.info("Starting up the application...")
#     async with Engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)


app.include_router(authentication_router, tags=["authentication"], prefix="")
app.include_router(shared_router, tags=["shared"], prefix="", dependencies=[Depends(any_role_required)])
app.include_router(user_router, tags=["user"], prefix="", dependencies=[Depends(user_required)])
app.include_router(admin_router, tags=["admin"], prefix="",dependencies=[Depends(admin_required)])
app.include_router(payment_router, tags=["payments"], prefix="")
app.include_router(config_router, tags=["config"], prefix="/config")