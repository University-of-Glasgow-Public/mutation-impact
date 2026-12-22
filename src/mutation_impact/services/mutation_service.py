# services/mutation_service.py
import re
from collections import Counter

from mutation_impact import constants
from mutation_impact.api.models.mutation_search_request import (
    MutationSearchRequest,
)
from mutation_impact.domain.mutation import Mutation


async def search_mutations(
    request: MutationSearchRequest,
):

    if request.hgvs is not None:
        if request.hgvs.startswith("c."):
            if (
                request.consequence is not None
                and constants.INFRAME_DELETION_CONSEQUENCE == request.consequence
            ):
                matching_or_nested_hgvsc = await find_matching_inframe_deletion_hgvsc(
                    request.gene, request.hgvs
                )
                query = {
                    "gene": request.gene,
                    "consequence": constants.INFRAME_DELETION_CONSEQUENCE,
                    "hgvsc": {"$in": matching_or_nested_hgvsc},
                }
            else:
                query = {
                    "gene": request.gene,
                    "hgvsc": request.hgvs,
                }
        elif request.hgvs.startswith("p."):
            query = {
                "gene": request.gene,
                "hgvsp": normalize_hgvsp(request.hgvs),
            }

    elif request.protpos is not None:
        query = {
            "gene": request.gene,
            "protpos": {"$gte": request.protpos},
            "variant_classification": {"$in": constants.NONSENSE_CLASSIFICATIONS},
        }

    elif request.consequence is not None:
        query = {
            "gene": request.gene,
            "consequence": {"$regex": request.consequence},
        }

    else:
        query = {
            "gene": request.gene,
        }

    return await aggregate_mutations(query)


async def aggregate_mutations(query: str) -> dict:
    """
    Returns a dictionary with total matching and counts of discrete hgvsp
    hgvsc and oncotree code values in the hgvsp, hgvsc amd oncotree_code
    nested dictionaries respectively.
    TODO: improve sorting of hgvsc based on genomic coordinates for those
    where count is equal.
    """
    pipeline = [
        {"$match": query},
        {
            "$facet": {
                "total": [{"$count": "count"}],
                "hgvsp": [
                    {
                        "$group": {
                            "_id": "$hgvsp",
                            "count": {"$sum": 1},
                            "protpos": {"$min": "$protpos"},
                        }
                    },
                    {"$sort": {"count": -1, "protpos": 1, "_id": 1}},
                ],
                "hgvsc": [
                    {
                        "$group": {
                            "_id": "$hgvsc",
                            "count": {"$sum": 1},
                            "protpos": {"$min": "$protpos"},
                        }
                    },
                    {"$sort": {"count": -1, "protpos": 1, "_id": 1}},
                ],
                "oncotree_code": [
                    {
                        "$group": {
                            "_id": "$oncotree_code",
                            "count": {"$sum": 1},
                        }
                    },
                    {"$sort": {"count": -1, "_id": 1}},
                ],
                "cancer_type": [
                    {
                        "$group": {
                            "_id": "$cancer_type",
                            "count": {"$sum": 1},
                        }
                    },
                    {"$sort": {"count": -1, "_id": 1}},
                ],
            }
        },
    ]

    cursor = await Mutation.get_pymongo_collection().aggregate(pipeline)
    results = await cursor.to_list(length=None)

    result = results[0]

    return {
        "total": (result["total"][0]["count"] if result["total"] else 0),
        "hgvsp": {item["_id"]: item["count"] for item in result["hgvsp"]},
        "hgvsc": {item["_id"]: item["count"] for item in result["hgvsc"]},
        "oncotree_code": {
            item["_id"]: item["count"] for item in result["oncotree_code"]
        },
        "cancer_type": {item["_id"]: item["count"] for item in result["cancer_type"]},
    }


# async def get_mutation_hotspots(
#     gene: str,
#     consequence: str | None = None,
#     oncotree_code: str | None = None,
# ) -> dict[int, dict[str, int]]:

