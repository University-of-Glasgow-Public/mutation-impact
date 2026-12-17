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
    find_matching_nonsense_mutations_by_gene_and_protein_position,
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


# --------------INFRAME INDEL TESTS--------------------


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


# CREBBP	NM_004380.3	c.5039_5041del p.(Ser1680del)	In frame deletion
@pytest.mark.asyncio
async def test_find_matching_inframe_deletions_CREBBP():

    await init_database()
    count = 0
    alt_muts = set()
    mutations = await find_matching_inframe_deletions("CREBBP", "c.5039_5041del")
    assert len(mutations) == 152
    for mutation in mutations:
        if mutation.hgvsc != "c.5039_5041del":
            alt_muts.add(mutation.hgvsc)
            count += 1
    assert count == 0


@pytest.mark.asyncio
async def test_find_matching_inframe_insertions_ERRB2():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_genomic_change(
        "ERBB2", "c.2313_2324dup"
    )
    assert len(mutations) == 345


# --------------MISSENSE VARIANT TESTS--------------------


# KIT	NM_000222.3	c.1676T>G p.(Val559Gly)	Missense
@pytest.mark.asyncio
async def test_find_matching_missense_variants_KIT_Val559Gly():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "KIT", "p.(Val559Gly)"
    )
    assert len(mutations) == 841


# BRAF	NM_004333.6	c.1405_1407delinsAGC p.(Gly469Ser)	Delins
@pytest.mark.asyncio
async def test_find_matching_missense_variants_BRAF_Gly469Ser():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "BRAF", "p.(Gly469Ser)"
    )
    assert len(mutations) == 22


# BRAF	NM_004333.6	c.1798_1799delinsAG p.(Val600Arg)	Delins
@pytest.mark.asyncio
async def test_find_matching_missense_variants_BRAF_Val600Arg():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "BRAF", "p.(Val600Arg)"
    )
    assert len(mutations) == 74


# BRAF	NM_004333.6	c.1780G>A p.(Asp594Asn)	Missense
@pytest.mark.asyncio
async def test_find_matching_missense_variants_BRAF_Asp594Asn():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "BRAF", "p.(Asp594Asn)"
    )
    assert len(mutations) == 280


@pytest.mark.asyncio
async def test_find_matching_missense_variants_EZH2_Arg685His():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "EZH2", "p.(Arg685His)"
    )
    assert len(mutations) == 29


# EZH2	NM_004456.4	c.2069G>A p.(Arg690His) 	Missense
@pytest.mark.asyncio
async def test_find_matching_missense_variants_EZH2_Arg690His():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "EZH2", "p.(Arg690His)"
    )
    assert len(mutations) == 0


# RUNX1	NM_001754.4	c.422C>T p.(Ser141Leu)	Missense *** Transcript issue ***
@pytest.mark.asyncio
async def test_find_matching_missense_variants_RUNX1_S114L():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "RUNX1", "p.S114L"
    )
    assert len(mutations) == 21


# RUNX1	NM_001754.4	c.1264G>A p.(Glu422Lys)	Missense *** Transcript issue ***
@pytest.mark.asyncio
async def test_find_matching_missense_variants_RUNX1_E395K():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "RUNX1", "p.E395K"
    )
    assert len(mutations) == 13


# PTPN11	NM_002834.4	c.1504T>C p.(Ser502Pro)	Missense
@pytest.mark.asyncio
async def test_find_matching_missense_variants_PTPN11_Ser502Pro():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "PTPN11", "p.(Ser502Pro)"
    )
    assert len(mutations) == 40


# KMT2D	NM_003482.4	c.15536G>A p.(Arg5179His)	Missense
@pytest.mark.asyncio
async def test_find_matching_missense_variants_KMT2D_Arg5179His():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "KMT2D", "p.(Arg5179His)"
    )
    assert len(mutations) == 31


# SOCS1	NM_003745.2	c.7G>A p.(Ala3Thr)	Missense
@pytest.mark.asyncio
async def test_find_matching_missense_variants_SOCS1_Ala3Thr():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_protein_change(
        "SOCS1", "p.(Ala3Thr)"
    )
    assert len(mutations) == 17


# --------------START LOSS VARIANT TESTS--------------------


