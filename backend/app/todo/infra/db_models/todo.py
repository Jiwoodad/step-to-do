from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, String, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

if TYPE_CHECKING:
    from app.user.infra.db_models.user import User


class Todo(Base):
    __tablename__ = "Todo"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # 사용자가 탈퇴하면 할 일도 DB가 함께 지운다
    user_id: Mapped[int] = mapped_column(
        ForeignKey("User.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    is_completed: Mapped[bool] = mapped_column(
        nullable=False, default=False, server_default=false()
    )
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    place: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    # 처음에는 created_at과 같다. 수정할 때는 서비스에서 갱신한다
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    user: Mapped[User] = relationship()
