from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.routes.users import router as UserRouter
from app.api.routes.tasks import router as TaskRouter
from app.db.pool import pool

@asynccontextmanager
async def lifespan(app : FastAPI):
    pool.open()

    try:
        yield
    finally:
        pool.close()

app = FastAPI(lifespan=lifespan)
app.include_router(UserRouter)
app.include_router(TaskRouter)