# main.py

import asyncio

from database.connection import init_database
from domain.mutation import Mutation


async def main():
    await init_database()

    count = await Mutation.count()
    print(count)

    mutation = Mutation(gene="TP53", chromosome="17", position=7579472)
    await mutation.insert()

    count = await Mutation.count()
    print(count)


asyncio.run(main())
