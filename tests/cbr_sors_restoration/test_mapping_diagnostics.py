"""Mapping input refusals have canonical codes and finite evidence."""
import pandas as pd
import pytest

from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.domains.russia.cbr.errors.sors.crosswalk import DEFINITIONS
from stratbox.domains.russia.cbr.calculations.sors.crosswalk import mapping
from stratbox.shared.errors import StratboxError, standard_error_catalog


CATALOG = standard_error_catalog().with_definitions(DEFINITIONS)


@pytest.mark.parametrize('selection,code', [
    ('05-01', 'sors.crosswalk_class_range_invalid'),
    ('99', 'sors.crosswalk_class_unknown'),
    ('', 'sors.crosswalk_class_selection_empty'),
])
def test_class_selection_errors_are_admitted_with_their_original_context(selection, code):
    with pytest.raises(StratboxError) as failure:
        mapping._expand_codes(selection, {'01', '02'})
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == code
    assert occurrence.omitted_context_fields == 0
    assert CATALOG[code].validate_context(failure.value.context) == occurrence.context


def test_unknown_atom_membership_reports_a_count_without_raw_rows(monkeypatch):
    monkeypatch.setattr(mapping, '_read_csv', lambda name: pd.DataFrame({
        'node_code': ['node'], 'atom_code': ['unadmitted']}))
    monkeypatch.setattr(mapping, 'read_legacy_atoms', lambda: pd.DataFrame({'atom_code': ['known']}))
    with pytest.raises(StratboxError) as failure:
        mapping.read_legacy_membership()
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == 'sors.crosswalk_atom_unknown'
    assert occurrence.context == {'relation': 'membership', 'unknown_count': 1}
    assert occurrence.omitted_context_fields == 0


def test_duplicate_membership_retains_exact_failure_count(monkeypatch):
    monkeypatch.setattr(mapping, '_read_csv', lambda name: pd.DataFrame({
        'node_code': ['node', 'node'], 'atom_code': ['atom', 'atom']}))
    with pytest.raises(StratboxError) as failure:
        mapping.read_legacy_membership()
    occurrence = normalize_exception(failure.value, catalog=CATALOG)[-1]
    assert occurrence.code == 'sors.crosswalk_memberships_duplicate'
    assert occurrence.context == {'duplicate_count': 2}
    assert occurrence.omitted_context_fields == 0
