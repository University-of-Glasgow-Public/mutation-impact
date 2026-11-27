# main.py

import asyncio

from beanie import init_beanie
from pymongo import AsyncMongoClient

from domain.mutation import Mutation


async def main():
    client = AsyncMongoClient("mongodb://localhost:27017")

    db = client.get_database("genie")

    print(type(client))
    print(type(db))

    await init_beanie(
        database=db,
        document_models=[Mutation],
    )

    print("Beanie initialised")

    count = await Mutation.count()
    print(count)


asyncio.run(main())
