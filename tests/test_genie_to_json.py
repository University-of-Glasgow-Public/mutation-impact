import json
from pathlib import Path

import pytest

from mutation_impact.services.create_clinicals_json import (
    process_clinical_sample,
    process_mutations_extended,
)


def test_process_clinical_sample(tmp_path):
    input_file = Path(__file__).parent / "test_data" / "data_clinical_sample.txt"

    output_file = tmp_path / "clinical_sample.jsonl"

    process_clinical_sample(
        input_file,
        output_file,
    )

    with open(output_file) as f:
        first_record = json.loads(f.readline())
        second_record = json.loads(f.readline())
        third_record = json.loads(f.readline())
        fourth_record = json.loads(f.readline())
        fifth_record = json.loads(f.readline())

    assert first_record["patient"] == "GENIE_P001"
    assert first_record["sample"] == "S001"
    assert first_record["oncotreeCode"] == "LUAD"
    assert first_record["sampleType"] == "Primary"
    assert first_record["assayId"] == "MSK-IMPACT341"
    assert first_record["cancerType"] == "Lung Cancer"
    assert first_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"

    assert second_record["patient"] == "GENIE_P002"
    assert second_record["sample"] == "S002"
    assert second_record["oncotreeCode"] == "BRCA"
    assert second_record["sampleType"] == "Metastasis"
    assert second_record["assayId"] == "MSK-IMPACT468"
    assert second_record["cancerType"] == "Breast Cancer"
    assert second_record["cancerTypeDetailed"] == "Invasive Ductal Carcinoma"

    assert third_record["patient"] == "GENIE_P003"
    assert third_record["sample"] == "S003"
    assert third_record["oncotreeCode"] == "COAD"
    assert third_record["sampleType"] == "Primary"
    assert third_record["assayId"] == "VICC-01"
    assert third_record["cancerType"] == "Colorectal Cancer"
    assert third_record["cancerTypeDetailed"] == "Colon Adenocarcinoma"

    assert fourth_record["patient"] == "GENIE_P004"
    assert fourth_record["sample"] == "S004"
    assert fourth_record["oncotreeCode"] == "MEL"
    assert fourth_record["sampleType"] == "Metastasis"
    assert fourth_record["assayId"] == "DFCI-ONCOPANEL-3"
    assert fourth_record["cancerType"] == "Skin Cancer"
    assert fourth_record["cancerTypeDetailed"] == "Cutaneous Melanoma"

    assert fifth_record["patient"] == "GENIE_P005"
    assert fifth_record["sample"] == "S005"
    assert fifth_record["oncotreeCode"] == "PAAD"
    assert fifth_record["sampleType"] == "Primary"
    assert fifth_record["assayId"] == "MSK-IMPACT505"
    assert fifth_record["cancerType"] == "Pancreatic Cancer"
    assert fifth_record["cancerTypeDetailed"] == "Pancreatic Ductal Adenocarcinoma"


