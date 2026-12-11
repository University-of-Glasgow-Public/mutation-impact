from __future__ import annotations

from beanie import Document
from pydantic import Field


class Clinical(Document):
    """
    Represents a document in the 'clinicals' collection in MongoDB, which is derived
    from an entry in data_clinical_sample.txt from the GENIE dataset.
    It is used only as in intermediate representation of these data
    before being merged into a Mutation object.

    Attributes:
        patient: Patient identifier.
        sample: Sample identifier.
        age: Age as in Genie.,
        age_as_int: Age at sampling. <18 changed to 17, >89 changed to 90,
        Unknown changed to -1.
        age_in_days: Age (in days) at which sequencing was reported.
        seq_year: Date sample was sequenced in years (i.e. 2017).
        oncotree_code: OncoTree disease code.
        cancer_type: Cancer type.
        cancer_type_detailed: Detailed cancer type.
        sample_type: Sample type.
        assay_id: Assay identifier.
        sample_class: Sample class (i.e. Tumor or ctDNA).
    """

    patient: str | None = None
    sample: str | None = None
    age: str | None = None
    age_as_int: int | None = None
    age_in_days: int | None = None
    seq_year: int | None = None
    oncotree_code: str | None
    cancer_type: str | None
    cancer_type_detailed: str | None
    sample_type: str | None
    assay_id: str | None
    sample_class: str | None
    selected_for_prevalence: bool = Field(
        default=False,
        description="Whether this sample is used in prevalence calculations",
    )

    class Settings:
        """
        Beanie Settings
        Maps this document to the MongoDB 'clinicals' collection.
        """

        name = "clinicals"
        indexes = [
            "sample",
        ]
