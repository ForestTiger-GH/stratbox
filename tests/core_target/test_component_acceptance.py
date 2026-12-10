from stratbox.shared.data.assessment import Assessment
"""Detached graph members inherit only their exact committed source evidence."""
from dataclasses import replace
from types import MappingProxyType, SimpleNamespace

import pytest

from stratbox.actions.model import LogicalOutputPolicy
from stratbox.actions.plan.models import ValueRef
from stratbox.core.execution.acceptance.components import MAX_COMPONENT_NODES
from stratbox.core.execution.acceptance.engine import Acceptance
from stratbox.core.execution.acceptance.index import AcceptedIndex, AcceptedSnapshot, snapshot_inputs
from stratbox.core.execution.acceptance.records import accepted_record, accepted_metadata
from stratbox.core.execution.values.owned import OwnedValues
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import isolate
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure


@pytest.fixture
def values():
    return OwnedValues(max_bytes=32 * 1024**2)


def material(values, label):
    body = Material(label.encode())
    use = SourceUse(SourceCoordinate('fixture.' + label, material_identity=body.identity),
        'material', 'verified')
    return values.seal(replace(body, source_uses=(use,)), 'fixture')


def seed(values, value, label, trusted):
    uses = value.source_uses
    identities = tuple(fingerprint(use) for use in uses)
    return MappingProxyType({'id': 'seed:' + label, 'value_identity': values.identity(value),
        'origin': ('seed', '', label, 'value'), 'source_uses': uses, 'source_use_ids': identities,
        'trusted_source_uses': uses if trusted else (), 'trusted_source_use_ids': identities if trusted else (),
        'certificate_ids': (), 'validation_certificates': (), 'trusted_validation_certificates': (),
        'certificate_dependencies': (), 'authority': 'identification' if trusted else 'none'})


def container_record(values, label, output, inputs, *, authority='none'):
    output = values.seal(output, 'fixture')
    input_values = {name: value for name, (value, _) in inputs.items()}
    snapshot = AcceptedSnapshot(
        {name: (record,) if record is not None else () for name, (_, record) in inputs.items()},
        {name: frozenset((values.identity(value),)) for name, value in input_values.items()},
        frozenset(inputs))
    command = SimpleNamespace(id='command.fixture.' + label,
        logical_output=LogicalOutputPolicy(authority=authority), qualified_method=False, qualification_producers=frozenset())
    task = SimpleNamespace(spec=SimpleNamespace(command=command, task_id=label, scope_id='root'))
    return accepted_record(values, None, SimpleNamespace(run_id='run:' + label), task, 'value', output,
        input_values, value_identity=values.identity(output), basis=(), accepted_index=snapshot)


def bind(index, values, inputs, *, references=None, tasks=None):
    inputs = values.seal(isolate(inputs), 'reader', as_bundle=True)
    task = SimpleNamespace(owned_inputs=inputs, spec=SimpleNamespace(inputs=references or inputs))
    return snapshot_inputs(index, values, SimpleNamespace(tasks=tasks or {}), task)


def test_two_children_of_one_committed_parent_keep_distinct_filtered_views(values):
    left, right = material(values, 'left'), material(values, 'right')
    record = container_record(values, 'pair', {'nested': (left, right)}, {
        'left': (left, seed(values, left, 'left', True)),
        'right': (right, seed(values, right, 'right', True))})
    index = AcceptedIndex()
    index[record['id']] = record
    snapshot = bind(index, values, {'left': left, 'right': right})
    assert len(snapshot.records) == 2
    assert {item['id'] for item in snapshot.records} == {record['id']}
    assert snapshot.inputs['left'][0]['source_uses'] == left.source_uses
    assert snapshot.inputs['right'][0]['source_uses'] == right.source_uses
    assert all(snapshot.verify(value.source_uses[0], field='trusted_source_use_ids') for value in (left, right))
    # A component view does not pretend that the whole tuple's accepted ID is
    # a newly accepted primary value for retention or typed output authority.
    assert snapshot.single('left', values.identity(left)) is None
    fact = accepted_metadata(record, (left, right), inputs={}, outputs={})
    assert 'components' not in fact and 'component_identity' not in fact


def test_unqualified_sibling_keeps_its_own_declared_uses_and_blocks_persistent_promotion(values):
    left, right = material(values, 'trusted'), material(values, 'asserted')
    record = container_record(values, 'mixed', (left, right), {
        'left': (left, seed(values, left, 'trusted', True)),
        'right': (right, seed(values, right, 'asserted', False))})
    index = AcceptedIndex()
    index[record['id']] = record
    snapshot = bind(index, values, {'material': right})
    assert snapshot.records[0]['source_uses'] == right.source_uses
    assert snapshot.records[0]['trusted_source_uses'] == ()
    assert not snapshot.verify(right.source_uses[0], field='trusted_source_use_ids', persistent=lambda _: True)
    assert not snapshot.verify(left.source_uses[0], field='trusted_source_use_ids')


