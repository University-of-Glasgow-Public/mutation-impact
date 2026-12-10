# tests/integration/test_search_mutations.py

from fastapi.testclient import TestClient

from mutation_impact.api.main import app


def test_find_kras_missense_variants():

    with TestClient(app) as client:
        response = client.post(
            "/mutations/search",
            json={
                "gene": "KRAS",
                "hgvsc": "c.35G>A",
                "variant_classifications": [
                    "Missense_Mutation",
                ],
            },
        )

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 12266

        for result in results:
            assert result["gene"] == "KRAS"
            assert result["protpos"] == 12
            assert result["variant_classification"] == "Missense_Mutation"
            assert result["consequence"] == "missense_variant"
            assert result["hgvsc"] == "c.35G>A"
            assert result["hgvsp"] == "p.G12D"
