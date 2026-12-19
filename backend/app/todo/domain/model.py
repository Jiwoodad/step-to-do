from dataclasses import dataclass
from datetime import date, datetime


@dataclass(kw_only=True)
class Todo:
    id: int | None = None  # DB AUTO_INCREMENT. 저장 전에는 None
    user_id: int
    title: str
    description: str | None = None
    is_completed: bool = False
    due_date: date | None = None  # 날짜만. 시각은 없음
    url: str | None = None
    place: str | None = None
    created_at: datetime | None = None  # DB가 기록(UTC). 저장 전에는 None
    updated_at: datetime | None = None  # 처음에는 created_at과 같고, 수정하면 갱신
    completed_at: datetime | None = None  # 완료하면 기록, 취소하면 None
