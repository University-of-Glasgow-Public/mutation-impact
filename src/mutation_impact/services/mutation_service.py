# services/mutation_service.py
from mutation_impact.api.models.mutation_search_request import (
    MutationSearchRequest,
)
from mutation_impact.domain.mutation import Mutation


async def search_mutations(
    request: MutationSearchRequest,
):
    query = {}

    if request.gene:
        query["gene"] = request.gene

    if request.hgvsc is not None:
        query["hgvsc"] = request.hgvsc

    if request.protpos is not None:
        query["protpos"] = request.protpos

    if request.variant_classifications is not None:
        query["variant_classification"] = {"$in": request.variant_classifications}

    if request.variant_consequences is not None:
        query["consequence"] = {"$in": request.variant_consequences}

    return await Mutation.find(query).skip(request.skip).limit(request.limit).to_list()
