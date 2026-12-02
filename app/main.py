"""FastAPI application factory and route registration."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app import models  # noqa: F401 - importing registers model metadata with SQLAlchemy.
from app.api.v1 import admin, assessments, auth, catalogue, dashboard, health, interviews, profile, roadmaps, resumes, study

app = FastAPI(
    title="PrepPilot AI API",
    version="1.0.0",
    description="Placement preparation backend. See README for current implementation limits.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(health.router)
for feature_router in (auth, profile, catalogue, assessments, roadmaps, resumes, interviews, dashboard, admin, study):
    app.include_router(feature_router.router)


@app.on_event("startup")
def startup():
    """Create missing tables for local development; deployments use Alembic."""
    Base.metadata.create_all(engine)
