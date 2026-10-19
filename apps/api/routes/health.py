from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel

from apps.api.config import SERVER_INSTANCE_ID, settings

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    environment: str
    server_instance_id: str


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=settings.VERSION,
        timestamp=datetime.now(timezone.utc).isoformat(),
        environment=settings.ENVIRONMENT,
        server_instance_id=SERVER_INSTANCE_ID,
    )

