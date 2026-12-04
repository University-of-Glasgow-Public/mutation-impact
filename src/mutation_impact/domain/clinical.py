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
        age: Age at sampling. <18 changed to 17, >89 changed to 90,
        Unknown changed to -1.
        oncotree_code: OncoTree disease code.
        cancer_type: Cancer type.
        cancer_type_detailed: Detailed cancer type.
        sample_type: Sample type.
        assay_id: Assay identifier.
    """

    patient: str | None = None
    sample: str | None = None
    age: int | None = None
    oncotree_code: str | None = Field(alias="oncotreeCode")
    cancer_type: str | None = Field(alias="cancerType")
    cancer_type_detailed: str | None = Field(alias="cancerTypeDetailed")
    sample_type: str | None = Field(alias="sampleType")
    assay_id: str | None = Field(alias="assayId")

    class Settings:
        """
        Beanie Settings
        Maps this document to the MongoDB 'clinicals' collection.
        """

        name = "clinicals"
