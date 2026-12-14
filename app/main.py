from fastapi import FastAPI

from app.routers.messages import router as messages_router
from app.routers.user import user_router


app = FastAPI(title="Jarvis")
app.include_router(messages_router)
app.include_router(user_router)
