import httpx

from mutation_impact.api.models.mutation_search_request import MutationSearchRequest

API_URL = "http://localhost:8000"


def search_mutations(request: MutationSearchRequest):
    response = httpx.post(
        f"{API_URL}/mutations/search",
        json=request.model_dump(),
        timeout=30.0,
    )

    response.raise_for_status()
    return response.json()


def search_hotspots(request: MutationSearchRequest):
    response = httpx.post(
        f"{API_URL}/hotspots/search",
        json=request.model_dump(),
        timeout=30.0,
    )

    response.raise_for_status()
    return response.json()
