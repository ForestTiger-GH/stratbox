"""Cross the declaration, catalog, preparation and machine-projection boundaries."""
from collections import Counter
from dataclasses import replace
from itertools import product
import json

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
from stratbox.actions.catalog.transitions import TransitionIndex, Variant
from stratbox.actions.model import (
    Bounds, Function, GraphBody, InputRef, MethodRef, Need, OperationDefinition, PortContract,
    Position, Produces, Transition,
)
from stratbox.actions.plan import seal_plan
from stratbox.actions.preparation.compilation import prepare
from stratbox.actions.preparation.transitions import choose
from stratbox.actions.preparation.verification import validate_catalog_binding
from stratbox.shared.data.space.positions import MATRIX, Relation
from stratbox.shared.errors import StratboxValueError
from stratbox.sdk.client import StrategyBox


def test_position_matrix_is_complete_and_portable():
    assert set(MATRIX) == set(product(Position, repeat=2))
    assert Counter(MATRIX.values()) == {
        Relation.DIRECT: 14, Relation.COMPOSED: 6, Relation.DISCOVERY: 1,
        Relation.DELIVERY: 5, Relation.FORBIDDEN: 10,
    }
    assert tuple(map(Position, json.loads(json.dumps(list(Position))))) == tuple(Position)
    with pytest.raises(TypeError):
        MATRIX[Position.WIKI, Position.RECORDS] = Relation.DIRECT


def test_standard_declarations_and_analysis_allowlist():
    snapshot = catalog_snapshot()
    operations = snapshot.actions.list(kind='operation')
    added = {'operation.' + name for name in ('inventory.inspect', 'processing.assess',
        'originals.open', 'originals.retain', 'records.encode', 'records.retain', 'product.render', 'observations.standardise')}
    added.update({'operation.marts.macro', 'operation.marts.regional'})
    added.update({'operation.publication.watch', 'operation.publication.collect',
                  'operation.publication.render_readable'})
    added.update({'operation.dbf.convert', 'operation.publication.transcribe',
                  'operation.readables.open', 'operation.readables.retain'})
    assert len({op.id for op in operations} - added) == 52
    assert {variant.operation for variant in snapshot.transitions.find()} == {op.id for op in operations}
    for op in operations:
        assert isinstance(op.function, Function)
        assert op.transitions
        for case in op.transitions:
            assert {item.port for item in case.produces} <= op.outputs.keys()
            assert {item.port for item in case.needs} <= op.inputs.keys()
    analysis = snapshot.actions.get('scenario.analysis.prepare')
    assert 'operation.timeseries.aggregate' in analysis.possible_calls
    assert not {'operation.delivery.files', 'operation.universe.integrate',
                'operation.release.publish'} & analysis.possible_calls


def test_local_overlay_is_opt_in_and_does_not_change_placement():
    from stratbox.actions.operations.originals.material.retain_local import RETAIN_BYTES, RETAIN_FILE
    from stratbox.actions.operations.originals.archive.retain_members import RETAIN_MEMBERS
    base = catalog_snapshot()
    overlay = catalog_snapshot(actions=base.actions.with_definitions(RETAIN_BYTES, RETAIN_FILE, RETAIN_MEMBERS))
    assert overlay.routes.digest == base.routes.digest
    assert overlay.transitions.digest != base.transitions.digest
    for op in (RETAIN_BYTES, RETAIN_FILE, RETAIN_MEMBERS):
        assert not base.transitions.find(operation=op.id)
        assert overlay.transitions.find(operation=op.id, output_role='originals')


def test_same_variant_query_does_not_invent_routes():
    def variant(name, source, result):
        case = Transition(name, (Need('source', 'value', source),), (Produces('result', 'value', result),))
        return Variant('operation.demo', Function.CONVERSION, case, None, None,
                       name, frozenset(), frozenset())
    index = TransitionIndex((variant('convert', 'originals', 'readables'),
                             variant('render', 'records', 'wiki')))
    assert not index.find(input_role='originals', output_role='wiki')
    assert [v.case for v in index.find(input_role='records', output_role='wiki')] == ['render']
    assert not index.find(availability='satisfied')


