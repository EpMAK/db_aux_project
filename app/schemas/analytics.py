from pydantic import BaseModel


class GroupStat(BaseModel):
    key: str
    count: int


class TaskAnalyticsResponse(BaseModel):
    by_status: list[GroupStat]
    by_topic: list[GroupStat]
    by_assignee: list[GroupStat]
    total: int
