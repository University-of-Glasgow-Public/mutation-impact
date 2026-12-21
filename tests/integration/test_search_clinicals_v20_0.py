# tests/integration/test_search_clnicals.py

import pytest

from mutation_impact.database.connection import init_database
from mutation_impact.services.clinical_service import (
    find_clinicals_by_patient,
    find_selected_clinical_by_sample,
)


# Patient "GENIE-CHOP-C1024713" with two records with diff age in days
# one with sample type Metastasis and one Unspecified. Pick metastasis
@pytest.mark.asyncio
async def test_find_by_sample_type():

    await init_database()
    clinicals = await find_clinicals_by_patient("GENIE-CHOP-C1024713")
    assert len(clinicals) == 2

    count = 0
    sample_id = None

    for clinical in clinicals:
        if clinical.selected_for_prevalence:
            count += 1
            sample_id = clinical.sample

    assert count == 1
    assert sample_id == "GENIE-CHOP-C1024713-BSTW2KRSY8"


# Patient "GENIE-CHOP-C1026189" with four records with age in days
# Select older Primary vs more recent Metastasis random pick of two equal on
# age, sample type and oncotree code, differing only on assay_id
@pytest.mark.asyncio
async def test_find_by_sample_type_overide_age_random():

    await init_database()
    clinicals = await find_clinicals_by_patient("GENIE-CHOP-C1026189")
    assert len(clinicals) == 4

    count = 0
    sample_id = None

    for clinical in clinicals:
        if clinical.selected_for_prevalence:
            count += 1
            sample_id = clinical.sample

    assert count == 1
    assert (
        sample_id == "GENIE-CHOP-C1026189-BSKMKCB3FJ"
        or sample_id == "GENIE-CHOP-C1026189-BSZCNRWXQ0"
    )


# Patient "GENIE-CHOP-C1037382" with eleven records with age in days
# Select most recent not applicable or Heme vs any Metastasis or
# unspecified
@pytest.mark.asyncio
async def test_find_by_sample_type_and_age():

    await init_database()
    clinicals = await find_clinicals_by_patient("GENIE-CHOP-C1037382")
    assert len(clinicals) == 11

    count = 0
    sample_id = None

    for clinical in clinicals:
        if clinical.selected_for_prevalence:
            count += 1
            sample_id = clinical.sample

    assert count == 1
    assert sample_id == "GENIE-CHOP-C1037382-BSNN6HG45K"


# Patient "GENIE-MSK-P-0015426" with three Metastasis records without age in days
# Select most recent based on seq year
@pytest.mark.asyncio
async def test_find_by_sample_type_and_seq_year():

    await init_database()
    clinicals = await find_clinicals_by_patient("GENIE-MSK-P-0015426")
    assert len(clinicals) == 3

    count = 0
    sample_id = None

    for clinical in clinicals:
        if clinical.selected_for_prevalence:
            count += 1
            sample_id = clinical.sample

    assert count == 1
    assert sample_id == "GENIE-MSK-P-0015426-T04-IM6"


@pytest.mark.asyncio
async def test_find_by_sample():

    await init_database()
    clinical = await find_selected_clinical_by_sample("GENIE-CHOP-C1270098-BS7DNEFT3F")
    assert clinical.selected_for_prevalence
    assert clinical.patient == "GENIE-CHOP-C1270098"
    assert clinical.seq_year == 2019
    assert clinical.age_in_days == 1082
    assert clinical.assay_id == "CHOP-HEMEP"
