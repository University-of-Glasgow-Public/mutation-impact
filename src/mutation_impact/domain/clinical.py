from __future__ import annotations

from beanie import Document
from pydantic import Field


class Clinical(Document):

    patient: str | None = None
    sample: str | None = None
    age: str | None = None
    oncotree_code: str | None = Field(alias="oncotreeCode")
    cancer_type: str | None = Field(alias="cancerType")
    cancer_type_detailed: str | None = Field(alias="cancerTypeDetailed")
    sample_type: str | None = Field(alias="sampleType")
    assay_id: str | None = Field(alias="assayId")

    class Settings:
        name = "clinicals"
