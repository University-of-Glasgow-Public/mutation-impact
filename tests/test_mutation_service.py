# tests/test_mutation_service.py

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mutation_impact.api.models.mutation_search_request import (
    MutationSearchRequest,
)
from mutation_impact.services.mutation_service import (
    search_mutations,
)


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_for_splice_variant_matches(
    mock_mutation,
):
    request = MutationSearchRequest(
        gene="MET",
        hgvsc="c.3028+1G>T",
        variant_classifications=["Splice_Region,Splice_Site"],
    )

    mock_query = MagicMock()
    mock_query.skip.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.to_list = AsyncMock(return_value=[])

    mock_mutation.find.return_value = mock_query

    await search_mutations(request)

    mock_mutation.find.assert_called_once_with(
        {
            "gene": "MET",
            "hgvsc": "c.3028+1G>T",
            "variantClassification": {"$in": ["Splice_Region,Splice_Site"]},
        }
    )


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_for_missense_matches(
    mock_mutation,
):
    request = MutationSearchRequest(
        gene="TP53",
        hgvsc="c.817C>T",
        variant_classifications=["Missense_Mutation"],
    )

    mock_query = MagicMock()
    mock_query.skip.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.to_list = AsyncMock(return_value=[])

    mock_mutation.find.return_value = mock_query

    await search_mutations(request)

    mock_mutation.find.assert_called_once_with(
        {
            "gene": "TP53",
            "hgvsc": "c.817C>T",
            "variantClassification": {"$in": ["Missense_Mutation"]},
        }
    )


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_for_inframe_deletion_matches(
    mock_mutation,
):
    request = MutationSearchRequest(
        gene="MET",
        hgvsc="c.3028+1G>T",
        variant_consequences=["inframe_deletion"],
    )

    mock_query = MagicMock()
    mock_query.skip.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.to_list = AsyncMock(return_value=[])

    mock_mutation.find.return_value = mock_query

    await search_mutations(request)

    mock_mutation.find.assert_called_once_with(
        {
            "gene": "MET",
            "hgvsc": "c.3028+1G>T",
            "consequence": {"$in": ["inframe_deletion"]},
        }
    )


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_for_frameshift_and_nonsense_matches(
    mock_mutation,
):
    request = MutationSearchRequest(
        gene="TP53",
        protpos=196,
        variant_consequences=[
            "Frame_Shift_Del",
            "Frame_Shift_Ins",
            "Nonsense_Mutation",
        ],
    )

    mock_query = MagicMock()
    mock_query.skip.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.to_list = AsyncMock(return_value=[])

    mock_mutation.find.return_value = mock_query

    await search_mutations(request)

    mock_mutation.find.assert_called_once_with(
        {
            "gene": "TP53",
            "protpos": 196,
            "consequence": {
                "$in": ["Frame_Shift_Del", "Frame_Shift_Ins", "Nonsense_Mutation"]
            },
        }
    )


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_with_no_filters(
    mock_mutation,
):
    request = MutationSearchRequest()

    mock_query = MagicMock()
    mock_query.skip.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.to_list = AsyncMock(return_value=[])

    mock_mutation.find.return_value = mock_query

    await search_mutations(request)

    mock_mutation.find.assert_called_once_with({})


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_applies_pagination(
    mock_mutation,
):
    request = MutationSearchRequest(
        skip=25,
        limit=50,
    )

    mock_query = MagicMock()
    mock_query.skip.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.to_list = AsyncMock(return_value=[])

    mock_mutation.find.return_value = mock_query

    await search_mutations(request)

    mock_query.skip.assert_called_once_with(25)
    mock_query.limit.assert_called_once_with(50)
