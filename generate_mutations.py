# generate_mutations.py

import asyncio
from pathlib import Path

from mutation_impact.services.genie_to_json import (
    process_mutations_extended,
)


async def generate_mutations():

    input_file = (
        Path(__file__).parent / "tests" / "test_data" / "data_mutations_extended.txt"
    )

    output_file = Path(__file__).parent / "tests" / "test_data" / "genie_v_18_0.jsonl"

    await process_mutations_extended(
        input_file,
        output_file,
    )


asyncio.run(generate_mutations())
