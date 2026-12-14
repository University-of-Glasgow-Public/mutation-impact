# tests/integration/test_search_mutations.py

import pytest
from fastapi.testclient import TestClient

from mutation_impact.api.main import app
from mutation_impact.database.connection import init_database
from mutation_impact.services.mutation_service import (
    find_matching_inframe_deletions,
    find_matching_mutations_by_gene_and_consequence_contains,
    find_matching_mutations_by_gene_and_genomic_change,
    find_matching_mutations_by_gene_and_protein_change,
)


def test_find_kras_missense_variants():

    with TestClient(app) as client:
        response = client.post(
            "/mutations/search",
            json={
                "gene": "KRAS",
                "hgvsc": "c.35G>A",
                "variant_classifications": [
                    "Missense_Mutation",
                ],
            },
        )

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 11293

        for result in results:
            assert result["gene"] == "KRAS"
            assert result["protpos"] == 12
            assert result["variant_classification"] == "Missense_Mutation"
            assert result["consequence"] == "missense_variant"
            assert result["hgvsc"] == "c.35G>A"
            assert result["hgvsp"] == "p.G12D"


@pytest.mark.asyncio
async def test_find_matching_inframe_deletions():
    count = 0
    alt_muts = set()
    await init_database()
    mutations = await find_matching_inframe_deletions("EGFR", "c.2235_2249del")
    for mutation in mutations:
        if mutation.hgvsc != "c.2235_2249del":
            alt_muts.add(mutation.hgvsc)
            count += 1
    print(alt_muts)
    assert len(mutations) == 1349
    assert count == 77
    assert "c.2237_2248del" in alt_muts
    assert "c.2235_2246del" in alt_muts
    assert "c.2240_2248del" in alt_muts
    assert "c.2237_2248del" in alt_muts

    count = 0
    alt_muts = set()
    await init_database()
    mutations = await find_matching_inframe_deletions("EGFR", "c.2240_2248del")
    for mutation in mutations:
        if mutation.hgvsc != "c.2240_2248del":
            alt_muts.add(mutation.hgvsc)
            count += 1
    assert len(mutations) == 4
    assert count == 0

    count = 0
    alt_muts = set()
    mutations = await find_matching_inframe_deletions("TP53", "c.480_485del")
    for mutation in mutations:
        if mutation.hgvsc != "c.480_485del":
            alt_muts.add(mutation.hgvsc)
            count += 1
    assert len(mutations) == 9
    assert count == 1
    assert "c.481_483del" in alt_muts

    count = 0
    alt_muts = set()
    mutations = await find_matching_inframe_deletions("FGFR2", "c.1142_1153del")
    for mutation in mutations:
        if mutation.hgvsc != "c.1142_1153del":
            alt_muts.add(mutation.hgvsc)
            count += 1
    assert len(mutations) == 1
    assert count == 0


@pytest.mark.asyncio
async def test_find_matching_inframe_insertions_ERRB2():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_genomic_change(
        "ERBB2", "c.2313_2324dup"
    )
    assert len(mutations) == 345


@pytest.mark.asyncio
async def test_find_matching_missense_variants_BRAF_Gly469Ser():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "BRAF", "p.(Gly469Ser)"
    )
    assert len(mutations) == 22


@pytest.mark.asyncio
async def test_find_matching_missense_variants_BRAF_Val600Arg():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "BRAF", "p.(Val600Arg)"
    )
    assert len(mutations) == 74


@pytest.mark.asyncio
async def test_find_matching_missense_variants_EZH2_Arg685His():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "EZH2", "p.(Arg685His)"
    )
    assert len(mutations) == 29


@pytest.mark.asyncio
async def test_find_matching_missense_variants_RUNX1_S114L():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "RUNX1", "p.S114L"
    )
    assert len(mutations) == 21


@pytest.mark.asyncio
async def test_find_matching_missense_variants_RUNX1_E395K():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "RUNX1", "p.E395K"
    )
    assert len(mutations) == 13


@pytest.mark.asyncio
async def test_find_matching_start_lost_EZH2():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_consequence_contains(
        "EZH2", "start_lost"
    )
    assert len(mutations) == 4


@pytest.mark.asyncio
async def test_find_matching_splice_TNFRSF14():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_genomic_change(
        "TNFRSF14", "c.694+2T>G"
    )
    assert len(mutations) == 1