def test_equal_children_from_different_parents_are_ambiguous_even_with_durable_positive(values):
    child = material(values, 'same')
    trusted = container_record(values, 'qualified', {'child': child},
        {'value': (child, seed(values, child, 'qualified', True))})
    asserted = container_record(values, 'asserted', {'child': child},
        {'value': (child, seed(values, child, 'asserted', False))})
    index = AcceptedIndex()
    for record in (trusted, asserted):
        index[record['id']] = record
    detached = bind(index, values, {'material': child})
    assert detached.records == ()
    assert not detached.verify(child.source_uses[0], field='trusted_source_use_ids', persistent=lambda _: True)
    tasks = {name: SimpleNamespace(output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
        for name, record in (('qualified', trusted), ('asserted', asserted))}
    qualified = bind(index, values, {'material': child},
        references={'material': ValueRef('qualified', path='child')}, tasks=tasks)
    assert qualified.verify(child.source_uses[0], field='trusted_source_use_ids', persistent=lambda _: True)
    unqualified = bind(index, values, {'material': child},
        references={'material': ValueRef('asserted', path='child')}, tasks=tasks)
    assert not unqualified.verify(child.source_uses[0], field='trusted_source_use_ids', persistent=lambda _: True)


def test_equal_mixed_inputs_cannot_upgrade_a_child_inside_one_parent(values):
    child = material(values, 'same')
    record = container_record(values, 'mixed-equal', (child, child), {
        'qualified': (child, seed(values, child, 'qualified', True)),
        'asserted': (child, seed(values, child, 'asserted', False))})
    index = AcceptedIndex()
    index[record['id']] = record
    snapshot = bind(index, values, {'material': child})
    assert not snapshot.verify(child.source_uses[0], field='trusted_source_use_ids', persistent=lambda _: True)


@pytest.mark.parametrize('mixed', (False, True))
@pytest.mark.parametrize('mode', ('container', 'leaf', 'derived'))
def test_rewrapping_an_accepted_container_preserves_each_childs_qualification(values, mixed, mode):
    child = material(values, 'same')
    output = (child, child)
    record = container_record(values, 'original', output, {
        'qualified': (child, seed(values, child, 'qualified', True)),
        'other': (child, seed(values, child, 'other', not mixed))})
    initial = AcceptedIndex()
    initial[record['id']] = record
    producer = SimpleNamespace(output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    whole = bind(initial, values, {'whole': output},
        references={'whole': ValueRef('producer')}, tasks={'producer': producer})
    assert whole.verify(child.source_uses[0], field='trusted_source_use_ids',
        persistent=lambda _: True) is (not mixed)
    assert whole.evidence is whole.evidence
    for generation in range(2):
        selected = replace(child, metadata={'generation': generation}) if mode == 'derived' else child
        next_output = {'child': selected} if mode == 'container' else selected
        record = container_record(values, 'rewrapped-' + str(generation), next_output,
            {'parent': (output, record)})
        output = next_output
        index = AcceptedIndex()
        index[record['id']] = record
        snapshot = bind(index, values, {'material': selected})
        assert snapshot.verify(child.source_uses[0], field='trusted_source_use_ids',
            persistent=lambda _: True) is (not mixed)


def test_distinct_qualified_child_keeps_its_own_proof_after_rewrap_and_exact_selection(values):
    qualified = material(values, 'qualified')
    asserted = values.seal(Material(b'asserted child', source_uses=qualified.source_uses), 'fixture')
    output = {'qualified': qualified, 'asserted': asserted}
    record = container_record(values, 'original-distinct', output, {
        'qualified': (qualified, seed(values, qualified, 'qualified', True)),
        'asserted': (asserted, seed(values, asserted, 'asserted', False))})
    rewrapped = {'selected': {'child': qualified}, 'outside': asserted}
    record = container_record(values, 'rewrapped-distinct', rewrapped, {'parent': (output, record)})
    index = AcceptedIndex()
    index[record['id']] = record
    producer = SimpleNamespace(output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    source_use = qualified.source_uses[0]
    selected = bind(index, values, {'selected': rewrapped['selected']},
        references={'selected': ValueRef('producer', path='selected')}, tasks={'producer': producer})
    assert selected.verify(source_use, field='trusted_source_use_ids', persistent=lambda _: True)
    denied = bind(index, values, {'outside': asserted},
        references={'outside': ValueRef('producer', path='outside')}, tasks={'producer': producer})
    assert not denied.verify(source_use, field='trusted_source_use_ids', persistent=lambda _: True)
    for name, child, expected in (('qualified', qualified, True), ('asserted', asserted, False)):
        plain = container_record(values, 'unwrap-' + name, child, {'parent': (rewrapped, record)})
        direct = AcceptedIndex()
        direct[plain['id']] = plain
        assert bind(direct, values, {'material': child}).verify(source_use,
            field='trusted_source_use_ids', persistent=lambda _: True) is expected


@pytest.mark.parametrize('qualified', (False, True))
def test_whole_container_keeps_effective_certificate_witnesses(values, qualified):
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.history.validation import make_validation_certificate
    source = SourceDataset('fixture', (), assessment=Assessment('complete'))
    certificate = make_validation_certificate(source, rule_id='rule', method_identity='method', build_identity='build')
    dataset = values.seal(replace(source, validation_certificates=(certificate,)), 'fixture')
    certificate_id = fingerprint(certificate)
    origin = {**seed(values, dataset, 'certificate', qualified), 'certificate_ids': (certificate_id,),
        'validation_certificates': (certificate_id,) if qualified else (),
        'trusted_validation_certificates': (certificate_id,) if qualified else (),
        'certificate_dependencies': (certificate_id,)}
    output = {'dataset': dataset}
    record = container_record(values, 'certificate-parent', output, {'dataset': (dataset, origin)})
    index = AcceptedIndex()
    index[record['id']] = record
    producer = SimpleNamespace(output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    whole = bind(index, values, {'whole': output},
        references={'whole': ValueRef('producer')}, tasks={'producer': producer})
    assert whole.verify(certificate, field='validation_certificates', persistent=lambda _: True) is qualified
    for name, value, previous in (('direct', dataset, origin), ('nested', output, record)):
        if qualified:
            validated = container_record(values, 'validate-' + name, dataset,
                {'input': (value, previous)}, authority='validation')
            assert validated['trusted_validation_certificates'] == (certificate_id,)
        else:
            with pytest.raises(StratboxValueError, match='validation.certificate_authority_or_binding_required'):
                container_record(values, 'validate-' + name, dataset,
                    {'input': (value, previous)}, authority='validation')
    # Even an unaccepted nested carrier already contains the certificate; a
    # validator may not classify it as newly issued merely because it is deep.
    with pytest.raises(StratboxValueError, match='validation.certificate_authority_or_binding_required'):
        container_record(values, 'validate-raw-nested', dataset,
            {'input': ({'nested': (dataset,)}, None)}, authority='validation')
    fresh = container_record(values, 'validate-fresh', dataset,
        {'input': ({'nested': (source,)}, None)}, authority='validation')
    assert fresh['trusted_validation_certificates'] == (certificate_id,)


@pytest.mark.parametrize('forwarded', (False, True))
def test_explicit_subtree_reference_excludes_sources_of_outside_siblings(values, forwarded):
    left, right, outside = (material(values, name) for name in ('left', 'right', 'outside'))
    subtree = {'nested': (left, right)}
    record = container_record(values, 'subtree', {'selected': subtree, 'outside': outside}, {
        name: (value, seed(values, value, name, True))
        for name, value in (('left', left), ('right', right), ('outside', outside))})
    index = AcceptedIndex()
    index[record['id']] = record
    use = SimpleNamespace(disposition='accepted', outcome='succeeded',
        origins=((*record['origin'], 'succeeded', 'accepted'),))
    producer = SimpleNamespace(output_records={} if forwarded else {'value': record}, output_uses={'value': use})
    snapshot = bind(index, values, {'selected': subtree},
        references={'selected': ValueRef('producer', path='selected')}, tasks={'producer': producer})
    assert len(snapshot.records) == 2
    assert {view['component_identity'] for view in snapshot.records} == {
        values.identity(left), values.identity(right)}
    assert all(snapshot.verify(value.source_uses[0], field='trusted_source_use_ids') for value in (left, right))
    assert not snapshot.verify(outside.source_uses[0], field='trusted_source_use_ids')


def test_unknown_typed_field_projection_cannot_inherit_whole_parent_authority(values):
    child = material(values, 'source')
    record = container_record(values, 'typed', child,
        {'source': (child, seed(values, child, 'source', True))}, authority='inspection')
    index = AcceptedIndex()
    index[record['id']] = record
    producer = SimpleNamespace(output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    snapshot = bind(index, values, {'field': child.data},
        references={'field': ValueRef('producer', path='data')}, tasks={'producer': producer})
    assert not snapshot.records
    assert not snapshot.verify(child.data, authorities={'inspection'}, persistent=lambda _: True)
    assert not snapshot.verify(child.source_uses[0], field='trusted_source_use_ids')


def test_equal_plain_graph_members_keep_distinct_paths_without_parent_typed_authority(values):
    output = values.seal((0, 0), 'fixture')
    record = container_record(values, 'plain-parent', output, {}, authority='inspection')
    index = AcceptedIndex()
    index[record['id']] = record
    producer = SimpleNamespace(outputs={'value': output}, output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    snapshot = bind(index, values, {'pair': (0, 0)}, references={'pair': (
        ValueRef('producer', path='0'), ValueRef('producer', path='1'))}, tasks={'producer': producer})
    assert len(snapshot.records) == 2
    assert {view['input_path'] for view in snapshot.records} == {'0', '1'}
    assert {view['id'] for view in snapshot.records} == {record['id']}
    assert all(view['authority'] == 'none' and not view['source_uses']
        and not view['trusted_validation_certificates'] for view in snapshot.records)
    assert not snapshot.verify(0, authorities={'inspection'})


def test_graph_member_path_cannot_project_through_an_opaque_typed_leaf(values):
    child = material(values, 'opaque')
    output = values.seal({'child': child}, 'fixture')
    record = container_record(values, 'opaque-parent', output,
        {'source': (child, seed(values, child, 'source', True))}, authority='inspection')
    index = AcceptedIndex()
    index[record['id']] = record
    producer = SimpleNamespace(outputs={'value': output}, output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    snapshot = bind(index, values, {'field': child.data},
        references={'field': ValueRef('producer', path='child.data')}, tasks={'producer': producer})
    assert not snapshot.records
    assert not snapshot.verify(child.data, authorities={'inspection'})
    assert not snapshot.verify(child.source_uses[0], field='trusted_source_use_ids')


def test_component_view_never_grants_its_parent_typed_authority(values):
    child = material(values, 'child')
    record = container_record(values, 'inspection', (child,),
        {'value': (child, seed(values, child, 'child', True))}, authority='inspection')
    index = AcceptedIndex()
    index[record['id']] = record
    snapshot = bind(index, values, {'inspection': child})
    assert not snapshot.verify(child, authorities={'inspection'}, persistent=lambda _: True)


def test_component_links_follow_parent_eviction_and_pinned_capacity(values):
    left, right, later = (material(values, name) for name in ('left', 'right', 'later'))
    old = container_record(values, 'old', (left, right), {
        name: (value, seed(values, value, name, True)) for name, value in (('left', left), ('right', right))})
    new = container_record(values, 'new', (later,), {'later': (later, seed(values, later, 'later', True))})
    pinned = {old['id']}
    acceptance = Acceptance(values=values, condition=None, worker_local=None,
        settings=SimpleNamespace(max_accepted_values=10), commit_group=None, pinned=lambda: pinned,
        authority=None, prepare_value=None, retain_prepared=None, release_prepared=None,
        input_reliance_admission=None)
    acceptance.records = AcceptedIndex(max_components=2)
    acceptance.records[old['id']] = old
    with pytest.raises(ExecutionFailure, match='value.acceptance_metadata_capacity_exhausted'):
        acceptance.reserve({'value': new})
    assert acceptance.records.component_count == 2
    assert acceptance.records.for_component(values.identity(left))
    pinned.clear()
    keys, victims = acceptance.reserve({'value': new})
    assert keys == {new['id']} and victims == (old['id'],)
    assert acceptance.records.component_count == 2
    acceptance.apply(SimpleNamespace(output_records={'value': new}, accepted_keys=keys, victims=victims))
    assert not acceptance.records.for_component(values.identity(left))
    assert acceptance.records.component_count == 1
    acceptance.records.clear()
    assert acceptance.records.component_count == 0
    assert not acceptance.records.for_component(values.identity(later))


def test_only_provenance_containers_use_the_explicit_component_walk_bound(values):
    output = values.seal(tuple(range(MAX_COMPONENT_NODES + 1)), 'fixture')
    child = material(values, 'source')
    before = values.identity_passes
    plain = container_record(values, 'plain-numbers', output, {})
    assert not plain['components']
    assert values.identity_passes == before
    with pytest.raises(StratboxValueError, match='value.input_metadata_limit'):
        container_record(values, 'provenance-numbers', output,
            {'source': (child, seed(values, child, 'source', True))})
    assert values.identity_passes == before


def test_component_metadata_reuses_sealed_identity_without_reading_material_bytes(values, monkeypatch):
    child = material(values, 'source')
    output = values.seal((child,), 'fixture')
    inherited = seed(values, child, 'source', True)
    before = values.identity_passes
    def forbidden(_):
        raise AssertionError('Component metadata must not hash material bytes')
    monkeypatch.setattr(Material, 'identity', property(forbidden))
    record = container_record(values, 'sealed-child', output, {'source': (child, inherited)})
    assert record['components'][values.identity(child)]['trusted_source_use_ids']
    assert values.identity_passes == before
