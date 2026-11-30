from beanie import init_beanie
from domain.mutation import Mutation
from pymongo import AsyncMongoClient


async def init_database() -> None:
    client = AsyncMongoClient("mongodb://localhost:27017")

    await init_beanie(
        database=client.genie,
        document_models=[Mutation],
    )
