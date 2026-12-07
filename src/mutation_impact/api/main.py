from contextlib import asynccontextmanager

from fastapi import FastAPI

from mutation_impact.api.routers.mutations_router import router
from mutation_impact.database.connection import init_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_database()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(router)
