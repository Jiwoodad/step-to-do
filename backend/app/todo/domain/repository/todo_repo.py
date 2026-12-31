from abc import ABCMeta, abstractmethod
from app.todo.domain.model import Todo


class ITodoRepository(metaclass=ABCMeta):
    @abstractmethod
    def save(self, todo: Todo):
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, todo_id: int) -> Todo:
        """
        id로 할 일 검색
        없을 경우 404 에러
        """
        raise NotImplementedError

    @abstractmethod
    def update(self, todo: Todo):
        raise NotImplementedError

    @abstractmethod
    def delete(self, todo_id: int):
        raise NotImplementedError

    @abstractmethod
    def get_todo_list(
        self, user_id: int, page: int, items_per_page: int
    ) -> tuple[int, list[Todo]]:
        raise NotImplementedError
