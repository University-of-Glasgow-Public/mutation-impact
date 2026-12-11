import logging
import re

from beanie import Document

logger = logging.getLogger(__name__)


class Mutation(Document):
    """
    Represents a document in the 'mutations' collection in MongoDB, which is derived
    from an entry in data_mutations_extended.txt from the GENIE dataset combined with
    clinical sample data from data_clinical_sample.txt.

    Attributes:
        gene: Hugo_Symbol.
        center: Center that provided the mutation data.
        build: NCBI_Build e.g. GRCh38.
        chromosome: Chromosome.
        start: Start_Position.
        end: End_Position.
        strand: Strand.
        consequence: Consequence e.g. missense_variant.
        variant_classification: e.g. In_Frame_Del.
        variant_type: e.g. SNP.
        ref: Reference_Allele.
        alt1: Tumor_Seq_Allele1.
        alt2: Tumor_Seq_Allele2.
        rsid: dbSNP_RS.
        sample: Tumor_Sample_Barcode.
        tumour_ref_count: Tumor_Ref_Count.
        tumour_alt_count: Tumor_Alt_Count.
        tumour_total_count: Tumor_Total_Count.
        hgvsc: HGVSc with transcript ID removed.
        hgvsp: HGVSp_Short.
        ensemble_transcript_id: Transcript_ID.
        refseq: RefSeq.
        protpos: Protein_position.
        hgvsp_codon: First affected codon for frameshift/nonsense mutations.
        exon: Exon_Number. The first exon from the /-separated genie entry
        polyphen_prediction: Polyphen_Prediction.
        sift_prediction: SIFT_Prediction.
        patient: Patient identifier from clinical sample data.
        age: <18 changed to 17, >89 changed to 90, Unknown changed to -1.
        oncotree_code: OncoTree disease code.
        sample_type: Sample type.
        assay_id: Assay identifier.
        cancer_type: Cancer type.
        cancer_type_detailed: Detailed cancer type.
        cancer_type_high_level: High level cancer type.
        genie_version: GENIE dataset version derived from the output filename.
        is_duplicate: Not persisted. Flag indicating if this mutation is a duplicate.
        is_countable: Not persisted. Flag indicating if this mutation is countable.
    """

    # Hugo_Symbol
    gene: str | None = None

    # Center
    center: str | None = None

    # NCBI_Build e.g. GRCh38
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
    age_in_days: int | None = None
    seq_year: int | None = None
    oncotree_code: str | None = None
    sample_type: str | None = None
    assay_id: str | None = None
    cancer_type: str | None = None
    cancer_type_detailed: str | None = None
    cancer_type_high_level: str | None = None

    # GENIE dataset version derived from the output filename
    genie_version: str | None = None

    # Not persisted
    is_duplicate: bool = False
    is_countable: bool = False

    class Settings:
        """
        Beanie Settings
        Maps this document to the MongoDB 'mutations' collection.
        """

        name = "mutations"
        indexes = [
            "gene",
            "hgvsc",
            "hgvsp",
            "protpos",
            "variant_classification",
            "consequence",
        ]

    # Considered a duplicate if the patient and hgvsp are the same
    @property
    def key_for_duplicate_removal_hgvsp(self) -> str:
        return f"{self.patient}:{self.hgvsp}"

    # Also considered a duplicate if the patient and hgvsc are the same
    @property
    def key_for_duplicate_removal_hgvsc(self) -> str:
        return f"{self.patient}:{self.hgvsc}"

    @property
    def protpos_as_string(self) -> str:
        return "" if self.protpos is None else str(self.protpos)

    @property
    def is_primary(self) -> bool:
        return self.sample_type is not None and self.sample_type.lower() == "primary"

    @property
    def has_oncotree_code(self) -> bool:
        return (
            self.oncotree_code is not None and self.oncotree_code.lower() != "unknown"
        )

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
        # Look for smaller inframe deletions
        try:
            assessment_range = (
                self._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
                    vua_hgvs
                )
            )

            this_range = (
                self._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
                    self.hgvsp
                )
                if vua_hgvs.startswith("p.")
                else self._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
                    self.hgvsc
                )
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

    # Should throw a value error if the HGVS string does not contain a numeric value
    @staticmethod
    def _get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
        hgvs: str,
    ) -> tuple[int, int]:

        if "_" in hgvs:
            lower, upper = hgvs.split("_", 1)

            lower_num = int(re.sub(r"[^0-9]", "", lower))

            upper_num = int(re.sub(r"[^0-9]", "", upper))

            return lower_num, upper_num

        value = int(re.sub(r"[^0-9]", "", hgvs))

        return value, value
