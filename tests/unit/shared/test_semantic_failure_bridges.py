"""Operational refusals retain typed reasons without captured tables or text."""
import builtins
import stat
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.storage.ownership_lock import LockAnchorError, held_anchor
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig, SorsSelectionPolicy
from stratbox.domains.russia.cbr.calculations.sors.inputs.validation import SorsSourceValidationError
from stratbox.domains.russia.cbr.calculations.sors.portfolio import validate_portfolio_scopes
from stratbox.domains.russia.cbr.calculations.sors.publication.ledger import SorsPublicationFactConflict, SorsPublicationLedger
from stratbox.domains.russia.cbr.calculations.sors.strict.interval_closure import SorsIntervalClosureConflictError
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import safe_reference


def occurrence(error):
    result = normalize_exception(error, catalog=catalog_snapshot().errors)[-1]
    assert result.code == error.code
    assert result.omitted_context_fields == 0
    return result


def test_anchor_kind_failure_is_typed_and_remains_an_oserror(tmp_path, monkeypatch):
    path = tmp_path / 'anchor'
    with monkeypatch.context() as patch:
        patch.setattr('stratbox.core.storage.ownership_lock.os.fstat',
            lambda descriptor: SimpleNamespace(st_mode=stat.S_IFDIR))
        with pytest.raises(LockAnchorError) as caught:
            with held_anchor(path):
                pytest.fail('An invalid anchor must not grant ownership')
    assert isinstance(caught.value, OSError)
    assert dict(occurrence(caught.value).context) == {'anchor_ref':safe_reference(str(path))}
    assert caught.value.code == 'storage.lock_anchor_invalid'


def test_replaced_anchor_keeps_its_precise_causal_code(tmp_path, monkeypatch):
    path = tmp_path / 'anchor'
    def replace_anchor(stream):
        path.unlink()
        path.write_bytes(b'replaced')
    monkeypatch.setattr('stratbox.core.storage.ownership_lock.lock_stream', replace_anchor)
    with pytest.raises(OSError) as caught:
        with held_anchor(path):
            pytest.fail('A replaced anchor must not grant ownership')
    assert isinstance(caught.value, StratboxError)
    assert caught.value.code == 'storage.lock_anchor_replaced'
    assert dict(occurrence(caught.value).context) == {'anchor_ref':safe_reference(str(path))}


def test_source_validation_retains_counts_and_check_ids_without_the_table():
    grid = pd.DataFrame({'status':['ERROR','OK','ERROR'],
        'check_id':['arithmetic.total','source.scope','source.identity'],
        'message':['private-row-content','safe','private-other-content']})
    error = SorsSourceValidationError(grid)
    observed = occurrence(error)
    assert dict(observed.context) == {'failed_count':2,'total_checks':3,
        'failed_checks':('arithmetic.total','source.identity')}
    assert not hasattr(error, 'validation_grid')
    assert error.args == ('sors.source_validation_failed',)
    assert 'private-row-content' not in repr(observed)


def test_interval_conflicts_keep_bounded_quantities_without_the_table():
    grid = pd.DataFrame({'quantity_id':[f'quantity.{i}' for i in range(40)],
        'private_values':['secret']*40})
    error = SorsIntervalClosureConflictError(grid)
    context = occurrence(error).context
    assert context['conflict_count'] == 40
    assert context['quantity_refs'] == tuple(f'quantity.{i}' for i in range(16))
    assert not hasattr(error, 'conflicts_grid')
    assert 'secret' not in repr(context)


def test_publication_conflict_establishes_the_actual_quantity_and_values():
    ledger = SorsPublicationLedger()
    quantity = SimpleNamespace(quantity_id='quantity.example')
    args = dict(quantity_row=quantity, evidence_method='SOURCE_PUBLISHED',
        latent_status='BOUNDED', restoration_pass=0)
    ledger._promote(**args, published_value=10)
    with pytest.raises(SorsPublicationFactConflict) as caught:
        ledger._promote(**args, published_value=11)
    assert dict(occurrence(caught.value).context) == {'reason':'published_value',
        'quantity_ref':'quantity.example','expected':10.0,'observed':11.0}


def test_config_limit_and_calendar_refusals_are_specific():
    with pytest.raises(ValueError) as caught:
        SorsSelectionPolicy(max_candidate_buckets=1)
    assert caught.value.code == 'sors.config_candidate_buckets'
    assert dict(occurrence(caught.value).context) == {'setting':'max_candidate_buckets',
        'actual_type':'int','value':1,'boundary':2}
    with pytest.raises(ValueError) as date_error:
        SorsRunConfig('not-a-calendar-date')
    assert date_error.value.code == 'sors.config_as_of_date'
    assert dict(occurrence(date_error.value).context) == {'actual_type':'str'}


def test_mixed_known_and_unknown_portfolios_reach_the_semantic_guard():
    with pytest.raises(ValueError) as caught:
        validate_portfolio_scopes(('CORPORATE_TOTAL','unknown.scope'))
    assert caught.value.code == 'sors.portfolio_scope_unknown'
    assert dict(occurrence(caught.value).context) == {'unknown_count':1,
        'unknown_scopes':('unknown.scope',)}


def test_solver_dependency_has_an_importerror_compatible_typed_reason(monkeypatch):
    from stratbox.domains.russia.cbr.calculations.sors.linear.highs import _load_highs
    original = builtins.__import__
    def import_without_highs(name, *args, **kwargs):
        if name == 'highspy':
            raise ImportError('private-environment-detail')
        return original(name, *args, **kwargs)
    monkeypatch.setattr(builtins, '__import__', import_without_highs)
    with pytest.raises(ImportError) as caught:
        _load_highs()
    assert caught.value.code == 'provider.optional_dependency_missing'
    assert dict(occurrence(caught.value).context) == {'module':'highspy','extra':'sors-restoration'}
    assert caught.value.args == ('provider.optional_dependency_missing',)


def test_ambiguous_bank_office_data_row_has_a_stable_code_and_physical_context():
    from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.parser import (
        CaptureError, extract_records,
    )
    path = Path(__file__).resolve().parents[2] / 'fixtures/universal_core/offices-basic.html'
    html = path.read_text(encoding='utf-8')
    # Merge the first data cell while preserving the admitted header and section.
    html = html.replace('<td>Белгородская область</td>',
        '<td colspan="2">Белгородская область</td>', 1)
    with pytest.raises(CaptureError) as caught:
        extract_records(html)
    assert caught.value.code == 'cbr.service_network.source_data_colspan_ambiguous'
    assert dict(occurrence(caught.value).context) == {'row_index':3,
        'column_count':7, 'spans':(2,1,1,1,1,1,1)}
