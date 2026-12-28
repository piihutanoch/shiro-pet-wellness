"""Entry point: uvicorn imports `app` from this file.

Run from the backend/ folder:
    uvicorn app.main:app --reload
"""
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.routes import auth, health, users
from app.core.config import settings
from app.core.errors import register_error_handlers

app = FastAPI(title=settings.app_name, version=__version__)

# CORS: let the browser call this API from the frontend's origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,  # we send tokens in a header, not cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# Week 3: every error leaves the API in the same {"error": {...}} shape.
register_error_handlers(app)

# Every route lives under /api, so the frontend and backend URLs never clash.
api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
app.include_router(api_router)