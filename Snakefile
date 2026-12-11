# Snakefile

GENIE_VERSION = "v20.0"

DATA_DIR = "/Users/paul.grimwood/genie_data/data"
OUTPUT_DIR = "/Users/paul.grimwood/genie_data/output"
LOG_DIR = "/Users/paul.grimwood/genie_data/logs"

rule all:
    input:
        f"{OUTPUT_DIR}/clinicals_imported.flag",
        f"{LOG_DIR}/deduplication.log",
        f"{OUTPUT_DIR}/mutations_imported.flag"


rule generate_clinicals:
    input:
        f"{DATA_DIR}/data_clinical_sample.txt"
    output:
        f"{OUTPUT_DIR}/clinicals.jsonl"
    params:
        log=f"{LOG_DIR}/clinicals.log"
    shell:
        """
        python -m generate_clinicals \
            {input} \
            {output} \
            {params.log}
        """


rule import_clinicals:
    input:
        f"{OUTPUT_DIR}/clinicals.jsonl"
    output:
        touch(f"{OUTPUT_DIR}/clinicals_imported.flag")
    shell:
        """
        mongoimport \
            --db genie \
            --collection clinicals \
            --file {input}
        """


rule deduplicate_clinicals:
    input:
        f"{OUTPUT_DIR}/clinicals_imported.flag"
    output:
        f"{LOG_DIR}/deduplication.log"
    shell:
        """
        python -m update_clinicals_dedup \
            {output}
        """


rule generate_mutations:
    input:
        log=f"{LOG_DIR}/deduplication.log",
        data=f"{DATA_DIR}/data_mutations_extended.txt"
    output:
        f"{OUTPUT_DIR}/{GENIE_VERSION}.jsonl"
    params:
        log=f"{LOG_DIR}/mutations.log"
    shell:
        """
        python -m generate_mutations \
            {input.data} \
            {output} \
            {params.log}
        """


rule import_mutations:
    input:
        f"{OUTPUT_DIR}/{GENIE_VERSION}.jsonl"
    output:
        touch(f"{OUTPUT_DIR}/mutations_imported.flag")
    shell:
        """
        mongoimport \
            --db genie \
            --collection mutations \
            --file {input}
        """
