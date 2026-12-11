from __future__ import annotations

import json
import logging

logger = logging.getLogger(__name__)


def process_clinical_sample(
    input_filename: str, output_filename: str, log_filename: str
) -> None:

    print("Parsing clinical sample file...")
    logging.basicConfig(
        filename=log_filename,
        level=logging.INFO,
        format="%(asctime)s %(message)s",
    )
    with (
        open(input_filename, encoding="utf-8") as reader,
        open(output_filename, "w", encoding="utf-8") as writer,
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
                logger.info(
                    "Age value changed from %s to %s for patient %s and sample %s",
                    fields[2],
                    age,
                    fields[0],
                    fields[1],
                )
            if str(age_in_days) != fields[8]:
                uninterpretable_age_in_days_counter += 1
                logger.info(
                    "Age in days value changed from %s to %s "
                    "for patient %s and sample %s",
                    fields[8],
                    age_in_days,
                    fields[0],
                    fields[1],
                )
            if str(year) != fields[10]:
                logger.info(
                    "Year value changed from %s to %s " "for patient %s and sample %s",
                    fields[10],
                    year,
                    fields[0],
                    fields[1],
                )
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
                "selected_for_prevalence": False,
            }
            if "Tumor" == fields[11]:
                tumour_counter += 1
                json.dump(record, writer)
                writer.write("\n")

        logger.info(
            "Total records: %s, Total sample class Tumor records: %s, "
            "Total sample class ctDNA records: %s, "
            "Total age withheld: %s, Total age unknown: %s, Total age <18: %s, "
            "Total age >89: %s, Total inexact age: %s, Total inexact age in days: %s, "
            "Total missing year: %s",
            records_total,
            tumour_counter,
            cfDNA_counter,
            withheld_counter,
            unknown_counter,
            less_than_18_counter,
            greater_than_89_counter,
            uninterpretable_age_counter,
            uninterpretable_age_in_days_counter,
            missing_year_counter,
        )
    print("FINISHED")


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
