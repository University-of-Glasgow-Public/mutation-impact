# services/process_duplicates.py

import logging
from collections import defaultdict

from mutation_impact.database.connection import init_database
from mutation_impact.domain.clinical import Clinical

logger = logging.getLogger(__name__)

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
    # second conditional is used to return false where age as an int is an approximation
    # resuting from instances where original age was "withheld", "unknown" or "<17".
    return record.age_in_days is not None and record.age_in_days >= 0


def has_seq_year(record):
    return record.seq_year is not None


def select_most_recent(records):
    """
    Select the most recent sample with a known oncotree code.
    e.g. if 2 samples both with known codes, select the most recent
    but if the most recent has a code "UNKNOWN" use the older one.
    First preference: more fine-grained highest age_in_days if at
    least one record has an age than is not -1.
    Second preference: more coarse-grained highest seq_year to be
    used if all record ages are -1.
    """
    with_age = [r for r in records if has_age(r)]
    if with_age:
        return max(
            with_age,
            key=lambda r: (
                r.oncotree_code and r.oncotree_code.lower() != "unknown",
                r.age_in_days,
            ),
        )

    with_year = [r for r in records if has_seq_year(r)]
    if with_year:
        return max(
            with_year,
            key=lambda r: (
                r.oncotree_code and r.oncotree_code.lower() != "unknown",
                r.seq_year,
            ),
        )

    logger.warning(
        "Patient samples %s have no age or seq_year",
        [r.sample for r in records],
    )
    return None


def select_best_record(patient_id, records):
    """
    Selects the best record for each patient prioritising based on the
    order in TUMOUR_PRIORITY. If there are multiple samples of the same
    type they are temporally ranked selecting the most recent sample.
    """
    # First check that there are no rogue types and log outliers
    sample_types = {r.sample_type for r in records if r.sample_type}
    unknown_types = sample_types - set(TUMOUR_PRIORITY)
    for sample_type in sorted(unknown_types):
        logger.warning(
            "Patient %s contains unknown sample type: %s",
            patient_id,
            sample_type,
        )

    # Iterate through the ordered sample types and find the most recent
    for sample_type in TUMOUR_PRIORITY:
        matching = [r for r in records if r.sample_type == sample_type]
        if matching:
            if len(matching) > 1:
                return select_most_recent(matching)
            return matching[0]

    return None


async def process_clinicals(log_filename: str) -> None:

    await init_database()

    logging.basicConfig(
        filename=log_filename,
        level=logging.INFO,
        format="%(asctime)s %(message)s",
    )
    clinicals = await Clinical.find_all().to_list()

    patient_ids = {clinical.patient for clinical in clinicals}
    patients = defaultdict(list)

    for clinical in clinicals:
        patients[clinical.patient].append(clinical)

    selected_records = []
    selected_ids = []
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

            if "Primary" in sample_types and "Not Applicable or Heme" in sample_types:
                conflicting_sample_types += 1
                logger.warning(
                    "Patient %s has %s records with conflicting sample types: %s ",
                    patient,
                    len(records),
                    [r.sample_type for r in records],
                )

            if len(oncotrees) > 1:
                conflicting_patients += 1
                if len(cancer_types) == 1:
                    conflicting_patients_with_same_cancer_type += 1

            selected = select_best_record(patient, records)

        else:
            patient_with_single_sample += 1
            selected = records[0]

        if selected:
            selected_records.append(selected)
            selected.selected_for_prevalence = True
            selected_ids.append(selected.id)
        else:
            logger.warning(
                "Patient %s has %d records but none selected.",
                patient,
                len(records),
            )
            patient_with_none += 1

    # Flag selected records
    for selected_id in selected_ids:
        await Clinical.find_one(Clinical.id == selected_id).update(
            {"$set": {"selected_for_prevalence": True}}
        )

    logger.info(
        "Total %s records, selected %s records, unique patient ids: %s, "
        "single sample patients: %s, zero sample patients: %s, "
        "patients with more than one OncoTree code: %s, "
        "patients with conflicting codes with same cancer type: %s, "
        "Patients with conflicting sample type: %s.",
        len(clinicals),
        len(selected_records),
        len(patient_ids),
        patient_with_single_sample,
        patient_with_none,
        conflicting_patients,
        conflicting_patients_with_same_cancer_type,
        conflicting_sample_types,
    )


if __name__ == "__main__":
    import asyncio

    asyncio.run(process_clinicals())
