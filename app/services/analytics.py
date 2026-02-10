"""Analytics service: grouped statistics and chart rendering."""

import os
from pathlib import Path

# Keep matplotlib/fontconfig cache inside project directory to avoid
# permission issues in sandboxed/local educational environments.
_local_cache_root = Path(".cache").resolve()
_local_cache_root.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("XDG_CACHE_HOME", str(_local_cache_root))
os.environ.setdefault("MPLCONFIGDIR", str((_local_cache_root / "matplotlib").resolve()))

import matplotlib
import pandas as pd
import seaborn as sns
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User
from app.schemas.analytics import GroupStat, TaskAnalyticsResponse

matplotlib.use("Agg")


def collect_analytics(db: Session) -> TaskAnalyticsResponse:
    """Collect grouped task metrics directly from DB."""
    status_rows = db.query(Task.status, func.count(Task.id)).group_by(Task.status).all()
    topic_rows = db.query(Task.topic, func.count(Task.id)).group_by(Task.topic).all()
    assignee_rows = (
        db.query(User.username, func.count(Task.id))
        .outerjoin(Task, Task.assigned_to == User.id)
        .group_by(User.username)
        .all()
    )
    total = db.query(func.count(Task.id)).scalar() or 0

    return TaskAnalyticsResponse(
        by_status=[GroupStat(key=str(key), count=count) for key, count in status_rows],
        by_topic=[GroupStat(key=key, count=count) for key, count in topic_rows],
        by_assignee=[GroupStat(key=key, count=count) for key, count in assignee_rows],
        total=total,
    )


def build_status_chart(analytics: TaskAnalyticsResponse, output_path: Path) -> Path:
    """Render and save bar chart for status distribution."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    frame = pd.DataFrame([row.model_dump() for row in analytics.by_status])
    if frame.empty:
        frame = pd.DataFrame([{"key": "no_data", "count": 0}])

    sns.set_theme(style="whitegrid")
    plot = sns.barplot(data=frame, x="key", y="count")
    plot.set_xlabel("Task Status")
    plot.set_ylabel("Count")
    figure = plot.get_figure()
    figure.tight_layout()
    figure.savefig(output_path)
    figure.clf()

    return output_path
