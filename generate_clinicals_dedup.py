# generate_mutations_dedup.py

import asyncio
import sys
from pathlib import Path

from mutation_impact.services.remove_duplicates import (
    process_clinicals,
)


async def generate_clinical_dedup(
    output_file: str = None, log_file: str = None
) -> None:
    """
    Generate deduplicated mutations JSONL file from GENIE mutations file.
    This is step 3 of the GENIE data processing pipeline.
    Args:
        output_file (str): Path to the output JSONL file.
        log_file (str): Path to the log file.
    """

    if output_file is None:
        output_file = (
            Path(__file__).parent / "tests" / "test_data" / "genie_v_20_0.jsonl"
        )

    if log_file is None:
        log_file = Path(__file__).parent / "tests" / "test_data" / "genie_v_20_0.log"

    await process_clinicals(output_file, log_file)


if __name__ == "__main__":
    output_file = sys.argv[1] if len(sys.argv) > 1 else None
    log_file = sys.argv[2] if len(sys.argv) > 2 else None

    asyncio.run(generate_clinical_dedup(output_file, log_file))
