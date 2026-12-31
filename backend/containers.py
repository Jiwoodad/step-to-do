from dependency_injector import containers, providers
from app.user.infra.repository.user_repo import UserRepository
from app.user.services.user_service import UserService
from app.utils.crypto import Crypto
from app.user.infra.repository.verification_repo import VerificationRepository
from app.todo.infra.repository.todo_repo import TodoRepository
from app.todo.services.todo_service import TodoService
from app.user.services.email_service import EmailService


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(packages=["app.user", "app.todo"])

    crypto = providers.Singleton(Crypto)
    verification_repo = providers.Factory(VerificationRepository)
    user_repo = providers.Factory(UserRepository)
    email_service = providers.Factory(
        EmailService, verification_repo=verification_repo, user_repo=user_repo
    )
    user_service = providers.Factory(
        UserService,
        user_repo=user_repo,
        hash_password=crypto.provided.encrypt,
        crypto=crypto,
        verification_repo=verification_repo,
    )
    todo_repo = providers.Factory(TodoRepository)
    todo_service = providers.Factory(TodoService, todo_repo=todo_repo)
