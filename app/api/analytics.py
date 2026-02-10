"""Analytics endpoints for aggregated statistics and chart export."""

from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import TaskAnalyticsResponse
from app.services.analytics import build_status_chart, collect_analytics

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=TaskAnalyticsResponse)
def get_summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)) -> TaskAnalyticsResponse:
    """Return grouped task metrics by status, topic and assignee."""
    return collect_analytics(db)


@router.get("/status-chart")
def get_status_chart(db: Session = Depends(get_db), _: User = Depends(get_current_user)) -> FileResponse:
    """Build and return PNG chart with task distribution by status."""
    analytics = collect_analytics(db)
    output = build_status_chart(analytics, Path("artifacts/status_chart.png"))
    return FileResponse(path=output, media_type="image/png", filename="status_chart.png")
