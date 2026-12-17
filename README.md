Python code to process GENIE data and create a mutations database in MongoDB.

Precursor:

1. Request access and download data_clinical_sample.txt and data_mutations_extended.txt.
2. Create local folders for data for above 2 files, and for pipeline outputs and log files and change values in the config.yaml file

Pipeline encapsulated within Snakefile:
1. Run generate_clinicals.py {path to data_clinical_sample.txt} {path to clinicals.jsonl} {path to clinicals.log}.
2. Create a clinicals collection in MongoDB and import output file clinicals.jsonl into the new collection.
3. Create an index on sample and run generate_clinicals_dedup.py {path to deduplication.log} to flag 'best' sample per patient (see point 2 below for further details).
4. Run generate_mutations.py {path to data_mutations_extended.txt} {path to {genie_version}.jsonl} {path to mutations.log}.
5. Create a mutations collection in MongoDB and import mutations output file {genie_version}.jsonl into mutations collection in Mongodb.
6. Create an index on searchable attributes: gene, hgvsc, hgvsp, protpos, variant_classification and consequence.

Run the pipeline from start to finish with uv run snakemake --cores 1 {path to mutations_imported.flag}

N.b.
1. The mutations output must be named after the Genie version as this is used to annotate each record with the version. This is handled in {GENIE_VERSION} in the Snakemake file.
2. Deduplication is a flagging process using the selected_for_prevalence flag in the Clinical class. There should be only one sample per patient where this flag is set to true.
It not a perfect process but a best approximation to ensure one sample per patient, and is based on a hard-coded prioritisation that ranks sample types in this order: "Primary", "Not Applicable or Heme", "Metastasis", "Unspecified", "Not Collected", and generally rates most recent samples highest (unless an earlier sample has a known oncotree code and the later sample's code is "UNKNOWN") with most recent generally based on age in days and where not known then on sequencing year. If sample types and age or seq year are equal and all have a known oncotree code then (generally then only differing in assay id) the first one found is selected.
3. For version 20.0 there should be 285,091 clinical documents with sample class "Tumor" (4778 ctDNA samples excluded) in the clinicals collection, 239,294 records in clinicals with selected_for_prevalence = true and 2,814,020 documents in mutations (only mutations for samples with matching sample id entries in clinicals that have selected_for_prevalence = True are included).
4. For version 20.0 not all clinical records in data_clinical_sample.txt have an age value. 4078 patients do not have an age in years or days. Where values are either "witheld" (n = 10) or "unknown" (n = 1459) these are set to -1. Similarly where age is "<18" the value is set to be -1 (n = 73). Where age is ">89" the value is set to be 90 (n = 2543).
5. **** It is CRITICAL that you are using the sme transcript as used in GENIE ****

Calculation of prevalence

Missense Variants
SVIG-UK O4 guidance: "Enrichment for missense variants, as per Froyen et al., (2019), should be based on the number of entries for the same amino acid change as the variant under investigation, regardless of the underlying nucleotide change. For example, database entries for p.Val12Leu can be counted and combined regardless of whether this amino acid substitution was the result of c.34G>C or c.34G>T." For a coding change of interest, the resulting protein change should be searched for among missense variants. For missense variants, all variants with the same protein change are included, regardless of underlying nucleotide change, as per SVIG-UK O4 guidance. E.g., in the gene KIT, codon 559 is encoded GTT at positions 1675-1677. Both c.1676T>G and c.1676_1677delinsGC variants produce the change p.V559G, so would be included in each other’s searches.

In-frame Deletion-Insertion Variants
SVIG-UK O4 guidance: "For insertion variants, only those that exactly match the variant under assessment (VUA) should be counted i.e. variants resulting in insertion of alternative amino acids at the same posi on cannot be
counted. For deltions, only those that exactly match the VUA or are smaller than and within the deleted region of the VUA should be counted." Following SVIG-UK O4 guidance, for inframe insertion and deletion-insertion variants only variants that match exactly to the variant of interest are included, whilst for inframe deletion variants inframe deletions matching or contained within the deleted area of interest are included. Inframe deletions are defined by the consequence "inframe_deletion" and not by the wider grouping of variant_classification "In_Frame_Del". Thsi distinction is not relevant to other inframe variants as the search terms are just gene and HGVSc. In all cases, the HGVSc genomic change value should be used to search and select results.

Nonsense and Frameshift-truncating Variants
SVIG-UK O4 guidance: "Caution is required for case counting downstream frameshift/nonsense variants that exert their eﬀect via an alterntive mechanism of action, for example where a LOF or GOF mechanism is dependent upon
the variant location within the gene. When case counting, exclusion of variants which do not match the disease mechanism of the variant under investigation should be considered. Caution should be applied when using O4 for variants that create a STOP in the first 100 bp of the first exon. These are likely to evade nonsense mediated decay (NMD), as re-initiation of translation may occur 3’ of the STOP using an alternative start codon resulting in a functional (or semi-functional) protein. "  Following SVIG-UK O4 guidance, results are included if they caused a stop codon, and the variant began at the same position or further downstream than the variant under consideration. This is achieved by filtering for truncating variants only (Nonsense, Frameshift-Deletion-truncating, Frameshift-Insertion-truncating), and then by including only variants with a first mutated codon at the target position or higher. This method does exclude some potentially valid results (such as variants that start upstream of the variant under consideration but still produce the same or downstream stop codon). No consideration is given for matching mechanisms of action.

Splice variant case counting
SVIG-UK O4 guidance: "For splice variants it is important to note that the impact on splicing is determined by the nucleotde sequence and therefore enrichment for splicing variants must be based upon the exact nucleotide change. Do not apply for diﬀerent nucleotide change aﬀecting the same position even if predicted to have similar impact." Selection should therefore be performed using gene and HGVSc.
