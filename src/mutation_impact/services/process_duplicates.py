# services/process_duplicates.py

import logging
from collections import defaultdict

from bson import ObjectId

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


def has_age(record):
    # second conditional is used to return false where age as an int is an approximation
    # resuting from instances where original age was "withheld", "unknown" or "<17".
    # In v20.0, 1542 records have -1 as the age in dayes.
    return record.age_in_days is not None and record.age_in_days >= 0


def has_seq_year(record):
    # No second conditional is applied here as this is the last resort so we want to
    # consider samples even if they have a nonsense year. In v20.0 this applies to 277
    # records.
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
    Where samples are otherwise equally ranked, use sample ID as a
    deterministic tie-breaker to ensure reproducible mutation prevalence.
    """
    with_age = [r for r in records if has_age(r)]
    if with_age:
        return max(
            with_age,
            key=lambda r: (
                r.oncotree_code and r.oncotree_code.lower() != "unknown",
                r.age_in_days,
                r.sample,
            ),
        )

    with_year = [r for r in records if has_seq_year(r)]
    if with_year:
        return max(
            with_year,
            key=lambda r: (
                r.oncotree_code and r.oncotree_code.lower() != "unknown",
                r.seq_year,
                r.sample,
            ),
        )
    # In v20.0 we should never reach this code block as all records have a
    # seq year even if its a nonsense value of -1 (n=277)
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

    logging.basicConfig(
        filename=log_filename,
        level=logging.INFO,
        format="%(asctime)s %(message)s",
    )
    await init_database()
    clinicals = await Clinical.find_all().to_list()
    # ambiguities = find_tied_records(clinicals)
    selected_ids = select_canonical_records(clinicals)
    # Flag selected records
    for selected_id in selected_ids:
        await Clinical.find_one(Clinical.id == selected_id).update(
            {"$set": {"selected_for_prevalence": True}}
        )


def select_canonical_records(records: list[Clinical]) -> list[ObjectId]:
    """
    Takes a list of Clinical records from the MongoDB representation
    of data_clinical_sample.txt and picks the canonical sample for each patient
    returning a list of primary keys for the records selected.
    The record selected in the most recent sample with a known oncotree code
    prioritising according to the TUMOUR_PRIORITY list above.
    """
    print(f"Processing {len(records)} clinicals records")
    patients = defaultdict(list)
    for clinical in records:
        patients[clinical.patient].append(clinical)

    selected_ids = []
    patients_with_multiple_oncotree_codes = 0
    patients_with_primary_and_heme = 0
    patient_with_single_sample = 0
    patient_with_none = 0
    for patient, records in patients.items():
        if len(records) > 1:

            oncotrees = {r.oncotree_code for r in records if r.oncotree_code}
            sample_types = {r.sample_type for r in records if r.sample_type}
            if "Primary" in sample_types and "Not Applicable or Heme" in sample_types:
                patients_with_primary_and_heme += 1
            if len(oncotrees) > 1:
                patients_with_multiple_oncotree_codes += 1
            selected = select_best_record(patient, records)

        else:
            patient_with_single_sample += 1
            selected = records[0]

        if selected:
            selected_ids.append(selected.id)
        else:
            logger.warning(
                "Patient %s has %d records but none selected.",
                patient,
                len(records),
            )
            patient_with_none += 1

    logger.info(
        "Total %s records, selected %s records, unique patient ids: %s, "
        "single sample patients: %s, zero sample patients: %s, "
        "patients with more than one OncoTree code: %s, "
        "Patients with conflicting sample type: %s.",
        len(records),
        len(selected_ids),
        len(patients),
        patient_with_single_sample,
        patient_with_none,
        patients_with_multiple_oncotree_codes,
        patients_with_primary_and_heme,
    )

    return selected_ids


def find_tied_records(records: list[Clinical]) -> list[list[Clinical]]:
    patients = defaultdict(list)

    """
    Can be used to quantify tied clinical records that have the same sample type
    age or seq year, that all have a known oncotree code
    """
    for record in records:
        patients[record.patient].append(record)

    tied_groups = []

    for patient_records in patients.values():
        if len(patient_records) < 2:
            continue

        # Find the highest-priority sample type present
        for sample_type in TUMOUR_PRIORITY:
            matching = [r for r in patient_records if r.sample_type == sample_type]

            if matching:
                break
        else:
            continue

        if len(matching) < 2:
            continue

        # Apply the same age/year decision as select_most_recent
        with_age = [r for r in matching if has_age(r)]

        if with_age:
            candidates = with_age

            def key(r):
                return (
                    bool(r.oncotree_code) and r.oncotree_code.lower() != "unknown",
                    r.age_in_days,
                )

        else:
            candidates = [r for r in matching if has_seq_year(r)]

            if not candidates:
                continue

            def key(r):
                return (
                    bool(r.oncotree_code) and r.oncotree_code.lower() != "unknown",
                    r.seq_year,
                )

        # Identify all records sharing the highest ranking
        highest_key = max(key(r) for r in candidates)

        tied = [r for r in candidates if key(r) == highest_key]

        if len(tied) > 1:
            tied_groups.append(tied)

    logger.warning("Patients with tied canonical candidates: %d", len(tied_groups))

    logger.warning(
        "Total records involved: %d", sum(len(group) for group in tied_groups)
    )

    logger.warning(
        "Alternative samples: %d",
        sum(len(group) - 1 for group in tied_groups),
    )
    for group in tied_groups:
        logger.warning("Patient: %s", group[0].patient)

        for record in group:
            logger.warning(
                "Sample %s, %s, %s, %s, %s",
                record.sample,
                record.sample_type,
                record.age_in_days,
                record.seq_year,
                record.oncotree_code,
            )
    return tied_groups


if __name__ == "__main__":
    import asyncio

    asyncio.run(process_clinicals())
