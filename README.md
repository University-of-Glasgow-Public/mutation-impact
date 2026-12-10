Python code to process GENIE data and create a mutations database in MongoDB.
Pipeline:
1. Request access and download data_clinical_sample.txt and data_mutations_extended.txt.
2. Run generate_clinicals.py {path to data_clinical_sample.txt} {path to clinicals.jsonl} {path to clinicals.log}.
3. Create a clinicals collection in MongoDB and import output file clinicals.jsonl into the new collection.
4. Create an index on sample and run generate_clinicals_dedup.py {path to clinicals_dedup.jsonl} {path to deduplication.log}.
5. Rename the clinicals collection to clinicals_orig (or delete all documents).
6. If you renamed the collection recreate the clinicals collection in MongoD and then import the deduplicated output file clinicals_dedup.jsonl into the new or emptied clinicals collection.
7. Run generate_mutations.py {path to data_mutations_extended.txt} {path to {genie_version}.jsonl} {path to mutations.log}.
8. Create a mutations collection in MongoDB and import mutations output file {genie_version}.jsonl into mutations collection in Mongodb.
9. Create an index on searchable attributes: gene, hgvsc, hgvsp, protpos, variant_classification and consequence.

N.b.
1. The mutations output must be named after the Genie version as this is used to annotate each record with the version.
2. Deduplication is not perfect but a best approximation to ensure one sample per patient, and is based on a hard-coded prioritisation that rates sample types in this order: "Primary", "Not Applicable or Heme", "Metastasis", "Unspecified", "Not Collected", and generally rates most recent samples highest (unless an earlier sample has a known oncotree code and the later sample's code is "UNKNOWN") with most recent generally based on age in days and where not know sequencing year.
3. For version 20.0 there should be 285,091 documents in the clinicals_orig, 239,294 records in clinicals and 2,813,332 documents in mutations.
