import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.config import settings
from apps.api.routes import (
    auth,
    compiler,
    features,
    generate,
    health,
    projects,
    recommendations,
    runs,
    runtime,
    tests,
    workflows,
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Deterministic workflow engine and AI compiler backend for CodeX",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(compiler.router, prefix="/api")
app.include_router(workflows.router, prefix="/api")
app.include_router(tests.router, prefix="/api")
app.include_router(recommendations.router, prefix="/api")
app.include_router(runs.router, prefix="/api")
app.include_router(generate.router, prefix="/api")
app.include_router(features.router, prefix="/api")
app.include_router(runtime.router, prefix="/api")


@app.on_event("shutdown")
def _cleanup_sandboxes() -> None:
    runtime.stop_all_sandboxes()


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "Welcome to CodeX API",
        "docs_url": "/docs",
        "health_check": "/api/health",
    }