# EZH2	NM_004456.4	c.1A>G	Start Loss
@pytest.mark.asyncio
async def test_find_matching_start_lost_EZH2():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_consequence_contains(
        "EZH2", "start_lost"
    )
    assert len(mutations) == 4


# --------------NONSENSE VARIANT TESTS--------------------


# EGFR	NM_005228.5	c.2602G>T .p(Glu868*)	Nonsense
@pytest.mark.asyncio
async def test_find_matching_nonsense_EGFR_Glu868():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "EGFR", 868
    )
    assert len(mutations) == 95


# TP53	NM_000546.6	c.892G>T p.(Glu298*)	Nonsense
@pytest.mark.asyncio
async def test_find_matching_nonsense_TP53_Glu298():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "TP53", 298
    )
    assert len(mutations) == 6304


# TP53	NM_000546.6	c.880del p.(Glu294Serfs*51)	Frameshift
@pytest.mark.asyncio
async def test_find_matching_nonsense_TP53_Glu294():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "TP53", 294
    )
    assert len(mutations) == 6730


# TP53	NM_000546.6	c.880del p.(Glu294Serfs*51)	Frameshift
@pytest.mark.asyncio
async def test_find_matching_nonsense_TP53_Ser46():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "TP53", 46
    )
    assert len(mutations) == 25726


# EZH2	NM_004456.4	c.2203C>T p.(Gln735*)	Nonsense
@pytest.mark.asyncio
async def test_find_matching_nonsense_TP53_Gln735():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "EZH2", 735
    )
    assert len(mutations) == 16


# CEBPA	NM_004364.4	c.138del p.(Ala47Profs*113)	Frameshift
@pytest.mark.asyncio
async def test_find_matching_nonsense_CEBPA_Gln47():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "CEBPA", 47
    )
    assert len(mutations) == 175


# TET2	NM_001127208.3	c.2158C>T p.(Gln720*)	Nonsense
@pytest.mark.asyncio
async def test_find_matching_nonsense_TET2_Gln720():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "TET2", 720
    )
    assert len(mutations) == 3101


# DNMT3A	NM_022552.4	c.2693_2714del p.(Ile898Argfs*17)	Frameshift
@pytest.mark.asyncio
async def test_find_matching_nonsense_DNMT3A_Ile898():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "DNMT3A", 898
    )
    assert len(mutations) == 36


# CD58	NM_001779.3	c.152dup p.(Leu51Phefs*12)	Frameshift
@pytest.mark.asyncio
async def test_find_matching_nonsense_CD58_Leu51():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "CD58", 51
    )
    assert len(mutations) == 141


# TET2	NM_001127208.3	c.3582_3586dup p.(Ala1196Valfs*32)	Frameshift
@pytest.mark.asyncio
async def test_find_matching_nonsense_TET2_Ala1196():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "TET2", 1196
    )
    assert len(mutations) == 1828


# CXCR4	NM_003467.3	c.1013C>G p.(Ser338*)	Nonsense
@pytest.mark.asyncio
async def test_find_matching_nonsense_CXCR4_Ser338():

    await init_database()
    mutations = await find_matching_nonsense_mutations_by_gene_and_protein_position(
        "CXCR4", 338
    )
    assert len(mutations) == 114


# --------------SPLICE VARIANT TESTS--------------------


# TNFRSF14	NM_003820.4	c.694+2T>G p.?	Splice
@pytest.mark.asyncio
async def test_find_matching_splice_TNFRSF14_694():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_genomic_change(
        "TNFRSF14", "c.694+2T>G"
    )
    assert len(mutations) == 1


# DNMT3A	NM_022552.4	c.1555-2A>G p.?	Splice
@pytest.mark.asyncio
async def test_find_matching_splice_DNMT3A_1555():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_genomic_change(
        "DNMT3A", "c.1555-2A>G"
    )
    assert len(mutations) == 5


# STAG2	NM_001042749.2	c.2265+2T>A p.?	Splice
@pytest.mark.asyncio
async def test_find_matching_splice_STAG2_2265():

    await init_database()
    mutations = await find_matching_mutations_by_gene_and_genomic_change(
        "STAG2", "c.2265+2T>A"
    )
    assert len(mutations) == 2
