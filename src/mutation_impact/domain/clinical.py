from __future__ import annotations

from beanie import Document


class Clinical(Document):

    patient: str | None = None
    sample: str | None = None
    age: str | None = None
    oncotree_code: str | None = None
    cancer_type: str | None = None
    cancer_type_detailed: str | None = None
    cancer_type_high_level: str | None = None
    sample_type: str | None = None
    assay_id: str | None = None

    class Settings:
        name = "clinical"
