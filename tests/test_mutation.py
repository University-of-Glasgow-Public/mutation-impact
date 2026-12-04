import pytest

from mutation_impact.domain.mutation import Mutation


def test_get_lower_and_upper_values_from_hgvs_for_inframe_deletion():
    # Range values
    assert Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
        "p.Glu746_Ala750del"
    ) == (746, 750)

    assert Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
        "c.2235_2249del"
    ) == (2235, 2249)

    # Single values
    assert Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
        "p.L747del"
    ) == (747, 747)

    assert Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
        "c.2240del"
    ) == (2240, 2240)

    # Invalid values
    with pytest.raises(ValueError):
        Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(
            "p.GluAlaDel"
        )

    with pytest.raises(ValueError):
        Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion("")

    with pytest.raises(TypeError):
        Mutation._get_lower_and_upper_values_from_hgvs_for_inframe_deletion(None)


def test_inframe_deletion_matches_or_is_smaller():
    # Exact protein HGVS match
    mutation = Mutation.model_construct(hgvsp="p.Glu746_Ala750del")
    assert mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala750del")

    # Exact coding HGVS match
    mutation = Mutation.model_construct(hgvsc="c.2235_2249del")
    assert mutation.inframe_deletion_matches_or_is_smaller("c.2235_" "2249del")

    # Smaller deletion is contained within assessment region
    mutation = Mutation.model_construct(hgvsp="p.Leu747_Thr751del")
    assert mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala752del")

    mutation = Mutation.model_construct(hgvsc="c.2238_2246del")
    assert mutation.inframe_deletion_matches_or_is_smaller("c.2235_2249del")

    # Single position deletion within region
    mutation = Mutation.model_construct(hgvsp="p.L747del")
    assert mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala750del")

    # Single position deletion outside region
    mutation = Mutation.model_construct(hgvsp="p.L755del")
    assert not mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala750del")

    # Deletion extends outside assessment region
    mutation = Mutation.model_construct(hgvsp="p.Glu745_Ala750del")
    assert not mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala752del")

    # Same range but different HGVS (e.g. delins)
    mutation = Mutation.model_construct(hgvsp="p.Glu746_Ala750delinsVal")
    assert not mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala750del")

    # Missing HGVS values
    mutation = Mutation.model_construct(hgvsp=None)
    assert not mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala750del")

    mutation = Mutation.model_construct(hgvsc=None)
    assert not mutation.inframe_deletion_matches_or_is_smaller("c.2235_2249del")

    # Invalid assessment HGVS
    mutation = Mutation.model_construct(hgvsp="p.Glu746_Ala750del")
    assert not mutation.inframe_deletion_matches_or_is_smaller("p.invalid")

    # Invalid mutation HGVS
    mutation = Mutation.model_construct(hgvsp="p.invalid")
    assert not mutation.inframe_deletion_matches_or_is_smaller("p.Glu746_Ala750del")