def test_no_reverse_or_incomplete_declaration():
    with pytest.raises(StratboxValueError):
        Transition('reverse', (Need('a', 'table', 'wiki'),), (Produces('b', 'table', 'records'),))
    with pytest.raises(StratboxValueError):
        Transition('pair', (), (Produces('a', 'table'),), together=(('a', 'missing'),))
    with pytest.raises(StratboxValueError):
        Bounds(2, 1)


def test_target_binding_and_named_entrances():
    snapshot = catalog_snapshot()
    index = snapshot.transitions
    found = index.find(operation='operation.series.extract_any', target='cbr.reporting_forms.f101',
                       output_role='records', method='command.table.interpret')
    assert {item.case for item in found} == {'material', 'physical', 'tables'}
    assert not index.find(operation='operation.series.extract_any', input_role='readables')
    assert not index.find(operation='operation.technical.restore_dbf', output_role='readables')
    assert not index.find(operation='operation.dbf.export_csv', output_role='readables')
    assert not index.find(operation='operation.dbf.convert', output_role='readables')
    assert index.find(operation='operation.publication.transcribe', input_role='originals',
                      output_role='readables', target='cbr.reporting_forms.f101')
    assert index.find(operation='operation.readables.open', input_role='readables',
                      target='cbr.reporting_forms.f101')
    assert all(port.position is None for item in found for port in item.transition.needs
               if port.port in {'physical', 'tables'})
    assert all(item.status == 'applicable' for item in found)
    assert not index.find(operation='operation.records.extract_group', target='cbr.reporting_forms.f101')
    pair, = index.find(operation='operation.records.extract_group', output_role='records')
    assert pair.transition.closure({'tables'}) == {'tables', 'metadata', 'assessment'}
    dbf, = index.find(operation='operation.dbf.export_csv')
    assert dbf.transition.closure({'csv_reference'}) == {
        'csv_reference', 'evidence_reference', 'physical_assessment', 'summary', 'receipts'}
    comparison = snapshot.actions.get('operation.comparison.prepare')
    assert choose(snapshot, comparison, None, {'slice', 'scope'}).case == 'universe'
    assert choose(snapshot, comparison, None, {'offices', 'population', 'correspondence', 'scope'}).case == 'records'
    with pytest.raises(StratboxValueError):
        choose(snapshot, comparison, None, {'slice', 'scope', 'offices'})
    for source in set(Position) - {Position.EXTERNAL}:
        assert index.find(operation='operation.delivery.zip', input_role=source, output_role='external')


def _pair():
    number = PortContract('number', int)
    case = Transition('pair', (Need('value', 'number'),),
        (Produces('a', 'number'), Produces('b', 'number')), together=(('a', 'b'),))
    return OperationDefinition('operation.demo.pair', inputs={'value': number},
        outputs={'a': number, 'b': number},
        function=Function.CALCULATION, transitions=(case,),
        body=GraphBody((), {'a': InputRef('value'), 'b': InputRef('value')}))


def test_closed_scope_preserves_caller_projection_and_rejects_resealed_case():
    op = _pair()
    snapshot = catalog_snapshot(actions=ActionCatalog({op.id: op}), domains=DomainCatalog({}))
    plan = prepare(op.id, snapshot=snapshot, inputs={'value': 12}, outputs=('a',))
    validate_catalog_binding(plan, snapshot)
    scope, = plan.scopes
    assert set(plan.outputs) == {'a'}
    assert set(scope.outputs) == {'a', 'b'}
    assert scope.transition.requested == ('a',)
    assert scope.transition.case == 'pair'
    altered = replace(scope, transition=replace(scope.transition, digest='0' * 64))
    forged = seal_plan(replace(plan, scopes=(altered,), fingerprint=''))
    with pytest.raises(StratboxValueError):
        validate_catalog_binding(forged, snapshot)


def test_impossible_static_case():
    op = _pair()
    with pytest.raises(StratboxValueError):
        replace(op, body=GraphBody((), {'a': InputRef('value')}))


