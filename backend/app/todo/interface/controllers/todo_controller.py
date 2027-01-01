from typing import Annotated
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, Query
from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    StringConstraints,
)
from pydantic_core import PydanticCustomError
from dependency_injector.wiring import inject, Provide

from app.todo.services.todo_service import TodoService
from containers import Container
from common.auth import CurrentUser, get_current_user
from app.utils.todo_utils import blank_to_none, check_http_url, check_date_format

router = APIRouter(prefix="/api/todos")


# 길이 규칙은 API.md §5
Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
Description = Annotated[
    Annotated[str, StringConstraints(max_length=2000)] | None,
    BeforeValidator(blank_to_none),
]
Url = Annotated[
    Annotated[
        str,
        StringConstraints(strip_whitespace=True, max_length=2048),
        AfterValidator(check_http_url),
    ]
    | None,
    BeforeValidator(blank_to_none),
]
Place = Annotated[
    Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)] | None,
    BeforeValidator(blank_to_none),
]
# DB에는 시간대 없는 UTC로 저장한다. 응답에는 UTC라고 표시한다
UtcDatetime = Annotated[
    datetime, AfterValidator(lambda v: v.replace(tzinfo=timezone.utc))
]

DueDate = Annotated[date | None, BeforeValidator(check_date_format)]


class CreateTodoBody(BaseModel):
    # user_id처럼 정해지지 않은 필드는 거절한다 (API.md §4)
    model_config = ConfigDict(extra="forbid")

    title: Title
    description: Description = None
    due_date: DueDate = None
    url: Url = None
    place: Place = None


class UpdateTodoBody(BaseModel):
    """보낸 필드만 바꾼다. title, is_completed는 null을 보낼 수 없다"""

    model_config = ConfigDict(extra="forbid")

    title: Title = None
    description: Description = None
    due_date: DueDate = None
    url: Url = None
    place: Place = None
    is_completed: bool = None  # true면 완료, false면 완료 취소


class TodoResponse(BaseModel):
    id: int
    title: str
    description: str | None
    is_completed: bool
    due_date: date | None
    url: str | None
    place: str | None
    created_at: UtcDatetime
    updated_at: UtcDatetime
    completed_at: UtcDatetime | None


class GetTodoListResponse(BaseModel):
    total: int
    page: int
    size: int
    items: list[TodoResponse]


@router.post("", status_code=201, response_model=TodoResponse)
@inject
def create_todo(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    body: CreateTodoBody,
    todo_service: TodoService = Depends(Provide[Container.todo_service]),
):
    return todo_service.create_todo(
        user_id=current_user.id,
        title=body.title,
        description=body.description,
        url=body.url,
        place=body.place,
        due_date=body.due_date,
    )


@router.get("", response_model=GetTodoListResponse)
@inject
def get_todo_list(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 10,
    todo_service: TodoService = Depends(Provide[Container.todo_service]),
):
    total, todos = todo_service.get_todo_list(current_user.id, page, size)

    return {"total": total, "page": page, "size": size, "items": todos}


@router.get("/{todo_id}", response_model=TodoResponse)
@inject
def get_todo(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    todo_id: int,
    todo_service: TodoService = Depends(Provide[Container.todo_service]),
):
    return todo_service.get_todo(current_user.id, todo_id)


@router.patch("/{todo_id}", response_model=TodoResponse)
@inject
def update_todo(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    todo_id: int,
    body: UpdateTodoBody,
    todo_service: TodoService = Depends(Provide[Container.todo_service]),
):
    return todo_service.update_todo(
        current_user.id, todo_id, body.model_dump(exclude_unset=True)
    )


@router.delete("/{todo_id}", status_code=204)
@inject
def delete_todo(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    todo_id: int,
    todo_service: TodoService = Depends(Provide[Container.todo_service]),
):
    todo_service.delete_todo(current_user.id, todo_id)
