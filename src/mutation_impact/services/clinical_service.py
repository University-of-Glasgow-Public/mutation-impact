# services/clnical_service.py

from mutation_impact.domain.clinical import Clinical


async def find_clinicals_by_patient(patient: str) -> list[Clinical]:
    query = {}
    query["patient"] = patient
    matching_clinicals = await Clinical.find(query).to_list()
    return matching_clinicals


async def find_selected_clinical_by_sample(sample: str) -> Clinical:
    query = {}
    query["sample"] = sample
    query["selected_for_prevalence"] = True
    clinical = await Clinical.find_one(query)
    return clinical
