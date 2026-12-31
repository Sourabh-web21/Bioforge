"""Prevent false independent evidence and joins between unmatched cultures."""

import pandas as pd
import pytest

from scripts.inspect_m3_alternatives import inspect, join_unique


@pytest.mark.parametrize('left,right', [
    (pd.DataFrame({'culture': ['A', 'A']}), pd.DataFrame({'culture': ['A']})),
    (pd.DataFrame({'culture': ['A']}), pd.DataFrame({'culture': ['A', 'A']})),
    (pd.DataFrame({'culture': ['PCAP']}), pd.DataFrame({'culture': ['FBA']}))])
def test_ambiguous_or_different_cultures_cannot_be_joined(left, right):
    with pytest.raises(ValueError):
        join_unique(left, right, key='culture')


def test_primary_archive_overlap_and_population_separation(tmp_path):
    result = inspect(tmp_path / 'run')
    assert result['PCAP_cultures'] == 30
    assert result['pathway_proteins'] == 9
    assert result['ART_numeric_assays_compared'] == 330
    assert result['ART_all_values_match_within_1e_10'] is True
    assert result['ART_max_absolute_difference'] == 0
    assert result['independent_new_PCAP_validation'] is False
    assert result['FBA_PCAP_populations_disjoint'] is True
    assert result['FBA_records'] == 14
    assert result['downloaded_notebooks_executed'] is False
    with pytest.raises(FileExistsError):
        inspect(tmp_path / 'run')