#     # Query for mutations in the gene where there is both a protpos
#     # and a non-empty HGVSp value (there are no null HGVSp values to consider)
#     # If an oncotree code is provided use that to give disease-specific results
#     query = {
#         "gene": gene,
#         "protpos": {"$type": "int"},
#         "hgvsp": {"$ne": ""},
#     }
#     if consequence is not None:
#         query["consequence"] = consequence
#     if oncotree_code is not None:
#         query["oncotree_code"] = oncotree_code

#     mutations = await Mutation.find(query).to_list()

#     hotspots: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))

#     for mutation in mutations:
#         protein_change = mutation.hgvsp.removeprefix("p.")
#         hotspots[mutation.protpos][protein_change] += 1

#     # Codons: ascending numerical order.
#     # Protein changes within each codon: descending occurrence count.
#     # Convert each inner defaultdict into a regular Python dictionary
#     return {
#         codon: dict(sorted(changes.items(), key=lambda item: item[1], reverse=True))
#         for codon, changes in sorted(hotspots.items())
#     }


async def get_mutation_hotspots(
    request: MutationSearchRequest,
) -> dict[int, dict[str, int]]:

    query = {
        "gene": request.gene,
        "protpos": {"$type": "int"},
        "hgvsp": {"$nin": [None, ""]},
    }

    if request.oncotree_code:
        query["oncotree_code"] = request.oncotree_code

    if request.consequence:
        query["consequence"] = request.consequence

    pipeline = [
        {"$match": query},
        {
            "$group": {
                "_id": {
                    "protpos": "$protpos",
                    "hgvsp": "$hgvsp",
                },
                "count": {"$sum": 1},
            }
        },
        {
            "$sort": {
                "_id.protpos": 1,
                "count": -1,
            }
        },
    ]

    cursor = await Mutation.get_pymongo_collection().aggregate(pipeline)
    results = await cursor.to_list(length=None)

    hotspots = {}

    for result in results:
        codon = result["_id"]["protpos"]
        protein_change = result["_id"]["hgvsp"].removeprefix("p.")
        hotspots.setdefault(codon, {})[protein_change] = result["count"]

    return hotspots


async def count_matching_mutations_by_gene_and_genomic_change(
    gene: str, hgvsc: str
) -> int:

    matching_mutations = await find_matching_mutations_by_gene_and_genomic_change(
        gene, hgvsc
    )
    return len(matching_mutations)


async def count_matching_mutations_by_gene_and_protein_change(
    gene: str, hgvsp: str
) -> int:

    matching_mutations = await find_matching_mutations_by_gene_and_protein_change(
        gene, hgvsp
    )
    return len(matching_mutations)


async def count_matching_nonsense_mutations_by_gene_and_protein_position(
    gene: str, protpos: int
) -> int:

    matching_mutations = (
        await (
            find_matching_nonsense_mutations_by_gene_and_protein_position(gene, protpos)
        )
    )
    return len(matching_mutations)


async def count_matching_inframe_deletions(gene: str, hgvsc: str) -> int:

    matching_mutations = await find_matching_inframe_deletions(gene, hgvsc)
    return len(matching_mutations)


async def count_missense_mutations_by_gene_and_protpos(
    gene: str, hgvsp: str
) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["hgvsp"] = normalize_hgvsp(hgvsp)
    matching_mutations = await Mutation.find(query).to_list()
    return matching_mutations


def summarise_mutations(mutations: list[Mutation]) -> dict:

    return {
        "total": len(mutations),
        "hgvsp": dict(Counter(m.hgvsp for m in mutations)),
        "hgvsc": dict(Counter(m.hgvsc for m in mutations)),
        "oncotree_code": dict(Counter(m.oncotree_code for m in mutations)),
    }


async def find_matching_mutations_by_gene_and_genomic_change(
    gene: str, hgvsc: str
) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["hgvsc"] = hgvsc
    matching_mutations = await Mutation.find(query).to_list()
    return matching_mutations


