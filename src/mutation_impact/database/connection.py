from beanie import init_beanie
from pymongo import AsyncMongoClient

from mutation_impact.domain.clinical import Clinical
from mutation_impact.domain.mutation import Mutation


async def init_database() -> None:

    print("Initializing database connection...")
    client = AsyncMongoClient("mongodb://localhost:27017")

    await init_beanie(
        database=client.genie,
        document_models=[Clinical, Mutation],
    )
