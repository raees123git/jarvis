from fastapi import FastAPI

from app.routers.messages import router as messages_router


app = FastAPI(title="Jarvis")
app.include_router(messages_router)
