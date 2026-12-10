# services/remove_duplicates.py

import json
from collections import defaultdict

from mutation_impact.database.connection import init_database
from mutation_impact.domain.clinical import Clinical

# Ordered list of ALL distinct sample_types in data_clinical_sample.txt.
# In v20.0 282 (0.12%) patients have both samples of type "Primary" and
# "Not Applicable or Heme", and this will select the "Primary" sample.
# This may not be correct in all cases but priority has been placed on
# deduplication in order to deliver mutation prevalence scores.
TUMOUR_PRIORITY = [
    "Primary",
    "Not Applicable or Heme",
    "Metastasis",
    "Unspecified",
    "Not Collected",
]


def get_age(record):
    return record.age_in_days


def get_seq_year(record):
    return record.seq_year


def has_age(record):
    return record.age_in_days is not None


def has_seq_year(record):
    return record.seq_year is not None


def select_most_recent(records, log_writer):
    """
    Select the most recent sample with a known oncotree code.
    e.g. if 2 samples both with known codes, select the most recent
    but if the most recent has a code "UNKNOWN" use the older one.
    First preference: more fine-grained highest age_in_days.
    Second preference: more coarse-grained highest seq_year.
    """

    with_age = [r for r in records if has_age(r)]
    if with_age:
        return max(
            with_age,
            key=lambda r: (
                r.age_in_days,
                r.oncotree_code and r.oncotree_code.lower() != "unknown",
            ),
        )

    with_year = [r for r in records if has_seq_year(r)]
    if with_year:
        return max(
            with_year,
            key=lambda r: (
                r.seq_year,
                r.oncotree_code and r.oncotree_code.lower() != "unknown",
            ),
        )

    log_writer.write(
        "Patient samples %s have no age or seq_year",
        [r.sample for r in records],
    )
    return None


def select_best_record(patient_id, records, log_writer):
    """
    Selects the best record for each patient prioritising based on the
    order in TUMOUR_PRIORITY. If there are multiple samples of the same
    type they are temporally ranked selecting the most recent sample.
    """

    # First check that there are no rogue types and log outliers
    sample_types = {r.sample_type for r in records if r.sample_type}
    unknown_types = sample_types - set(TUMOUR_PRIORITY)
    for sample_type in sorted(unknown_types):
        log_writer.write(
            "Patient %s contains unknown sample type: %s",
            patient_id,
            sample_type,
        )

    # Iterate through the ordered sample types and find the most recent
    for sample_type in TUMOUR_PRIORITY:
        matching = [r for r in records if r.sample_type == sample_type]
        if matching:
            if len(matching) > 1:
                return select_most_recent(matching, log_writer)
            return matching[0]

    return None


async def process_clinicals(output_filename: str, log_filename: str) -> None:

    await init_database()

    with (
        open(output_filename, "w", encoding="utf-8") as writer,
        open(log_filename, "w", encoding="utf-8") as log_writer,
    ):

        clinicals = await Clinical.find_all().to_list()

        patient_ids = {clinical.patient for clinical in clinicals}
        patients = defaultdict(list)

        for clinical in clinicals:
            patients[clinical.patient].append(clinical)

        selected_records = []
        conflicting_patients = 0
        conflicting_sample_types = 0
        conflicting_patients_with_same_cancer_type = 0
        patient_with_single_sample = 0
        patient_with_none = 0
        for patient, records in patients.items():
            if len(records) > 1:

                oncotrees = {r.oncotree_code for r in records if r.oncotree_code}
                cancer_types = {r.cancer_type for r in records if r.cancer_type}
                sample_types = {r.sample_type for r in records if r.sample_type}

                if (
                    "Primary" in sample_types
                    and "Not Applicable or Heme" in sample_types
                ):
                    conflicting_sample_types += 1
                    log_writer.write(
                        f"Patient {patient} has {len(records)} records with "
                        f"conflicting sample types "
                        f"{[r.sample_type for r in records]}",
                    )
                    log_writer.write("\n")

                if len(oncotrees) > 1:
                    conflicting_patients += 1
                    if len(cancer_types) == 1:
                        conflicting_patients_with_same_cancer_type += 1

                selected = select_best_record(patient, records, log_writer)

            else:
                patient_with_single_sample += 1
                selected = records[0]

            if selected:
                selected_records.append(selected)
            else:
                log_writer.write(
                    f"Patient {patient} has {len(records)} records but none selected."
                )
                patient_with_none += 1

        for record in selected_records:
            writer.write(
                json.dumps(
                    record.model_dump(mode="json"),
                    default=str,
                )
            )
            writer.write("\n")

        log_writer.write(
            f"Total {len(clinicals)} records, "
            f"selected {len(selected_records)} records, "
            f"unique patient ids: {len(patient_ids)}, "
            f"single sample patients: {patient_with_single_sample}, "
            f"zero sample patients: {patient_with_none}, "
            f"patients with more than one OncoTree code: {conflicting_patients}, "
            "patients with conflicting codes with same cancer type: "
            f"{conflicting_patients_with_same_cancer_type}, "
            f"Patients with conflicting sample type: {conflicting_sample_types}."
        )
        log_writer.write("\n")


if __name__ == "__main__":
    import asyncio

    asyncio.run(process_clinicals())
