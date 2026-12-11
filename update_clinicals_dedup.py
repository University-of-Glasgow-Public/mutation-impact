# generate_mutations_dedup.py

import asyncio
import sys
from pathlib import Path

from mutation_impact.services.process_duplicates import (
    process_clinicals,
)


async def update_clinical_dedup(log_file: str = None) -> None:
    """
    Generate deduplicated mutations JSONL file from GENIE mutations file.
    This is step 3 of the GENIE data processing pipeline.
    Args:
        output_file (str): Path to the output JSONL file.
        log_file (str): Path to the log file.
    """
    if log_file is None:
        log_file = Path(__file__).parent / "tests" / "test_data" / "genie_v_20_0.log"

    await process_clinicals(log_file)


if __name__ == "__main__":

    log_file = sys.argv[1] if len(sys.argv) > 1 else None

    asyncio.run(update_clinical_dedup(log_file))
