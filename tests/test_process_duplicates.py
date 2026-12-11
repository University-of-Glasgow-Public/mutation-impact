# tests/test_process_duplicates.py


from mutation_impact.domain.clinical import Clinical
from mutation_impact.services.process_duplicates import (
    select_best_record,
    select_most_recent,
)


def test_returns_none_when_no_matching_sample_types():

    dodgy1 = Clinical(sample_type="Rubbish1")
    dodgy2 = Clinical(sample_type="Rubbish2")

    records = [dodgy1, dodgy2]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is None


def test_returns_record_for_highest_priority_sample_type():

    primary = Clinical(sample_type="Primary")
    metastasis = Clinical(sample_type="Metastasis")

    records = [metastasis, primary]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is primary


def test_returns_record_for_highest_priority_sample_type_no_primary():

    uncollected = Clinical(sample_type="Not Collected")
    heme = Clinical(sample_type="Not Applicable or Heme")

    records = [uncollected, heme]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is heme


def test_returns_record_for_highest_priority_sample_type_with_one_dodgy():

    dodgy = Clinical(sample_type="Rubbish1")
    unspecified = Clinical(sample_type="Unspef")

    records = [dodgy, unspecified]

    result = select_best_record(
        patient_id="P1",
        records=records,
    )

    assert result is unspecified


def test_returns_single_matching_record_without_calling_select_most_recent(
    monkeypatch,
):

    primary = Clinical(sample_type="Primary")

    def fail_if_called(*args, **kwargs):
        raise AssertionError("select_most_recent should not be called")

    monkeypatch.setattr(
        "mutation_impact.process_duplicates.select_most_recent",
        fail_if_called,
    )

    result = select_best_record(
        patient_id="P1",
        records=[primary],
    )

    assert result is primary


def test_calls_select_most_recent_when_multiple_matching_records(
    monkeypatch,
):

    primary_1 = Clinical(sample_type="Primary")
    primary_2 = Clinical(sample_type="Primary")
    selected = Clinical(sample_type="Primary")

    called = {}

    def mock_select_most_recent(records, logger):
        called["records"] = records
        called["logger"] = logger
        return selected

    monkeypatch.setattr(
        "mutation_impact.process_duplicates.select_most_recent",
        mock_select_most_recent,
    )

    result = select_best_record(
        patient_id="P1",
        records=[primary_1, primary_2],
    )

    assert result is selected
    assert called["records"] == [primary_1, primary_2]


def test_selects_highest_age_in_days():
    older = Clinical(
        sample="S1",
        age_in_days=100,
        oncotree_code="BRCA",
    )

    newer = Clinical(
        sample="S2",
        age_in_days=200,
        oncotree_code="BRCA",
    )

    result = select_most_recent([older, newer])

    assert result is newer
