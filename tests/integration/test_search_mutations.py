# tests/integration/test_search_mutations.py

from fastapi.testclient import TestClient

from mutation_impact.api.main import app


def test_find_brca_nonsense_variants():

    with TestClient(app) as client:
        response = client.post(
            "/mutations/search",
            json={
                "gene": "BRCA1",
                "protpos": 320,
                "variant_classifications": [
                    "Frame_Shift_Del",
                    "Frame_Shift_Ins",
                    "Nonsense_Mutation",
                ],
            },
        )

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 0


def test_find_rb1_nonsense_variants():

    with TestClient(app) as client:
        response = client.post(
            "/mutations/search",
            json={
                "gene": "RB1",
                "protpos": 320,
                "variant_classifications": [
                    "Frame_Shift_Del",
                    "Frame_Shift_Ins",
                    "Nonsense_Mutation",
                ],
            },
        )

        assert response.status_code == 200

        results = response.json()
        print(results[0])

        assert len(results) == 1

        for result in results:
            assert result["gene"] == "RB1"
            assert result["protpos"] == 320
            assert result["variant_classification"] == "Nonsense_Mutation"
            assert result["consequence"] == "stop_gained"
            assert result["hgvsc"] == "c.958C>T"
            assert result["hgvsp"] == "p.Arg320*"


def test_find_no_rb1_nonsense_variants():

    with TestClient(app) as client:
        response = client.post(
            "/mutations/search",
            json={
                "gene": "RB1",
                "protpos": 319,
                "variant_classifications": [
                    "Frame_Shift_Del",
                    "Frame_Shift_Ins",
                    "Nonsense_Mutation",
                ],
            },
        )

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 0


def test_find_apc_nonsense_variants():

    with TestClient(app) as client:
        response = client.post(
            "/mutations/search",
            json={
                "gene": "APC",
                "protpos": 1309,
                "variant_classifications": [
                    "Frame_Shift_Del",
                    "Frame_Shift_Ins",
                    "Nonsense_Mutation",
                ],
            },
        )

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 1

        for result in results:
            assert result["gene"] == "APC"
            assert result["protpos"] == 1309
            assert result["variant_classification"] == "Nonsense_Mutation"
            assert result["consequence"] == "stop_gained"
            assert result["hgvsc"] == "c.3927C>A"
            assert result["hgvsp"] == "p.Tyr1309_Tyr1310delins*"
