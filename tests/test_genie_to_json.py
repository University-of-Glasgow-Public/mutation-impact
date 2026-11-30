import json
from pathlib import Path

import pytest

from mutation_impact.services.genie_to_json import read_genie_data_file


@pytest.mark.asyncio
async def test_read_clinical_sample_file(tmp_path):
    input_file = Path(__file__).parent / "test_data" / "data_clinical_sample.txt"

    output_file = Path(__file__).parent / "test_data" / "clinical_sample.json"

    await read_genie_data_file(
        input_file,
        output_file,
        "clinical_sample",
    )

    with open(output_file, "r") as file:
        data = json.load(file)

    print(data)

    # with output_file.open() as f:
    #   record = json.loads(f.readline())

    # assert record["patient"] == "P001"
    # assert record["sample"] == "S001"
    # assert record["age"] == "67"