async def find_matching_mutations_by_gene_and_protein_change(
    gene: str, hgvsp: str
) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["hgvsp"] = normalize_hgvsp(hgvsp)
    matching_mutations = await Mutation.find(query).to_list()
    return matching_mutations


async def find_matching_mutations_by_gene_and_consequence_contains(
    gene: str, consequence: str
) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["consequence"] = {"$regex": consequence}
    matching_mutations = await Mutation.find(query).to_list()
    return matching_mutations


async def find_matching_nonsense_mutations_by_gene_and_protein_position(
    gene: str, protpos: int
) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["protpos"] = {"$gte": protpos}
    query["variant_classification"] = {"$in": constants.NONSENSE_CLASSIFICATIONS}
    matching_mutations = await Mutation.find(query).to_list()
    return matching_mutations


async def find_matching_inframe_deletions(gene: str, hgvsc: str) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["consequence"] = constants.INFRAME_DELETION_CONSEQUENCE
    all_inframe_deletions_in_gene = await Mutation.find(query).to_list()
    matching_inframe_deletions = []

    for inframe_del in all_inframe_deletions_in_gene:
        if variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
            inframe_del.hgvsc,
            hgvsc,
        ):
            matching_inframe_deletions.append(inframe_del)

    return matching_inframe_deletions


async def find_matching_inframe_deletion_hgvsc(
    gene: str,
    hgvsc: str,
) -> list[str]:

    query = {
        "gene": gene,
        "consequence": constants.INFRAME_DELETION_CONSEQUENCE,
    }

    collection = Mutation.get_pymongo_collection()

    distinct_hgvsc = await collection.distinct(
        "hgvsc",
        query,
    )
    return [
        value
        for value in distinct_hgvsc
        if isinstance(value, str)
        and variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
            value,
            hgvsc,
        )
    ]


def normalize_hgvsp(hgvs: str) -> str:

    amino_acids = {
        "Ala": "A",
        "Cys": "C",
        "Asp": "D",
        "Glu": "E",
        "Phe": "F",
        "Gly": "G",
        "His": "H",
        "Ile": "I",
        "Lys": "K",
        "Leu": "L",
        "Met": "M",
        "Asn": "N",
        "Pro": "P",
        "Gln": "Q",
        "Arg": "R",
        "Ser": "S",
        "Thr": "T",
        "Val": "V",
        "Trp": "W",
        "Tyr": "Y",
    }

    modified_hgvsp = hgvs.replace("(", "").replace(")", "")

    for three_letter, one_letter in amino_acids.items():
        modified_hgvsp = modified_hgvsp.replace(three_letter, one_letter)

    return modified_hgvsp


def variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
    hgvsc1: str,
    hgvsc2: str,
) -> bool:

    if hgvsc1 == hgvsc2:
        return True
    # Look for smaller variants
    try:
        hgvsc2_range = get_lower_and_upper_values_from_hgvs(hgvsc2)
        hgvsc1_range = get_lower_and_upper_values_from_hgvs(hgvsc1)

    except (ValueError, TypeError):
        return False

    # hgvsc1 deletion lies within hgvsc2
    return hgvsc1_range[0] >= hgvsc2_range[0] and hgvsc1_range[1] <= hgvsc2_range[1]


def get_lower_and_upper_values_from_hgvs(
    hgvs: str,
) -> tuple[int, int]:
    # E.g. c.2235_2249del will return (2235, 2249)
    if "_" in hgvs:
        lower, upper = hgvs.split("_", 1)

        lower_num = int(re.sub(r"[^0-9]", "", lower))

        upper_num = int(re.sub(r"[^0-9]", "", upper))

        return lower_num, upper_num
    # e.g. p.K44del returns (44, 44)
    value = int(re.sub(r"[^0-9]", "", hgvs))

    return value, value
