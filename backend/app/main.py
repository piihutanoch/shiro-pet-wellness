
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app import __version__
from app.api.routes import health
from app.core.config import settings

app = FastAPI(title=settings.app_name, version=__version__)

# CORS: let the browser call this API from the frontend's origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Every route lives under /api.
api_router = APIRouter(prefix= "/api")
api_router.include_router(health.router)

app.include_router(api_router)
