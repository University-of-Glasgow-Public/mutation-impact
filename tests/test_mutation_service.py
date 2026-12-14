# tests/test_mutation_service.py

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mutation_impact.api.models.mutation_search_request import (
    MutationSearchRequest,
)
from mutation_impact.services.mutation_service import (
    get_lower_and_upper_values_from_hgvs,
    search_mutations,
    variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc,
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
            "variant_classification": {"$in": ["Splice_Region,Splice_Site"]},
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
            "variant_classification": {"$in": ["Missense_Mutation"]},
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
    request = MutationSearchRequest(
        gene="MET",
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
        }
    )


@pytest.mark.asyncio
@patch("mutation_impact.services.mutation_service.Mutation")
async def test_search_mutations_applies_pagination(
    mock_mutation,
):
    request = MutationSearchRequest(
        gene="MET",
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


def test_get_lower_and_upper_values_from_hgvs():
    # Range values
    assert get_lower_and_upper_values_from_hgvs("p.Glu746_Ala750del") == (746, 750)

    assert get_lower_and_upper_values_from_hgvs("c.2235_2249del") == (2235, 2249)

    # Single values
    assert get_lower_and_upper_values_from_hgvs("p.L747del") == (747, 747)

    assert get_lower_and_upper_values_from_hgvs("c.2240del") == (2240, 2240)

    # Invalid values
    with pytest.raises(ValueError):
        get_lower_and_upper_values_from_hgvs("p.GluAlaDel")

    with pytest.raises(ValueError):
        get_lower_and_upper_values_from_hgvs("")

    with pytest.raises(TypeError):
        get_lower_and_upper_values_from_hgvs(None)


def test_inframe_deletion_matches_or_is_smaller_based_on_hgvsc():

    # Exact coding HGVS match
    assert variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2235_2249del", "c.2235_2249del"
    )
    # Smaller deletion is contained within assessment region
    assert variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2238_2246del",
        "c.2235_2249del",
    )
    # Smaller deletion is contained within assessment region
    assert variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2235_2246del",
        "c.2235_2249del",
    )
    # Smaller deletion is contained within assessment region
    assert variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2248_2249del",
        "c.2235_2249del",
    )
    # Smaller deletion is not contained within assessment region
    assert not variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2248_2250del",
        "c.2235_2249del",
    )
    # Smaller deletion is not contained within assessment region
    assert not variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2250_2251del",
        "c.2235_2249del",
    )
    # larger deletion is not contained within assessment region
    assert not variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2234_2250del",
        "c.2235_2249del",
    )
    # larger deletion is not contained within assessment region
    assert not variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2214_2245del",
        "c.2235_2249del",
    )
    # larger deletion is not contained within assessment region
    assert not variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
        "c.2248_2298del",
        "c.2235_2249del",
    )
