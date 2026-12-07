# tests/test_mutations_router.py

from unittest.mock import AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from mutation_impact.api.routers.mutations_router import router

app = FastAPI()
app.include_router(router)

client = TestClient(app)


@patch(
    "mutation_impact.api.routers.mutations_router.search_mutations",
    new_callable=AsyncMock,
)
def test_search_mutations(
    mock_search,
):
    mock_search.return_value = [
        {
            "gene": "TP53",
            "hgvsc": "c.637C>T",
        }
    ]

    response = client.post(
        "/mutations/search",
        json={
            "gene": "TP53",
            "hgvsc": "c.637C>T",
        },
    )

    assert response.status_code == 200

    assert response.json() == [
        {
            "gene": "TP53",
            "hgvsc": "c.637C>T",
        }
    ]

    mock_search.assert_awaited_once()


@patch(
    "mutation_impact.api.routers.mutations_router.search_mutations",
    new_callable=AsyncMock,
)
def test_search_mutations_with_consequences(
    mock_search,
):
    mock_search.return_value = []

    response = client.post(
        "/mutations/search",
        json={
            "gene": "EGFR",
            "variant_consequences": ["inframe_deletion"],
        },
    )

    assert response.status_code == 200

    mock_search.assert_awaited_once()

    request = mock_search.await_args.args[0]

    assert request.gene == "EGFR"
    assert request.variant_consequences == ["inframe_deletion"]


@patch(
    "mutation_impact.api.routers.mutations_router.search_mutations",
    new_callable=AsyncMock,
)
def test_search_mutations_invalid_protpos(
    mock_search,
):
    response = client.post(
        "/mutations/search",
        json={
            "gene": "TP53",
            "protpos": "not_an_int",
        },
    )

    assert response.status_code == 422

    mock_search.assert_not_awaited()


@patch(
    "mutation_impact.api.routers.mutations_router.search_mutations",
    new_callable=AsyncMock,
)
def test_search_mutations_invalid_no_gene(
    mock_search,
):
    response = client.post(
        "/mutations/search",
        json={
            "hgvsc": "c.637C>T",
        },
    )

    assert response.status_code == 422

    mock_search.assert_not_awaited()
