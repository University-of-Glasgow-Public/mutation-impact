from __future__ import annotations

import json
import re
from pathlib import Path

from mutation_impact.database.connection import init_database
from mutation_impact.domain.clinical import Clinical


def process_clinical_sample(
    input_filename: str, output_filename: str, log_filename: str
) -> None:

    print("Parsing clinical sample file...")

    with (
        open(input_filename, encoding="utf-8") as reader,
        open(output_filename, "w", encoding="utf-8") as writer,
        open(log_filename, "w", encoding="utf-8") as log_writer,
    ):
        withheld_counter = 0
        unknown_counter = 0
        less_than_18_counter = 0
        greater_than_89_counter = 0
        cfDNA_counter = 0
        uninterpretable_age_counter = 0
        uninterpretable_age_in_days_counter = 0
        missing_year_counter = 0
        records_total = 0
        tumour_counter = 0
        for line in reader:

            if not line.startswith("GENIE"):
                continue
            records_total += 1
            fields = line.rstrip("\n").split("\t")

            age = _get_age_as_integer(fields[2])
            age_in_days = _get_age_in_days_as_integer(fields[8])
            year = _get_year_as_integer(fields[10])

            if fields[2].lower() == "withheld":
                withheld_counter += 1
            elif fields[2].lower() == "unknown":
                unknown_counter += 1
            elif fields[2] == "<18":
                less_than_18_counter += 1
            elif fields[2] == ">89":
                greater_than_89_counter += 1
            if fields[11].lower() == "cfdna":
                cfDNA_counter += 1
            if fields[10] == "":
                missing_year_counter += 1
            if str(age) != fields[2]:
                uninterpretable_age_counter += 1
                log_writer.write(
                    f"Age value changed from {fields[2]} to {age} "
                    f"for patient {fields[0]} and sample {fields[1]}"
                )
                log_writer.write("\n")
            if str(age_in_days) != fields[8]:
                uninterpretable_age_in_days_counter += 1
                log_writer.write(
                    f"Age in days value changed from {fields[8]} to {age_in_days} "
                    f"for patient {fields[0]} and sample {fields[1]}"
                )
                log_writer.write("\n")
            if str(year) != fields[10]:
                log_writer.write(
                    f"Year value changed from {fields[10]} to {year} "
                    f"for patient {fields[0]} and sample {fields[1]}"
                )
                log_writer.write("\n")
            record = {
                "patient": fields[0],
                "sample": fields[1],
                "age": fields[2],
                "age_as_int": age,
                "age_in_days": age_in_days,
                "oncotree_code": fields[3],
                "sample_type": fields[4],
                "assay_id": fields[5],
                "cancer_type": fields[6],
                "cancer_type_detailed": fields[7],
                "seq_year": year,
                "sample_class": fields[11],
            }
            if "Tumor" == fields[11]:
                tumour_counter += 1
                json.dump(record, writer)
                writer.write("\n")

        log_writer.write(
            f"Total records: {records_total}, "
            f"Tumour records: {tumour_counter}, "
            f"Total withheld: {withheld_counter}, "
            f"Total unknown: {unknown_counter}, "
            f"Total <18: {less_than_18_counter}, "
            f"Total >89: {greater_than_89_counter}, "
            f"Total ctDNA: {cfDNA_counter}, "
            f"Total missing year: {missing_year_counter}, "
            f"Total uninterpretable age: {uninterpretable_age_counter}, "
            f"Total uninterpretable age in days: {uninterpretable_age_in_days_counter}"
        )
        log_writer.write("\n")

    print("FINISHED")


async def process_mutations_extended(
    input_filename: str, output_filename: str, log_filename: str
) -> None:

    genie_version = Path(output_filename).stem

    await init_database()

    with (
        open(input_filename, encoding="utf-8") as reader,
        open(output_filename, "w", encoding="utf-8") as writer,
        open(log_filename, "w", encoding="utf-8") as log_writer,
    ):
        first = True

        for line in reader:

            if first:
                first = False
                continue

            fields = line.rstrip("\n").split("\t")
            sample_id = fields[16]

            clinical = await Clinical.find_one(Clinical.sample == sample_id)

            if clinical is None:

                log_writer.write(f"Clinical record not found for sample {sample_id}")
                log_writer.write("\n")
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
                    log_writer.write(
                        f"Nonsense mutation with different protpos: "
                        f"HGVSp={fields[39]}, protpos={protpos}, codon={fields[42]}"
                    )
                    log_writer.write("\n")
            elif "Frame_Shift" in fields[9]:
                hgvsp_codon = _get_codon_from_frameshift_mutation(fields[39], protpos)
                if fields[42] != str(protpos):
                    log_writer.write(
                        f"Frameshift mutation with different protpos: "
                        f"HGVSp={fields[39]}, protpos={protpos}, codon={fields[42]}"
                    )
                    log_writer.write("\n")
                if "fs" not in fields[39].lower():
                    log_writer.write(
                        f"Frameshift mutation without 'fs' in HGVSp: {fields[39]}"
                    )
                    log_writer.write("\n")

            # If the HGVSp codon is not None, log if it does not matchthe protpos field.
            if hgvsp_codon is not None:
                if protpos != hgvsp_codon:
                    log_writer.write(
                        f"Mismatch: protpos={protpos}, "
                        f"hgvsp={fields[39]}, "
                        f"hgvsp_codon={hgvsp_codon}"
                    )
                    log_writer.write("\n")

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


def _get_age_as_integer(age: str | None) -> int | None:
    """
    Convert age string to integer.
    In GENIE v20.0, age is a string that can be a number,
    "Unknown", "Withheld", "<18", or ">89".
    """
    if age is None:
        return None

    age = age.strip()

    if age.lower() == "unknown":
        return -1

    if age.lower() == "withheld":
        return -1

    if age == "<18":
        return -1

    if age == ">89":
        return 90

    return int(age)


def _get_year_as_integer(year: str | None) -> int | None:
    """
    Convert year string to integer.
    In GENIE v20.0, year is a string that can be a number.
    """
    if year is None:
        return None

    year = year.strip()

    if year.lower() == "":
        return -1

    return int(year)


def _get_age_in_days_as_integer(age_in_days: str | None) -> int | None:
    """
    Convert age in days string to integer.
    In GENIE v20.0, age in days is a string that can be a number.
    """
    if age_in_days is None:
        return None

    age_in_days = age_in_days.strip()

    if age_in_days.lower() == "unknown":
        return -1

    if age_in_days.lower() == "withheld":
        return -1

    if age_in_days.lower() == "":
        return -1

    if age_in_days == "<6570":
        return -1

    if age_in_days == ">32485":
        return 32486

    return int(age_in_days)
