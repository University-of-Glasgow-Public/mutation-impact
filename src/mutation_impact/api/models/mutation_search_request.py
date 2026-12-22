# api/models/mutation_search_request.py

from pydantic import BaseModel


class MutationSearchRequest(BaseModel):
    """
    Represents a request to search for mutations based on various criteria.
    Gene is always required but other fields are optional, but typically
    either hgvsc or protpos and either variant_classifications
    or variant_consequences should be provided to narrow down the search.
    Attributes:
        gene (str): The gene name to search for. * REQUIRED
        hgvsc (str | None): The HGVS cDNA notation of the mutation.
        protpos (int | None): The protein position of the mutation.
        variant_classifications (list[str] | None): A list of variant classifications
        to filter by.
        variant_consequences (list[str] | None): A list of variant consequences to
        filter by.
        oncotree_code:the oncotree disease code.
        skip (int): The number of records to skip in the result set. Default is 0.
        limit (int): The maximum number of records to return.
    """

    gene: str
    hgvs: str | None = None
    protpos: int | None = None
    variant_classifications: list[str] | None = None
    consequence: str | None = None
    oncotree_code: str | None = None
    skip: int = 0
    limit: int = 50000  #
