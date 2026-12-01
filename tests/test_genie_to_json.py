import json
from pathlib import Path

import pytest

from mutation_impact.services.genie_to_json import (
    process_clinical_sample,
    process_mutations_extended,
)


def test_process_clinical_sample(tmp_path):
    input_file = Path(__file__).parent / "test_data" / "data_clinical_sample.txt"

    output_file = Path(__file__).parent / "test_data" / "clinical_sample.jsonl"

    process_clinical_sample(
        input_file,
        output_file,
    )

    with open(output_file) as f:
        first_record = json.loads(f.readline())
        second_record = json.loads(f.readline())
        third_record = json.loads(f.readline())
        fourth_record = json.loads(f.readline())
        fith_record = json.loads(f.readline())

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

    assert fith_record["patient"] == "GENIE_P005"
    assert fith_record["sample"] == "S005"
    assert fith_record["oncotreeCode"] == "PAAD"
    assert fith_record["sampleType"] == "Primary"
    assert fith_record["assayId"] == "MSK-IMPACT505"
    assert fith_record["cancerType"] == "Pancreatic Cancer"
    assert fith_record["cancerTypeDetailed"] == "Pancreatic Ductal Adenocarcinoma"


@pytest.mark.asyncio
async def test_process_mutations_extended(tmp_path):
    input_file = Path(__file__).parent / "test_data" / "data_mutations_extended.txt"

    output_file = Path(__file__).parent / "test_data" / "geniev18_0.jsonl"

    await process_mutations_extended(
        input_file,
        output_file,
    )

    with open(output_file) as f:
        first_record = json.loads(f.readline())

    assert first_record["patient"] == "GENIE_P001"
    assert first_record["sample"] == "S001"
    assert first_record["oncotreeCode"] == "LUAD"
    assert first_record["sampleType"] == "Primary"
    assert first_record["assayId"] == "MSK-IMPACT341"
    assert first_record["cancerType"] == "Lung Cancer"
    assert first_record["cancerTypeDetailed"] == "Lung Adenocarcinoma"
