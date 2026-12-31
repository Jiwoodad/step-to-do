from datetime import datetime, timezone

from fastapi import HTTPException, status

from app.todo.domain.model import Todo
from app.todo.domain.repository.todo_repo import ITodoRepository


class TodoService:
    def __init__(self, todo_repo: ITodoRepository):
        self.todo_repo = todo_repo

    def create_todo(self, user_id, title, description, url, place, due_date):
        todo = Todo(
            user_id=user_id,
            title=title,
            description=description,
            url=url,
            place=place,
            due_date=due_date,
        )
        self.todo_repo.save(todo)
        return todo

    def get_todo(self, user_id: int, todo_id: int) -> Todo:
        # 없는 id는 저장소가 404, 남의 할 일은 여기서 403 (API.md §4)
        todo = self.todo_repo.find_by_id(todo_id)

        if todo.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions"
            )

        return todo

    def update_todo(self, user_id: int, todo_id: int, changes: dict) -> Todo:
        """changes에는 요청에 담긴 필드만 들어온다. 값이 None이면 비운다"""
        todo = self.get_todo(user_id, todo_id)

        # 같은 값을 다시 보내면 updated_at, completed_at을 그대로 둔다
        changed = {k: v for k, v in changes.items() if getattr(todo, k) != v}
        if not changed:
            return todo

        for key, value in changed.items():
            setattr(todo, key, value)

        # DB의 DATETIME과 같게 시간대 없는 UTC, 초 단위로 기록한다
        now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
        if "is_completed" in changed:
            todo.completed_at = now if todo.is_completed else None
        todo.updated_at = now

        self.todo_repo.update(todo)

        return todo

    def delete_todo(self, user_id: int, todo_id: int):
        self.get_todo(user_id, todo_id)
        self.todo_repo.delete(todo_id)

    def get_todo_list(
        self, user_id: int, page: int, items_per_page: int
    ) -> tuple[int, list[Todo]]:
        return self.todo_repo.get_todo_list(user_id, page, items_per_page)