def test_impossible_recipe_case(monkeypatch):
    op = replace(_pair(), recipe=MethodRef(__name__ + ':incomplete'),
                 recipe_bounds={'graph_nodes': 2})
    snapshot = catalog_snapshot(actions=ActionCatalog({op.id: op}), domains=DomainCatalog({}))

    def incomplete(definition, *args):
        return replace(definition, body=GraphBody((), {'a': InputRef('value')}))

    monkeypatch.setattr(MethodRef, 'resolve', lambda self: incomplete)
    with pytest.raises(StratboxValueError, match='recipe.contract_conflict'):
        prepare(op.id, snapshot=snapshot, inputs={'value': 12}, outputs=('a',), build_identity='fixture')


def test_machine_filters_before_pagination_and_stays_bounded():
    snapshot = catalog_snapshot()
    box = StrategyBox(snapshot=snapshot, provider_discovery=False)
    try:
        page = box.discover(kind='operation', function='extraction',
            input_role='originals', output_role='records', limit=1)
        assert page.total > 1 and page.next_offset == 1
        entry, = page.entries
        assert entry['function'] == 'extraction'
        assert entry['catalog_identity'] == snapshot.identity
        assert all(any(port['position'] == 'originals' for port in case['inputs'])
                   for case in entry['transitions']['entries'])
        compact = box.discover(kind='operation', limit=200, max_bytes=1024)
        assert compact.entries and compact.next_offset
        assert len(json.dumps(compact.entries, separators=(',', ':')).encode()) <= 1024
    finally:
        box.close()


def test_discovery_separates_authored_capability_from_live_evidence():
    index = catalog_snapshot().transitions
    query = {'operation': 'operation.series.extract_any', 'target': 'fns.sme'}
    assert index.assess(**query, source_profile='legal') == 'unsupported_profile'
    assert index.assess(**query, asset_id='statistics', source_profile='sme') == 'applicable'
    assert index.assess(**query, availability='reachable') == 'unknown_reachability'
    assert index.assess(**query, availability='satisfied') == 'unmet_evidence'
    assert index.assess(operation='operation.unknown', target='fns.sme') == 'no_capability'
    assert not index.find(**query, asset_id='main')
    assert index.find(operation='operation.observations.align', function='harmonisation')
    assert not index.find(operation='operation.observations.align', function='integration')
    for item in index.find(**query):
        assert item.transition.closure({'assessment'}) == {'dataset', 'assessment'}
        assert item.transition.allowed_effects == ()
        assert item.transition.required_checks == ('command.observations.validate',)
        assert not any(rule.trigger.value == 'managed' for rule in item.transition.obligations)


def test_same_port_candidates_need_an_exact_case_and_current_witness():
    op = _pair()
    first, = op.transitions
    op = replace(op, transitions=(first, replace(first, id='other')))
    snapshot = catalog_snapshot(actions=ActionCatalog({op.id: op}), domains=DomainCatalog({}))
    with pytest.raises(StratboxValueError, match='transition_unavailable'):
        choose(snapshot, op, None, {'value'})
    item = choose(snapshot, op, None, {'value'}, parameters={'transition_case': 'other'})
    assert item.case == 'other'
    assert choose(snapshot, op, None, {'value'}, parameters={'transition_digest': item.digest}) == item
    with pytest.raises(StratboxValueError, match='transition_unavailable'):
        choose(snapshot, op, None, {'value'}, parameters={
            'transition_case': first.id, 'transition_digest': item.digest})


def test_unresolved_guards_and_false_transcription_claims_are_invalid():
    from stratbox.shared.data.qualifications import RuleRef

    op = _pair()
    case, = op.transitions
    op = replace(op, transitions=(replace(case, guards=(RuleRef('missing.rule', 'v1'),)),))
    with pytest.raises(StratboxValueError, match='transition_binding'):
        catalog_snapshot(actions=ActionCatalog({op.id: op}), domains=DomainCatalog({}))
    with pytest.raises(StratboxValueError, match='invalid_transition'):
        Need('tables', 'tables', Position.READABLES)
    with pytest.raises(StratboxValueError, match='invalid_transition'):
        Produces('physical', 'physical', Position.READABLES)
