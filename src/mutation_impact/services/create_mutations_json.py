from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from mutation_impact.database.connection import init_database
from mutation_impact.services.clinical_service import find_selected_clinical_by_sample

logger = logging.getLogger(__name__)


async def process_mutations_extended(
    input_filename: str, output_filename: str, log_filename: str
) -> None:

    logging.basicConfig(
        filename=log_filename,
        level=logging.INFO,
        format="%(asctime)s %(message)s",
    )
    genie_version = Path(output_filename).stem

    await init_database()

    with (
        open(input_filename, encoding="utf-8") as reader,
        open(output_filename, "w", encoding="utf-8") as writer,
    ):
        first = True

        for line in reader:

            if first:
                first = False
                continue

            fields = line.rstrip("\n").split("\t")
            sample_id = fields[16]

            # clinical = await Clinical.find_one(
            #     Clinical.sample == sample_id,
            #     Clinical.selected_for_prevalence == True,  # noqa: E712
            # )
            clinical = await find_selected_clinical_by_sample(sample_id)

            if clinical is None:

                logger.warning(
                    "Clinical record with selected_for_prevalence == True "
                    " not found for sample %s",
                    sample_id,
                )
                continue

            # Get the protpos field as an integer so it is stored
            # as a number in the JSON output, rather than a string
            # and can be used for sorting and comparison.
            protpos = _get_protpos_as_integer(fields[42])

            exon = ""

            # If the exon field contains a slash,
            # split it and take the part before the slash
            if "/" in fields[44]:
                exon = fields[44].split("/")[0]

            hgvsc = ""

            # If the HGVSc field contains a colon,
            # split it and take the part after the colon
            # This is to remove the transcript ID from the HGVSc field.
            if ":" in fields[37]:
                hgvsc = fields[37].split(":", 1)[1]

            hgvsp_codon = None
            if fields[9] == "Nonsense_Mutation":
                hgvsp_codon = _get_codon_from_nonsense_mutation(fields[39], protpos)
                if fields[42] != str(protpos):
                    logger.warning(
                        "Nonsense mutation with different protpos: "
                        "HGVSp = %s, protpos = %s, codon = %s",
                        fields[39],
                        protpos,
                        fields[42],
                    )
            elif "Frame_Shift" in fields[9]:
                hgvsp_codon = _get_codon_from_frameshift_mutation(fields[39], protpos)
                if fields[42] != str(protpos):
                    logger.warning(
                        "Frameshift mutation with different protpos: "
                        "HGVSp = %s, protpos = %s, codon = %s",
                        fields[39],
                        protpos,
                        fields[42],
                    )
                if "fs" not in fields[39].lower():
                    logger.warning(
                        "Frameshift mutation without 'fs' in HGVSp: %s",
                        fields[39],
                    )

            # If the HGVSp codon is not None, log if it does not matchthe protpos field.
            if hgvsp_codon is not None:
                if protpos != hgvsp_codon:
                    logger.warning(
                        "Mismatch: protpos = %s, " "hgvs p= %s, hgvsp_codon = %s",
                        protpos,
                        fields[39],
                        hgvsp_codon,
                    )

            mutation = {
                "genie_version": genie_version,
                "gene": fields[0],
                "center": fields[2],
                "build": fields[3],
                "chromosome": fields[4],
                "start": fields[5],
                "end": fields[6],
                "strand": fields[7],
                "consequence": fields[8],
                "variant_classification": fields[9],
                "variant_type": fields[10],
                "ref": fields[11],
                "alt1": fields[12],
                "alt2": fields[13],
                "rsid": fields[14],
                "tumour_ref_count": fields[33],
                "tumour_alt_count": fields[34],
                "tumour_total_count": fields[61],
                "sample": sample_id,
                "patient": clinical.patient,
                "hgvsc": hgvsc,
                "hgvsp": fields[39],
                "ensembl_transcript_id": fields[40],
                "refseq": fields[41],
                "protpos": protpos,
                "hgvsp_codon": hgvsp_codon,
                "exon": exon,
                "polyphen_prediction": fields[55],
                "sift_prediction": fields[57],
                "age_in_days": clinical.age_in_days,
                "seq_year": clinical.seq_year,
                "assay_id": clinical.assay_id,
                "oncotree_code": clinical.oncotree_code,
                "cancer_type": clinical.cancer_type,
                "cancer_type_detailed": clinical.cancer_type_detailed,
                "sample_type": clinical.sample_type,
            }

            json.dump(mutation, writer)
            writer.write("\n")
    print("FINISHED")


def _get_protpos_as_integer(
    protpos: str,
) -> int | None:

    if not protpos:
        return None

    try:
        return int(protpos)
    except ValueError:
        return None


def _get_codon_from_nonsense_mutation(hgvsp: str, protpos: int | None) -> int | None:

    # If the HGVSp field contains an underscore indicating that a deletion,
    # insertion, or indel spans multiple residues and introduces a premature stop
    # codon, split it and take the part before the underscore. If a single codon
    # with an asterisk, take the part before the asterisk.
    # Then remove any non-numeric characters to extract the codon number.
    # TODO check is 'Ter' is used.
    if "_" in hgvsp:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("_")[0])
    else:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("*")[0])

    try:
        return int(numbers)
    except ValueError:
        return protpos


def _get_codon_from_frameshift_mutation(hgvsp: str, protpos: int | None) -> int | None:

    # If the HGVSp field contains _, split it and take the part
    # before the _.
    # If the HGVSp field contains fs, split it and take the part
    # before the fs, else take the whole string.
    # Then remove any non-numeric characters to extract the codon number.
    if "_" in hgvsp:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("_")[0])
    elif "fs" in hgvsp:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("fs")[0])
    else:
        numbers = re.sub(r"[^0-9]", "", hgvsp)

    try:
        return int(numbers)
    except ValueError:
        return protpos
