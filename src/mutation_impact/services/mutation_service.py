# services/mutation_service.py
import re

from mutation_impact import constants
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
    query["variant_classification"] = {
        "$in": [
            "Frame_Shift_Del",
            "Frame_Shift_Ins",
            "Nonsense_Mutation",
        ]
    }
    matching_mutations = await Mutation.find(query).to_list()
    return matching_mutations


async def find_matching_inframe_deletions(gene: str, hgvsc: str) -> list[Mutation]:
    query = {}
    query["gene"] = gene
    query["consequence"] = constants.INFRAME_DELETION
    all_inframe_deletions_in_gene = await Mutation.find(query).to_list()
    matching_inframe_deletions = []

    for inframe_del in all_inframe_deletions_in_gene:
        if variant1_matches_or_is_smaller_than_variant2_based_on_hgvsc(
            inframe_del.hgvsc,
            hgvsc,
        ):
            matching_inframe_deletions.append(inframe_del)

    return matching_inframe_deletions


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
