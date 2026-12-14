# Snakefile

GENIE_VERSION = "v20.0"


configfile: "config.yaml"

rule all:
    input:
        f"{config['OUTPUT_DIR']}/clinicals_imported.flag",
        f"{config['LOG_DIR']}/deduplication.log",
        f"{config['OUTPUT_DIR']}/mutations_imported.flag"


rule generate_clinicals:
    input:
        f"{config['DATA_DIR']}/data_clinical_sample.txt"
    output:
        f"{config['OUTPUT_DIR']}/clinicals.jsonl"
    params:
        log=f"{config['LOG_DIR']}/clinicals.log"
    shell:
        """
        python -m generate_clinicals \
            {input} \
            {output} \
            {params.log}
        """


rule import_clinicals:
    input:
        f"{config['OUTPUT_DIR']}/clinicals.jsonl"
    output:
        touch(f"{config['OUTPUT_DIR']}/clinicals_imported.flag")
    shell:
        """
        mongoimport \
            --db genie \
            --collection clinicals \
            --file {input}
        """


rule deduplicate_clinicals:
    input:
        f"{config['OUTPUT_DIR']}/clinicals_imported.flag"
    output:
        f"{config['LOG_DIR']}/deduplication.log"
    shell:
        """
        python -m update_clinicals_dedup \
            {output}
        """


rule generate_mutations:
    input:
        log=f"{config['LOG_DIR']}/deduplication.log",
        data=f"{config['DATA_DIR']}/data_mutations_extended.txt"
    output:
        f"{config['OUTPUT_DIR']}/{GENIE_VERSION}.jsonl"
    params:
        log=f"{config['LOG_DIR']}/mutations.log"
    shell:
        """
        python -m generate_mutations \
            {input.data} \
            {output} \
            {params.log}
        """


rule import_mutations:
    input:
        f"{config['OUTPUT_DIR']}/{GENIE_VERSION}.jsonl"
    output:
        touch(f"{config['OUTPUT_DIR']}/mutations_imported.flag")
    shell:
        """
        mongoimport \
            --db genie \
            --collection mutations \
            --file {input}
        """
