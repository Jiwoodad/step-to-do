import uvicorn
from fastapi import FastAPI
from containers import Container

from app.user.interface.controllers.user_controller import router as user_routers
from app.user.interface.controllers.email_verification_controller import (
    router as email_verification_routers,
)
from app.todo.interface.controllers.todo_controller import router as todo_routers

app = FastAPI()
app.container = Container()

app.include_router(user_routers)
app.include_router(email_verification_routers)
app.include_router(todo_routers)


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)
