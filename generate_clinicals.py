# generate_clinicals.py

from pathlib import Path

from mutation_impact.services.genie_to_json import (
    process_clinical_sample,
)


def generate_clinicals():

    input_file = (
        Path(__file__).parent / "tests" / "test_data" / "data_clinical_sample.txt"
    )

    output_file = (
        Path(__file__).parent / "tests" / "test_data" / "clinical_sample.jsonl"
    )

    process_clinical_sample(
        input_file,
        output_file,
    )


if __name__ == "__main__":
    generate_clinicals()
