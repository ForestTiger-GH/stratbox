"""Lossless neutral values, explicit origins and certified property scopes."""
from dataclasses import replace
from datetime import date
from decimal import Decimal
import json

import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.models import DerivedDataset, IntegratedDataset, SourceDataset, dataset_kind
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalCoverage, StatisticalTable
from stratbox.shared.data.harmonisation.proof import PropertyReceipt
from stratbox.shared.errors import StratboxValueError, standard_error_catalog


def native():
    row = {'area': '001', 'period': date(2026, 9, 30), 'unit': 'money', 'scale': 10**6,
           'raw_token': '1,250.500', 'value': Decimal('1250.500'), 'value_status': 'reported',
           'evidence_ref': 'sheet-a/4/2', 'header': {'levels': ['amount', 'current']}}
    coverage = StatisticalCoverage('part-a', ('001',), ('001',), controls=('nonnegative',))
    table = StatisticalTable('native', 'sample.a', '2026-09', 'r1', 'a', (row,), ('area', 'period'),
                             coverage, origin='observed', method='extract.v1', definition='stock')
    row['header']['levels'].clear()
    assert table.rows[0]['header']['levels'] == ('amount', 'current')
    return table


def replay(value):
    tree = json.loads(json.dumps(canonical_tree(value)))
    restored = restore_tree(tree)
    assert type(restored) is type(value)
    assert restored == value
    assert fingerprint(restored) == fingerprint(value)
    return restored


def test_native_and_derived_survive_a_portable_round_trip_without_inherited_authority():
    source = replay(native())
    with pytest.raises(TypeError):
        source.rows[0]['value'] = 1
    assert source.rows[0]['value'].as_tuple() == Decimal('1250.500').as_tuple()
    calculated = replace(source, kind='derived', parents=(source.identity,), origin='calculated',
                         method='change.v1', definition='change', rows=({
                             **source.rows[0], 'value_status': 'derived', 'value': Decimal('2.50')},))
    assert dataset_kind(replay(calculated)) == 'derived'
    assert dataset_kind(source) == 'native'
    assert not isinstance(source, SourceDataset)
    assert dataset_kind(DerivedDataset('sample', ())) == 'derived'
    assert dataset_kind(IntegratedDataset('sample', ())) == 'integrated'

    class Alias(SourceDataset):
        pass

    assert dataset_kind(Alias('sample', ())) is None
    with pytest.raises(StratboxValueError, match='kind_mismatch'):
        replace(calculated, parents=())
    with pytest.raises(StratboxValueError, match='kind_mismatch'):
        replace(calculated, kind='native', parents=())


def test_receipts_bind_to_exact_columns_inputs_and_prerequisite_order():
    source = native()
    dates = (date(2026, 10, 1),)
    receipt = PropertyReceipt(source.identity, 'part-a', 'aligned_date', 'calendar.v1',
                              source.definition, source.coverage.identity, fingerprint(dates))
    enriched = replace(source, kind='enriched', native_identity=source.identity, receipts=(receipt,),
                       additions={'aligned_date': dates})
    assert replay(enriched).rows == source.rows
    comparable = replace(receipt, property_id='comparable', method_digest='purpose.v1',
                         output_identity=fingerprint((True,)), prerequisites={'aligned_date': receipt.identity})
    aligned = replace(enriched, kind='aligned', receipts=(receipt, comparable),
                      additions={**enriched.additions, 'comparable': (True,)})
    assert replay(aligned).properties == ('aligned_date', 'comparable')
    for change in ({'edition': 'r2'}, {'additions': {'aligned_date': (date(2026, 10, 2),)}},
                   {'receipts': (comparable, receipt)}, {'receipts': (receipt, receipt)}):
        with pytest.raises(StratboxValueError, match='receipt_mismatch'):
            replace(aligned, **change)
    with pytest.raises(StratboxValueError, match='native_basis_required'):
        replace(enriched, native_identity='')


def test_scope_denominator_controls_and_missingness_remain_explicit():
    scope = StatisticalCoverage('open', observed=('one',), pending_controls=('sum',))
    assert not scope.complete and not scope.supports(('one',), use='source', controls=('sum',))
    selected = replay(StatisticalCoverage('closed', ('one', 'two'), ('one',), withheld=('two',),
                                         controls=('sum',), excluded=('three',)))
    assert not selected.complete and selected.supports(('one',), use='source', controls=('sum',))
    assert not selected.supports(('one',), use='comparison')
    with pytest.raises(StratboxValueError, match='coverage_conflict'):
        replace(selected, disputed=('one',))
    with pytest.raises(StratboxValueError, match='coverage_conflict'):
        replace(selected, expected=('one',))
    table = native()
    for change in ({'scale': 0}, {'scale': 1.0}, {'value': Decimal('NaN')},
                   {'value': 1.1}, {'value': True}, {'value_status': 'withheld'}):
        with pytest.raises(StratboxValueError) as exc:
            replace(table, rows=({**table.rows[0], **change},))
        assert exc.value.code in standard_error_catalog()
    with pytest.raises(StratboxValueError, match='duplicate_coordinate'):
        replace(table, rows=table.rows * 2)


def test_profile_requires_a_reconstructible_key_and_explicit_kind():
    profile = replay(RecordProfile('sample', 'native', 's1', ('area', 'value'), ('area',), ('amount',),
                                   'companion', ('date',), 'table', 'table', 'projection', ('source',)))
    assert profile.identity != replace(profile, kind='derived').identity
    with pytest.raises(StratboxValueError, match='profile_invalid'):
        replace(profile, key=('absent',))
