from fastapi import FastAPI

from app.routers.messages import router as messages_router
from app.routers.tools import router as tools_router


app = FastAPI(title="Jarvis")
app.include_router(messages_router)
app.include_router(tools_router)
