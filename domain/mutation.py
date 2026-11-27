import logging
import re

from beanie import Document

logger = logging.getLogger(__name__)


class Mutation(Document):
    # Hugo_Symbol
    gene: str | None = None

    # Center
    center: str | None = None

    # NCBI_Build e.g. GRCh37
    build: str | None = None

    # Chromosome
    chromosome: str | None = None

    # Start_Position
    start: str | None = None

    # End_Position
    end: str | None = None

    # Strand
    strand: str | None = None

    # Consequence e.g. missense_variant
    consequence: str | None = None

    # e.g. In_Frame_Del
    variant_classification: str | None = None

    # e.g. SNP
    variant_type: str | None = None

    # Reference_Allele
    ref: str | None = None

    # Tumor_Seq_Allele1
    alt1: str | None = None

    # Tumor_Seq_Allele2
    alt2: str | None = None

    # dbSNP_RS
    rsid: str | None = None

    # Tumor_Sample_Barcode
    sample: str | None = None

    tumour_ref_count: str | None = None
    tumour_alt_count: str | None = None
    tumour_total_count: str | None = None

    # HGVSc
    hgvsc: str | None = None

    # HGVSp_Short
    hgvsp: str | None = None

    # Transcript_ID
    ensemble_transcript_id: str | None = None

    # RefSeq
    refseq: str | None = None

    # Protein_position
    protpos: int | None = None

    # First affected codon for frameshift/nonsense mutations
    hgvsp_codon: int | None = None

    # Exon_Number
    exon: str | None = None

    # Polyphen_Prediction
    polyphen_prediction: str | None = None

    # SIFT_Prediction
    sift_prediction: str | None = None

    # Clinical sample data
    patient: str | None = None

    # Integer, <18, >89, Unknown
    age: str | None = None

    oncotree_code: str | None = None
    sample_type: str | None = None
    assay_id: str | None = None

    cancer_type: str | None = None
    cancer_type_detailed: str | None = None
    cancer_type_high_level: str | None = None

    genie_version: str | None = None

    # Not persisted
    is_duplicate: bool = False
    is_countable: bool = False

    class Settings:
        name = "mutations"

    @property
    def key_for_duplicate_removal_hgvsp(self) -> str:
        return f"{self.patient}:{self.hgvsp}"

    @property
    def key_for_duplicate_removal_hgvsc(self) -> str:
        return f"{self.patient}:{self.hgvsc}"

    @property
    def protpos_as_string(self) -> str:
        return "" if self.protpos is None else str(self.protpos)

    def is_primary(self) -> bool:
        return self.sample_type is not None and self.sample_type.lower() == "primary"

    def has_oncotree_code(self) -> bool:
        return (
            self.oncotree_code is not None and self.oncotree_code.upper() != "UNKNOWN"
        )

    @staticmethod
    def _age_to_int(age: str) -> int:
        if age == "<18":
            return 17
        if age == ">89":
            return 90
        if age.lower() == "unknown":
            return -1
        return int(age)

    def is_more_recent_than(self, other: "Mutation") -> bool:
        return self._age_to_int(self.age) > self._age_to_int(other.age)

    def inframe_deletion_matches_or_is_smaller(
        self,
        vua_hgvs: str,
    ) -> bool:

        # Can't compare if variant does not have HGVS values
        # but return True if it's an exact match

        if vua_hgvs.startswith("p."):
            if self.hgvsp is None:
                return False

            if self.hgvsp == vua_hgvs:
                return True

        if vua_hgvs.startswith("c."):
            if self.hgvsc is None:
                return False

            if self.hgvsc == vua_hgvs:
                return True

        try:
            assessment_range = self._get_lower_and_upper_values_from_hgvs(vua_hgvs)

            this_range = (
                self._get_lower_and_upper_values_from_hgvs(self.hgvsp)
                if vua_hgvs.startswith("p.")
                else self._get_lower_and_upper_values_from_hgvs(self.hgvsc)
            )

        except (ValueError, TypeError):
            logger.debug(
                "Inframe deletion had hgvsp=%s or hgvsc=%s without numeric value",
                self.hgvsp,
                self.hgvsc,
            )
            return False

        # Same size but not exact match (e.g. delins)
        if (
            this_range[0] == assessment_range[0]
            and this_range[1] == assessment_range[1]
        ):
            return False

        # This deletion lies within the assessed region
        return (
            this_range[0] >= assessment_range[0]
            and this_range[1] <= assessment_range[1]
        )

    @staticmethod
    def _get_lower_and_upper_values_from_hgvs(
        hgvs: str,
    ) -> tuple[int, int]:

        if "_" in hgvs:
            lower, upper = hgvs.split("_", 1)

            lower_num = int(re.sub(r"[^0-9]", "", lower))

            upper_num = int(re.sub(r"[^0-9]", "", upper))

            return lower_num, upper_num

        value = int(re.sub(r"[^0-9]", "", hgvs))

        return value, value

    def __str__(self) -> str:
        return (
            f"Mutation(gene={self.gene}, "
            f"chromosome={self.chromosome}, "
            f"start={self.start}, "
            f"end={self.end}, "
            f"ref={self.ref}, "
            f"alt2={self.alt2}, "
            f"sample={self.sample}, "
            f"hgvsc={self.hgvsc}, "
            f"hgvsp={self.hgvsp}, "
            f"patient={self.patient})"
        )
