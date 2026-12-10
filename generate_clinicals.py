# generate_clinicals.py

import sys
from pathlib import Path

from mutation_impact.services.genie_to_json import (
    process_clinical_sample,
)


def generate_clinicals(
    input_file: str = None, output_file: str = None, log_file: str = None
) -> None:
    """
    Generate clinical sample JSONL file from GENIE clinical sample file.
    This is step 1 of the GENIE data processing pipeline.
    Step 2 is to upload the generated JSONL file to the database using compass.
    Step 3 is to run the generate_mutations.py script to generate mutations JSONL.
    Step4 is to upload the generated mutations JSONL file to the database using compass.
    Args:
        input_file (str): Path to the input GENIE data_clinical_sample.txt file.
        output_file (str): Path to the output JSONL file.
        log_file (str): Path to the log file.
    """
    if input_file is None:
        input_file = (
            Path(__file__).parent / "tests" / "test_data" / "data_clinical_sample.txt"
        )

    if output_file is None:
        output_file = (
            Path(__file__).parent / "tests" / "test_data" / "clinical_sample.jsonl"
        )

    if log_file is None:
        log_file = Path(__file__).parent / "tests" / "test_data" / "clinical_sample.log"

    process_clinical_sample(
        input_file,
        output_file,
        log_file,
    )


if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    log_file = sys.argv[3] if len(sys.argv) > 3 else None
    generate_clinicals(input_file, output_file, log_file)
