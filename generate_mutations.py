# generate_mutations.py

import asyncio
import sys
from pathlib import Path

from mutation_impact.services.genie_to_json import (
    process_mutations_extended,
)


async def generate_mutations(input_file: str = None, output_file: str = None) -> None:
    """
    Generate mutations JSONL file from GENIE mutations file.
    This is step 3 of the GENIE data processing pipeline.
    Step4 is to upload the generated mutations JSONL file to the database using compass.
    N.B the output file name should be the GENIE version, e.g. genie_v_18_0.jsonl
    as this is used to determine the version of the data in the database.
    Args:
        input_file (str): Path to the input GENIE data_mutations_extended.txt file.
        output_file (str): Path to the output JSONL file.
    """
    if input_file is None:
        input_file = (
            Path(__file__).parent
            / "tests"
            / "test_data"
            / "data_mutations_extended.txt"
        )

    if output_file is None:
        output_file = (
            Path(__file__).parent / "tests" / "test_data" / "genie_v_18_0.jsonl"
        )

    await process_mutations_extended(
        input_file,
        output_file,
    )


if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    asyncio.run(generate_mutations(input_file, output_file))
