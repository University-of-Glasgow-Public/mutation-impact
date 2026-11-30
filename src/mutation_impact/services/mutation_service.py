from mutation_impact.domain.mutation import Mutation


class MutationService:

    async def find_by_gene(self, gene: str) -> list[Mutation]:
        return await Mutation.find(Mutation.gene == gene).to_list()

    async def save(self, mutation: Mutation) -> None:
        await mutation.insert()
