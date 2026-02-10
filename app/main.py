"""Application entrypoint for Task Tracker API."""

from fastapi import FastAPI

from app.api.analytics import router as analytics_router
from app.api.auth import router as auth_router
from app.api.tasks import router as tasks_router

app = FastAPI(title="Task Tracker API")

app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(analytics_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe endpoint for local and container orchestration."""
    return {"status": "ok"}
