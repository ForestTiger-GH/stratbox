"""Readiness keeps scoped execution evidence separate from declared competence."""
from types import SimpleNamespace

import pytest

from stratbox.actions.model import CommandSpec, MethodRef
from stratbox.actions.model.immutable import fingerprint
from stratbox.domains.readiness import BindingVerification, readiness_page, readiness_rows


def _snapshot(*, mode='scientific'):
    specification = CommandSpec(MethodRef('stratbox.domains.readiness:readiness_rows'))
    lifecycle = SimpleNamespace(measurement='published_stock', applicability_mode=mode,
        expected_scope='observed_only', scientific_scope='An explicitly selected source table.',
        limitations=('Historical layouts remain unverified.',))
    record = SimpleNamespace(lifecycle=lifecycle, commands={'command.example': specification})
    domain = SimpleNamespace(series={'test.series': record}, calculations={}, products={}, common={})
    return SimpleNamespace(identity='snapshot-one',
        domains=SimpleNamespace(domains={'test': domain}),
        actions=SimpleNamespace(definitions={'command.example': object()})), specification


def _evidence(specification, **options):
    values = dict(target_id='test.series', action_id='command.example',
        catalog_identity='snapshot-one', source_digest='source-one',
        binding_identity=fingerprint(specification), scope={'issue': '2024-01-01', 'layout': 'one'},
        kind='controlled', assertion_outcome='passed', execution_outcome='succeeded',
        references=('tests/exact.py::test_actual',))
    return BindingVerification(**(values | options))


def test_passed_refusal_establishes_assertion_without_positive_applicability():
    snapshot, spec = _snapshot()
    rows = tuple(readiness_rows(snapshot, source_digest='source-one',
        evidence=(_evidence(spec, execution_outcome='refused'),)))
    assert rows[1]['controlled_verification'] == 'passed'
    assert rows[1]['execution_outcome'] == 'refused'
    assert rows[1]['applicability'] == 'unknown'
    assert rows[1]['publisher_verification'] == 'not_run'
    assert rows[1]['operational_verification'] == 'unmeasured'


def test_exact_scope_pass_cannot_promote_whole_declared_series():
    snapshot, spec = _snapshot()
    declaration, executed = readiness_rows(snapshot, source_digest='source-one',
        evidence=(_evidence(spec, kind='publisher', qualification_outcome='complete',
            material_identities=('sha256:exact-source-bytes',)),))
    assert declaration['publisher_verification'] == 'not_run'
    assert declaration['scope_origin'] == 'declaration'
    assert executed['publisher_verification'] == 'passed_in_scope'
    assert executed['scope']['issue'] == '2024-01-01'
    assert executed['material_identities'] == ('sha256:exact-source-bytes',)
    assert executed['historical_verification'] == ()


@pytest.mark.parametrize('changes', [
    {'source_digest': 'other-source'}, {'catalog_identity': 'other-snapshot'},
    {'binding_identity': 'other-method'}, {'action_id': 'command.absent'},
])
def test_evidence_from_another_source_catalog_or_binding_is_rejected(changes):
    snapshot, spec = _snapshot()
    with pytest.raises(ValueError):
        tuple(readiness_rows(snapshot, source_digest='source-one', evidence=(_evidence(spec, **changes),)))


def test_publisher_assertion_requires_material_and_environment_requires_time():
    _, spec = _snapshot()
    with pytest.raises(ValueError):
        _evidence(spec, kind='publisher')
    with pytest.raises(ValueError):
        _evidence(spec, kind='environment', execution_outcome='available')


def test_catalogue_projection_is_bounded_and_cursor_cannot_cross_snapshot():
    snapshot, spec = _snapshot()
    options = dict(source_digest='source-one', evidence=(_evidence(spec),))
    first = readiness_page(snapshot, limit=1, **options)
    second = readiness_page(snapshot, limit=1, after=first['next_cursor'], **options)
    assert len(first['rows']) == len(second['rows']) == 1
    assert first['rows'][0]['row_id'] != second['rows'][0]['row_id']
    assert second['next_cursor'] is None
    snapshot.identity = 'other-snapshot'
    with pytest.raises(ValueError):
        readiness_page(snapshot, after=first['next_cursor'])


def test_unsupported_scientific_mode_cannot_be_promoted_by_a_controlled_pass():
    snapshot, spec = _snapshot(mode='unsupported')
    rows = tuple(readiness_rows(snapshot, source_digest='source-one', evidence=(_evidence(spec),)))
    assert rows[1]['controlled_verification'] == 'passed'
    assert rows[1]['applicability'] == 'out_of_scope'


def test_nested_publication_occurrence_keeps_independent_logical_attribution():
    snapshot, spec = _snapshot()
    record = snapshot.domains.domains['test'].series['test.series']
    record.publication = SimpleNamespace(id='test.feed', lifecycle=record.lifecycle,
        commands={'command.example': spec})
    rows = tuple(readiness_rows(snapshot))
    assert len(rows) == 2
    assert {row['occurrence'] for row in rows} == {'record', 'publication'}
    assert len({row['row_id'] for row in rows}) == 2


def test_backend_unavailability_does_not_erase_declared_implementation(monkeypatch):
    snapshot, _ = _snapshot()
    def missing(self):
        raise ModuleNotFoundError('An optional backend is absent.', name='uninstalled_backend')
    monkeypatch.setattr(MethodRef, 'resolve', missing)
    row, = readiness_rows(snapshot, resolve_methods=True)
    assert row['implementation'] == 'implemented'
    assert row['environment'] == 'unavailable'
    assert row['environment_checked_at']
    assert row['controlled_verification'] == 'not_run'


def test_readiness_cursor_cannot_skip_changed_facts_or_evidence_in_same_snapshot():
    snapshot, spec = _snapshot()
    original = dict(source_digest='source-one', evidence=(_evidence(spec),))
    page = readiness_page(snapshot, limit=1, **original)
    with pytest.raises(ValueError):
        readiness_page(snapshot, after=page['next_cursor'], **(original | {'facts': {'format': 'csv'}}))
    with pytest.raises(ValueError):
        readiness_page(snapshot, after=page['next_cursor'], **(original | {'evidence': ()}))