@pytest.mark.asyncio
async def test_process_mutations_extended(tmp_path):
    input_file = Path(__file__).parent / "test_data" / "data_mutations_extended.txt"

    output_file = tmp_path / "geniev18_0.jsonl"

    await process_mutations_extended(
        input_file,
        output_file,
    )

    with open(output_file) as f:
        first_record = json.loads(f.readline())
        second_record = json.loads(f.readline())
        third_record = json.loads(f.readline())
        fourth_record = json.loads(f.readline())
        fifth_record = json.loads(f.readline())

    assert first_record["patient"] == "GENIE_P001"
    assert first_record["sample"] == "S001"
    assert first_record["gene"] == "TP53"
    assert first_record["center"] == "MSK"
    assert first_record["build"] == "GRCh38"
    assert first_record["chromosome"] == "17"
    assert first_record["start"] == "7673803"
    assert first_record["end"] == "7673803"
    assert first_record["strand"] == "+"
    assert first_record["exon"] == "8"
    assert first_record["consequence"] == "missense_variant"
    assert first_record["variantClassification"] == "Missense_Mutation"
    assert first_record["ref"] == "C"
    assert first_record["alt1"] == "T"
    assert first_record["alt2"] == "T"
    assert first_record["variantType"] == "SNP"
    assert first_record["hgvsc"] == "c.817C>T"
    assert first_record["hgvsp"] == "p.Arg273Cys"
    assert first_record["protpos"] == 273
    assert first_record["hgvspCodon"] is None
    assert first_record["oncotreeCode"] == "LUAD"
    assert first_record["sampleType"] == "Primary"
    assert first_record["assayId"] == "MSK-IMPACT341"
    assert first_record["cancerType"] == "Lung Cancer"
    assert first_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"

    assert second_record["patient"] == "GENIE_P001"
    assert second_record["sample"] == "S001"
    assert second_record["gene"] == "RB1"
    assert second_record["center"] == "MSK"
    assert second_record["build"] == "GRCh38"
    assert second_record["chromosome"] == "13"
    assert second_record["start"] == "49045722"
    assert second_record["end"] == "49045722"
    assert second_record["strand"] == "+"
    assert second_record["exon"] == "10"
    assert second_record["consequence"] == "stop_gained"
    assert second_record["variantClassification"] == "Nonsense_Mutation"
    assert second_record["ref"] == "C"
    assert second_record["alt1"] == "T"
    assert second_record["alt2"] == "T"
    assert second_record["variantType"] == "SNP"
    assert second_record["hgvsc"] == "c.958C>T"
    assert second_record["hgvsp"] == "p.Arg320*"
    assert second_record["protpos"] == 320
    assert second_record["hgvspCodon"] == 320
    assert second_record["oncotreeCode"] == "LUAD"
    assert second_record["sampleType"] == "Primary"
    assert second_record["assayId"] == "MSK-IMPACT341"
    assert second_record["cancerType"] == "Lung Cancer"
    assert second_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"

    assert third_record["patient"] == "GENIE_P001"
    assert third_record["sample"] == "S001"
    assert third_record["gene"] == "APC"
    assert third_record["center"] == "MSK"
    assert third_record["build"] == "GRCh38"
    assert third_record["chromosome"] == "5"
    assert third_record["start"] == "112175951"
    assert third_record["end"] == "112175951"
    assert third_record["strand"] == "+"
    assert third_record["exon"] == "16"
    assert third_record["consequence"] == "stop_gained"
    assert third_record["variantClassification"] == "Nonsense_Mutation"
    assert third_record["ref"] == "C"
    assert third_record["alt1"] == "T"
    assert third_record["alt2"] == "T"
    assert third_record["variantType"] == "SNP"
    assert third_record["hgvsc"] == "c.3927C>A"
    assert third_record["hgvsp"] == "p.Tyr1309_Tyr1310delins*"
    assert third_record["protpos"] == 1309
    assert third_record["hgvspCodon"] == 1309
    assert third_record["oncotreeCode"] == "LUAD"
    assert third_record["sampleType"] == "Primary"
    assert third_record["assayId"] == "MSK-IMPACT341"
    assert third_record["cancerType"] == "Lung Cancer"
    assert third_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"

    assert fourth_record["patient"] == "GENIE_P001"
    assert fourth_record["sample"] == "S001"
    assert fourth_record["gene"] == "BRCA2"
    assert fourth_record["center"] == "MSK"
    assert fourth_record["build"] == "GRCh38"
    assert fourth_record["chromosome"] == "13"
    assert fourth_record["start"] == "32340300"
    assert fourth_record["end"] == "32340300"
    assert fourth_record["strand"] == "+"
    assert fourth_record["exon"] == "11"
    assert fourth_record["consequence"] == "frameshift_variant"
    assert fourth_record["variantClassification"] == "Frame_Shift_Del"
    assert fourth_record["ref"] == "A"
    assert fourth_record["alt1"] == "-"
    assert fourth_record["alt2"] == "-"
    assert fourth_record["variantType"] == "DEL"
    assert fourth_record["hgvsc"] == "c.5946delT"
    assert fourth_record["hgvsp"] == "p.Ser1982Argfs"
    assert fourth_record["protpos"] == 1982
    assert fourth_record["hgvspCodon"] == 1982
    assert fourth_record["oncotreeCode"] == "LUAD"
    assert fourth_record["sampleType"] == "Primary"
    assert fourth_record["assayId"] == "MSK-IMPACT341"
    assert fourth_record["cancerType"] == "Lung Cancer"
    assert fourth_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"

    assert fifth_record["patient"] == "GENIE_P001"
    assert fifth_record["sample"] == "S001"
    assert fifth_record["gene"] == "PTEN"
    assert fifth_record["center"] == "MSK"
    assert fifth_record["build"] == "GRCh38"
    assert fifth_record["chromosome"] == "10"
    assert fifth_record["start"] == "87863119"
    assert fifth_record["end"] == "87863119"
    assert fifth_record["strand"] == "+"
    assert fifth_record["exon"] == "7"
    assert fifth_record["consequence"] == "frameshift_variant"
    assert fifth_record["variantClassification"] == "Frame_Shift_Ins"
    assert fifth_record["ref"] == "-"
    assert fifth_record["alt1"] == "A"
    assert fifth_record["alt2"] == "A"
    assert fifth_record["variantType"] == "INS"
    assert fifth_record["hgvsc"] == "c.800dupA"
    assert fifth_record["hgvsp"] == "p.Lys267Argfs*9"
    assert fifth_record["protpos"] == 267
    assert fifth_record["hgvspCodon"] == 267
    assert fifth_record["oncotreeCode"] == "LUAD"
    assert fifth_record["sampleType"] == "Primary"
    assert fifth_record["assayId"] == "MSK-IMPACT341"
    assert fifth_record["cancerType"] == "Lung Cancer"
    assert fifth_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"
