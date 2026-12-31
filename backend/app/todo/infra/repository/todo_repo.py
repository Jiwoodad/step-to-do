from fastapi import HTTPException

from database import SessionLocal
from app.todo.domain.repository.todo_repo import ITodoRepository
from app.todo.domain.model import Todo as TodoVO
from app.todo.infra.db_models.todo import Todo
from app.utils.db_utils import row_to_dict


def _find(db, todo_id: int) -> Todo:
    todo = db.query(Todo).filter(Todo.id == todo_id).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    return todo


class TodoRepository(ITodoRepository):
    def save(self, todo: TodoVO):
        new_todo = Todo(
            user_id=todo.user_id,
            title=todo.title,
            description=todo.description,
            due_date=todo.due_date,
            url=todo.url,
            place=todo.place,
        )

        with SessionLocal() as db:
            db.add(new_todo)
            db.commit()
            # DB가 채운 값(id, is_completed, created_at, updated_at)을 도메인 객체에 반영
            db.refresh(new_todo)
            todo.id = new_todo.id
            todo.created_at = new_todo.created_at
            todo.updated_at = new_todo.updated_at

    def find_by_id(self, todo_id: int) -> TodoVO:
        with SessionLocal() as db:
            todo = _find(db, todo_id)

        return TodoVO(**row_to_dict(todo))

    def update(self, todo_vo: TodoVO):
        with SessionLocal() as db:
            todo = _find(db, todo_vo.id)

            todo.title = todo_vo.title
            todo.description = todo_vo.description
            todo.is_completed = todo_vo.is_completed
            todo.due_date = todo_vo.due_date
            todo.url = todo_vo.url
            todo.place = todo_vo.place
            todo.updated_at = todo_vo.updated_at
            todo.completed_at = todo_vo.completed_at

            db.commit()

    def delete(self, todo_id: int):
        with SessionLocal() as db:
            db.delete(_find(db, todo_id))
            db.commit()

    def get_todo_list(
        self, user_id: int, page: int, items_per_page: int
    ) -> tuple[int, list[TodoVO]]:
        with SessionLocal() as db:
            query = db.query(Todo).filter(Todo.user_id == user_id)
            total_count = query.count()

            offset = (page - 1) * items_per_page
            # 최신순. 같은 시각이면 id로 순서를 고정해야 페이지가 겹치지 않는다
            todos = (
                query.order_by(Todo.created_at.desc(), Todo.id.desc())
                .limit(items_per_page)
                .offset(offset)
                .all()
            )

        return total_count, [TodoVO(**row_to_dict(todo)) for todo in todos]
