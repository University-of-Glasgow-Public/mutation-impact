from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from domain.clinical import Clinical


async def read_genie_data_file(
    self, input_filename: str, output_filename: str, file_type: str
) -> None:

    genie_version = Path(output_filename).stem

    with (
        open(input_filename, encoding="utf-8") as reader,
        open(output_filename, "w", encoding="utf-8") as writer,
    ):

        if file_type == "clinical_sample":
            await self._process_clinical_sample(
                reader,
                writer,
            )

        elif file_type == "mutations_extended":
            await self._process_mutations_extended(
                reader,
                writer,
                genie_version,
            )

    print("FINISHED")


def _process_clinical_sample(self, reader, writer) -> None:

    print("Parsing clinical sample file...")

    for line in csv.reader(csv.reader):

        if not line.startswith("GENIE"):
            continue

        fields = line.rstrip("\n").split("\t")

        record = {
            "patient": fields[0],
            "sample": fields[1],
            "age": fields[2],
            "oncotreeCode": fields[3],
            "sampleType": fields[4],
            "assayId": fields[5],
            "cancerType": fields[6],
            "cancerTypeDetailed": fields[7],
        }

        json.dump(record, writer)
        writer.write("\n")


async def _process_mutations_extended(self, reader, writer, genie_version: str) -> None:

    first = True

    for line in reader:

        if first:
            first = False
            continue

        fields = line.rstrip("\n").split("\t")

        sample_id = fields[16]

        clinical = await Clinical.find_one(Clinical.sample == sample_id)

        if clinical is None:
            print(f"Clinical record not found for " f"sample {sample_id}")
            continue

        # Get the protpos field as an integer so it is stored
        # as a number in the JSON output, rather than a string
        # and can be used for sorting and comparison.
        protpos = self.get_protpos_as_integer(fields[42])

        exon = ""

        # If the exon field contains a slash,
        # split it and take the part before the slash
        if "/" in fields[44]:
            exon = fields[44].split("/")[0]

        hgvsc = ""

        # If the HGVSc field contains a colon,
        # split it and take the part after the colon
        if ":" in fields[37]:
            hgvsc = fields[37].split(":", 1)[1]

        mutation = {
            "genieVersion": genie_version,
            "gene": fields[0],
            "center": fields[2],
            "build": fields[3],
            "chromosome": fields[4],
            "start": fields[5],
            "end": fields[6],
            "strand": fields[7],
            "consequence": fields[8],
            "variantClassification": fields[9],
            "variantType": fields[10],
            "ref": fields[11],
            "alt1": fields[12],
            "alt2": fields[13],
            "rsid": fields[14],
            "sample": sample_id,
            "patient": clinical.patient,
            "hgvsc": hgvsc,
            "hgvsp": fields[39],
            "ensembleTranscriptId": fields[40],
            "refseq": fields[41],
            "protpos": protpos,
            "exon": exon,
            "age": clinical.age,
            "assayId": clinical.assay_id,
            "oncotreeCode": clinical.oncotree_code,
            "cancerType": clinical.cancer_type,
            "cancerTypeDetailed": clinical.cancer_type_detailed,
            "cancerTypeHighLevel": clinical.cancer_type_high_level,
            "sampleType": clinical.sample_type,
        }

    json.dump(mutation, writer)
    writer.write("\n")


def get_protpos_as_integer(
    protpos: str,
) -> int | None:

    if not protpos:
        return None

    try:
        return int(protpos)
    except ValueError:
        return None


def get_codon_from_nonsense_mutation(hgvsp: str, protpos: int | None) -> int | None:

    # If the HGVSp field contains an underscore indicating that a deletion,
    # insertion, or indel spans multiple residues and introduces a premature stop
    # codon, split it and take the part before the underscore. If a single codon
    # with an asterisk, take the part before the asterisk.
    # Then remove any non-numeric characters to extract the codon number.
    # This is used to overwrite the protpos value with
    # the first residue of the affected codon. TODO check is 'Ter' is used.
    if "_" in hgvsp:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("_")[0])
    else:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("*")[0])

    try:
        pos = int(numbers)
        if pos != protpos:
            print(
                f"Nonsense mutation with different protpos: "
                f"HGVSp={hgvsp}, protpos={protpos}, codon={pos}"
            )
        return int(numbers)
    except ValueError:
        return protpos


def get_codon_from_frameshift_mutation(hgvsp: str, protpos: int | None) -> int | None:

    # If the HGVSp field contains fs, split it and take the part
    # before the fs, else take the whole string.
    # Then remove any non-numeric characters to extract the codon number.
    # This is used to overwrite the protpos value with
    # the first residue of the affected codon. TODO check is 'Ter' is used.
    if "fs" in hgvsp:
        numbers = re.sub(r"[^0-9]", "", hgvsp.split("fs")[0])
    else:
        numbers = re.sub(r"[^0-9]", "", hgvsp)
        print(f"Frameshift mutation without 'fs' in HGVSp: {hgvsp}")

    try:
        pos = int(numbers)
        if pos != protpos:
            print(
                f"Frameshift mutation with different protpos: "
                f"HGVSp={hgvsp}, protpos={protpos}, codon={pos}"
            )
        return int(numbers)
    except ValueError:
        return protpos
