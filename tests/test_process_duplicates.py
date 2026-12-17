# tests/test_process_duplicates.py

from dataclasses import dataclass

from bson import ObjectId

from mutation_impact.services.process_duplicates import (
    has_age,
    has_seq_year,
    select_best_record,
    select_canonical_records,
    select_most_recent,
)


@dataclass
class ClinicalRecord:
    id: ObjectId | None = None
    sample: str = "S1"
    patient: str = "P1"
    sample_type: str | None = None
    age_in_days: int | None = None
    seq_year: int | None = None
    oncotree_code: str | None = None
    cancer_type: str = "Non-Small Cell Lung Cancer"


def test_has_age():

    with_age = ClinicalRecord(age_in_days=100)
    with_negative_age = ClinicalRecord(age_in_days=-1)
    without_age = ClinicalRecord()

    assert has_age(with_age)
    assert not has_age(with_negative_age)
    assert not has_age(without_age)


def test_has_seq_year():

    with_seq_year = ClinicalRecord(seq_year=2017)
    without_seq_year = ClinicalRecord()

    assert has_seq_year(with_seq_year)
    assert not has_seq_year(without_seq_year)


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


def test_selects_highest_age_in_seq_years_with_all_negative_age():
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


def test_selects_lowest_age_in_age_in_days_code_unknown():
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


def test_selects_lowest_age_in_seq_years_code_unknown():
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


def test_selects_something_with_negative_age_and_year():
    older = ClinicalRecord(
        sample="S1",
        age_in_days=-1,
        seq_year=-1,
        oncotree_code="BRCA",
    )

    newer = ClinicalRecord(
        sample="S2",
        age_in_days=-1,
        seq_year=-1,
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is newer or result is older


def test_selects_brca_with_negative_age_and_year():
    older = ClinicalRecord(
        sample="S1",
        age_in_days=-1,
        seq_year=-1,
        oncotree_code="UNKNOWN",
    )

    newer = ClinicalRecord(
        sample="S2",
        age_in_days=-1,
        seq_year=-1,
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is newer


# This is a redundent test in since it should never happen.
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


def test_selects_canonical_records():

    id1 = ObjectId("507f1f77bcf86cd799439011")
    id2 = ObjectId("507f1f77bcf86cd799439012")
    id3 = ObjectId("507f1f77bcf86cd799439013")
    id4 = ObjectId("507f1f77bcf86cd799439014")
    id5 = ObjectId("507f1f77bcf86cd799439015")
    id6 = ObjectId("507f1f77bcf86cd799439016")
    id7 = ObjectId("507f1f77bcf86cd799439017")
    id8 = ObjectId("507f1f77bcf86cd799439018")
    id9 = ObjectId("507f1f77bcf86cd799439019")
    olderP1 = ClinicalRecord(
        id=id1,
        patient="P1",
        sample="P1=S1",
        age_in_days=-1,
        seq_year=2019,
        oncotree_code="BRCA",
        sample_type="Primary",
    )
    newerP1 = ClinicalRecord(
        id=id2,
        patient="P1",
        sample="P1-S2",
        age_in_days=-1,
        seq_year=2020,
        oncotree_code="BRCA",
        sample_type="Primary",
    )
    singleP2 = ClinicalRecord(
        id=id3,
        patient="P2",
        sample="P2-S1",
        age_in_days=700,
        oncotree_code="BRCA",
        sample_type="Primary",
    )
    oldestP3 = ClinicalRecord(
        id=id4,
        patient="P3",
        sample="P3=S1",
        age_in_days=500,
        oncotree_code="BRCA",
        sample_type="Primary",
    )
    middleP3 = ClinicalRecord(
        id=id5,
        patient="P3",
        sample="P3-S2",
        age_in_days=600,
        oncotree_code="BRCA",
        sample_type="Primary",
    )
    newestP3 = ClinicalRecord(
        id=id6,
        patient="P3",
        sample="P3-S3",
        age_in_days=700,
        oncotree_code="UNKNOWN",
        sample_type="Primary",
    )
    oldestP4 = ClinicalRecord(
        id=id7,
        patient="P4",
        sample="P4=S1",
        age_in_days=500,
        oncotree_code="BRCA",
        sample_type="Primary",
    )
    middleP4 = ClinicalRecord(
        id=id8,
        patient="P4",
        sample="P4-S2",
        age_in_days=600,
        oncotree_code="BRCA",
        sample_type="Metastasis",
    )
    newestP4 = ClinicalRecord(
        id=id9,
        patient="P4",
        sample="P4-S3",
        age_in_days=700,
        oncotree_code="UNKNOWN",
        sample_type="Primary",
    )

    result = select_canonical_records(
        [
            olderP1,
            newerP1,
            singleP2,
            oldestP3,
            middleP3,
            newestP3,
            oldestP4,
            middleP4,
            newestP4,
        ]
    )

    assert len(result) == 4
    assert result[0] == id2
    assert result[1] == id3
    assert result[2] == id5
    assert result[3] == id7
