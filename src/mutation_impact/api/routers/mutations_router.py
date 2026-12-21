# api/routers/mutations_router.py

from fastapi import APIRouter

from mutation_impact.api.models.mutation_search_request import (
    MutationSearchRequest,
)
from mutation_impact.services.mutation_service import (
    get_mutation_hotspots,
    search_mutations,
)

router = APIRouter()


@router.post("/mutations/search")
async def search(request: MutationSearchRequest):
    return await search_mutations(request)


@router.post("/hotspots/search")
async def hotspots(request: MutationSearchRequest):
    return await get_mutation_hotspots(request)
