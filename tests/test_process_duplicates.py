# tests/test_process_duplicates.py

from dataclasses import dataclass

from mutation_impact.services.process_duplicates import (
    select_best_record,
    select_most_recent,
)


@dataclass
class ClinicalRecord:
    sample: str = "S1"
    patient: str = "P1"
    sample_type: str | None = None
    age_in_days: int | None = None
    seq_year: int | None = None
    oncotree_code: str | None = None


def test_returns_none_when_no_matching_sample_types():

    dodgy1 = ClinicalRecord(sample_type="Rubbish1")
    dodgy2 = ClinicalRecord(sample_type="Rubbish2")

    records = [dodgy1, dodgy2]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is None


def test_returns_record_for_highest_priority_sample_type():

    primary = ClinicalRecord(sample_type="Primary")
    metastasis = ClinicalRecord(sample_type="Metastasis")

    records = [metastasis, primary]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is primary


def test_returns_record_for_highest_priority_sample_type_no_primary():

    uncollected = ClinicalRecord(sample_type="Not Collected")
    heme = ClinicalRecord(sample_type="Not Applicable or Heme")

    records = [uncollected, heme]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is heme


def test_returns_record_for_highest_priority_sample_type_with_one_dodgy():

    dodgy = ClinicalRecord(sample_type="Rubbish1")
    unspecified = ClinicalRecord(sample_type="Unspecified")

    records = [dodgy, unspecified]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is unspecified


def test_selects_highest_age_in_days():
    older = ClinicalRecord(
        sample="S1",
        age_in_days=100,
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        age_in_days=200,
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is newer


def test_selects_highest_age_in_seq_years():
    older = ClinicalRecord(
        sample="S1",
        seq_year=2019,
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        seq_year=2020,
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is newer


def test_selects_lowest_age_in_age_in_days():
    older = ClinicalRecord(
        sample="S1",
        age_in_days=100,
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        age_in_days=200,
        oncotree_code="UNKNOWN",
    )

    result = select_most_recent([older, newer])

    assert result is older


def test_selects_lowest_age_in_seq_years():
    older = ClinicalRecord(
        sample="S1",
        seq_year=2019,
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        seq_year=2020,
        oncotree_code="UNKNOWN",
    )

    result = select_most_recent([older, newer])

    assert result is older


def test_selects_highest_age_in_seq_years_with_negative_age():
    older = ClinicalRecord(
        sample="S1",
        age_in_days=-1,
        seq_year=2019,
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        age_in_days=-1,
        seq_year=2020,
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is newer


def test_selects_none_with_no_age_or_seq_year():
    older = ClinicalRecord(
        sample="S1",
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is None
