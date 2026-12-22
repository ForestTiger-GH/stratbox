"""Acquired and validated source data drives current selective presentation work."""
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.processing import ProcessingBasis, ProcessingGoal, ProcessingRequirement, SourceStateKey
from stratbox.shared.data.processing.basis import processing_basis
from stratbox.shared.data.qualifications import ScopeRef
from tests.domains_target.fns.fixtures import encoded, fixture

SOURCE = 'fns.sme'
PRODUCT = 'fns.sme.regional'
DAY = '2026-11-10'
SCOPE = ScopeRef('source', SOURCE)
KEY = SourceStateKey(SOURCE, DAY)


class SourceHTTP:
    """The selected source exposes one complete synthetic three-level response."""
    def __init__(self):
        self.calls = Counter()
        regional = fixture(count=1)[-1]
        rows = (regional,
            {**regional, 'cnt_level':1, 'cnt_name':'Fixture district'},
            {**regional, 'cnt_level':2, 'cnt_name':'Fixture country'})
        self.data = encoded(rows)

    def fetch(self, request):
        self.calls[(request.method, request.url)] += 1
        if request.method == 'POST':
            assert request.read_only and request.form == {'statDate':'10.11.2026'}
            return Material(self.data, 'application/json', SOURCE, metadata={'issue_id':DAY})
        return Material(b'<select id="statDate"><option value="10.11.2026">10.11.2026</option></select>',
            'text/html', 'fns.sme.index')


@pytest.fixture
def acquired_product(tmp_path):
    http = SourceHTTP()
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with StrategyBox(store=journal, providers={'http':http, 'filestore':LocalFileStore(str(tmp_path / 'files'))}) as box:
            source = box.invoke('scenario.series.refresh', target=SOURCE,
                inputs={'issue':DAY}, parameters={'as_of':DAY})
            assert source.outcome == 'succeeded', source.diagnostic_codes
            data = source.output('dataset')
            assert data.assessment.complete and data.validation_certificates
            view = box.invoke('command.view.prepare', target=PRODUCT, inputs={'dataset':data})
            assert view.outcome == 'succeeded', view.diagnostic_codes
            rendered = box.invoke('command.product.render', target=PRODUCT, inputs={'view':view.output('view')})
            assert rendered.outcome == 'succeeded', rendered.diagnostic_codes
            assert sum(http.calls.values()) == 2
            yield box, http, source, view, rendered, tmp_path / 'files'


def _state(box):
    box.state.advance(max_pages=32)
    return box.state.read((KEY,), view='history', limit=1000, max_bytes=4*1024**2)


def _summary(state, reference):
    return next(value for value in state.results if value.accepted_use_ref == reference)


def _validation_reference(box, result):
    for fact in box.session.journal.read(run_id=result.run_id):
        if fact.kind != 'acceptance.committed':
            continue
        for record in box.session.evidence.acceptance_records(fact):
            if (record.get('command_id') == 'command.observations.validate'
                    and record.get('output_name') == 'dataset'
                    and any(claim.kind == 'valid_observations' for claim in record.get('qualification_claims', ()))):
                return record['accepted_use_ref']
    raise AssertionError('The source route has no exact domain-validation occurrence')


def _command_record(box, result, command_id, output_name):
    for fact in box.session.journal.read(run_id=result.run_id):
        if fact.kind == 'acceptance.committed':
            for record in box.session.evidence.acceptance_records(fact):
                if record.get('command_id') == command_id and record.get('output_name') == output_name:
                    return record
    raise AssertionError('The selected work has no canonical command output')


def _desired_basis(box, action, *, inputs, target=None, parameters=None, snapshot=None):
    plan = box.prepare(action, inputs=inputs, target=target, parameters=parameters, snapshot=snapshot)
    assert len(plan.tasks) == 1
    task = plan.tasks[0]
    command = task.command
    return fingerprint(processing_basis(task.inputs, action_id=command.id, method=command.method,
        settings=command.settings, parameters=command.parameters, build_identity=plan.build_identity))


def test_real_source_validation_and_presentation_have_complete_current_basis(acquired_product):
    box, http, source, view, rendered, _ = acquired_product
    validated = _validation_reference(box, source)
    assert box.evidence.qualifications(validated).claims
    references = (('validated_rows',validated), ('source_result',source.accepted_use('dataset')),
        ('view',view.accepted_use('view')), ('product',rendered.accepted_use('product')))
    for name, reference in references:
        record = box.evidence.accepted(reference)
        assert record['basis_complete'], (name, record.get('basis_uses'))
        current = box.evidence.currentness(CurrentnessRequest(reference, SCOPE,
            box.evidence.knowledge_cut(), datetime.now(timezone.utc)))
        assert current.status == 'current' and current.complete, (name, current)
    assert sum(http.calls.values()) == 2


def test_template_only_change_selects_and_executes_render_from_the_qualified_view(acquired_product):
    box, http, source, view, rendered, _ = acquired_product
    domain = box.domains.domains['fns']
    product = domain.products[PRODUCT]
    columns = ('metric','subject','period','value')
    changed = replace(product, settings={**product.settings, 'columns':columns})
    from stratbox.actions.catalog.assembly import catalog_snapshot
    from stratbox.actions.catalog.domains import DomainCatalog
    changed_domain = replace(domain, products={**domain.products, PRODUCT:changed})
    snapshot = catalog_snapshot(actions=box.snapshot.actions,
        domains=DomainCatalog({**box.domains.domains, domain.id:changed_domain}), errors=box.snapshot.errors)
    inputs = {'view':view.output('view')}
    wanted = _desired_basis(box, 'command.product.render', inputs=inputs, target=PRODUCT, snapshot=snapshot)
    state = _state(box)
    existing_view = _summary(state, view.accepted_use('view'))
    original_render = _summary(state, rendered.accepted_use('product'))
    assert wanted != original_render.basis_identity
    goal = ProcessingGoal(KEY, (ProcessingRequirement('representation', wanted, persistent=False,
        scope=SCOPE, currentness='latest', output_name='product', allowed_actions=('command.product.render',)),))
    assessed = box.assess_processing(goal, state=state,
        basis=ProcessingBasis({'view':existing_view.basis_identity, 'representation':wanted}),
        evaluation_time=datetime.now(timezone.utc), snapshot=snapshot)
    assert assessed.outcome == 'succeeded', assessed.diagnostic_codes
    decision, = assessed.output('assessment').decisions
    assert decision.action_id == 'command.product.render' and decision.action == 'render', decision
    assert decision.accepted_use == view.accepted_use('view') and decision.prerequisites == ()
    plan = box.prepare_processing(assessed.output('assessment'),
        {0:{'target':PRODUCT, 'inputs':{}, 'entrance_input':'view', 'result_port':'product'}}, snapshot=snapshot)
    assert [task.command.id for task in plan.tasks if hasattr(task,'command')] == ['command.product.render']
    assert isinstance(plan.tasks[0].inputs['view'], CanonicalValueRef)
    assert plan.tasks[0].inputs['view'].reference == view.accepted_use('view')
    updated = box.run(plan)
    assert updated.outcome == 'succeeded', updated.diagnostic_codes
    accepted = _command_record(box, updated, 'command.product.render', 'product')
    assert fingerprint(accepted['processing_basis']) == wanted
    view_uses = tuple(use for use in accepted['basis_uses'] if use.kind == 'data' and use.role == 'view')
    assert len(view_uses) == 1
    assert view_uses[0].accepted_use == decision.accepted_use == view.accepted_use('view')
    product, = updated.output('results')
    assert product.data.splitlines()[0] == b'metric,subject,period,value'
    assert source.output('dataset').rows == view.output('view').value.rows
    assert sum(http.calls.values()) == 2


def test_destination_only_change_selects_and_executes_materialization_without_render(acquired_product):
    box, http, _, view, rendered, directory = acquired_product
    product = rendered.output('product')
    retained = box.invoke('command.artifact.commit', inputs={'material':product, 'destination':'retained'})
    assert retained.outcome == 'succeeded', retained.diagnostic_codes
    first = box.invoke('command.artifact.materialize', inputs={'material':product, 'destination':'first.csv'})
    assert first.outcome == 'succeeded', first.diagnostic_codes
    wanted_inputs = {'material':product, 'destination':'second.csv'}
    wanted = _desired_basis(box, 'command.artifact.materialize', inputs=wanted_inputs)
    state = _state(box)
    representation = _summary(state, rendered.accepted_use('product'))
    from stratbox.core.materials.references import provider_scope
    destination = fingerprint((provider_scope(box.session.resolve_provider('filestore'), 'second.csv'), 'second.csv'))
    goal = ProcessingGoal(KEY, (ProcessingRequirement('delivery', wanted,
        destination_identity=destination, persistent=False,
        scope=SCOPE, currentness='latest', output_name='receipt',
        allowed_actions=('command.artifact.materialize',)),))
    assessed = box.assess_processing(goal, state=state,
        basis=ProcessingBasis({'representation':representation.basis_identity, 'delivery':wanted}),
        evaluation_time=datetime.now(timezone.utc))
    assert assessed.outcome == 'succeeded', assessed.diagnostic_codes
    decision, = assessed.output('assessment').decisions
    assert decision.action_id == 'command.artifact.materialize' and decision.prerequisites == (), decision
    assert decision.accepted_use == rendered.accepted_use('product')
    plan = box.prepare_processing(assessed.output('assessment'),
        {0:{'inputs':{'destination':'second.csv'}, 'entrance_input':'material', 'result_port':'receipt'}})
    assert [task.command.id for task in plan.tasks if hasattr(task,'command')] == ['command.artifact.materialize']
    assert isinstance(plan.tasks[0].inputs['material'], CanonicalValueRef)
    assert plan.tasks[0].inputs['material'].reference == rendered.accepted_use('product')
    result = box.run(plan)
    assert result.outcome == 'succeeded', result.diagnostic_codes
    assert fingerprint(_command_record(box,result,'command.artifact.materialize','receipt')['processing_basis']) == wanted
    assert (directory / 'first.csv').read_bytes() == (directory / 'second.csv').read_bytes() == product.data
    assert sum(http.calls.values()) == 2


def test_cold_render_restores_the_explicit_view_occurrence_when_equal_bodies_have_distinct_owners(tmp_path):
    directory = tmp_path / 'journal'
    http = SourceHTTP()
    with StateEvidenceStore.open(directory) as journal, SQLiteSourceState(tmp_path / 'state.sqlite') as state, StrategyBox(
            store=journal, providers={'http':http, 'source_state':state}) as box:
        source = box.invoke('scenario.series.refresh', target=SOURCE,
            inputs={'issue':DAY}, parameters={'as_of':DAY})
        assert source.outcome == 'succeeded', source.diagnostic_codes
        dataset_reference = source.accepted_use('dataset')
        first = box.invoke('command.view.prepare', target=PRODUCT, inputs={'dataset':source.output('dataset')})
        assert first.outcome == 'succeeded', first.diagnostic_codes
        first_reference = first.accepted_use('view')
        initial_render = box.invoke('command.product.render', target=PRODUCT, inputs={'view':first.output('view')})
        assert initial_render.outcome == 'succeeded', initial_render.diagnostic_codes
        expected_bytes = initial_render.output('product').data
    del box, journal, state, source, first, initial_render
    http.data = b''

    class ForbiddenHTTP:
        def fetch(self, request):
            raise AssertionError('A cold canonical view entrance must not acquire the source')

    with StateEvidenceStore.open(directory) as journal, SQLiteSourceState(tmp_path / 'state.sqlite') as state, StrategyBox(
            store=journal, providers={'http':ForbiddenHTTP(), 'source_state':state}) as box:
        second = box.invoke('command.view.prepare', target=PRODUCT,
            inputs={'dataset':box.evidence.bind(dataset_reference)})
        assert second.outcome == 'succeeded', second.diagnostic_codes
        second_reference = second.accepted_use('view')
        assert first_reference.value_identity == second_reference.value_identity
        assert first_reference.accepted_value_id != second_reference.accepted_value_id
    del box, journal, state, second

    with StateEvidenceStore.open(directory) as journal, SQLiteSourceState(tmp_path / 'state.sqlite') as state, StrategyBox(
            store=journal, providers={'http':ForbiddenHTTP(), 'source_state':state}) as box:
        plan = box.prepare('command.product.render', target=PRODUCT, inputs={'view':box.evidence.bind(second_reference)})
        assert [task.command.id for task in plan.tasks] == ['command.product.render']
        assert isinstance(plan.tasks[0].inputs['view'], CanonicalValueRef)
        assert plan.tasks[0].inputs['view'].reference == second_reference
        rendered = box.run(plan)
        assert rendered.outcome == 'succeeded', rendered.diagnostic_codes
        reference = rendered.accepted_use('product')
        record = box.evidence.accepted(reference)
        assert second_reference in record['dependency_uses']
        assert first_reference not in record['dependency_uses']
        assert any(binding['input_name'] == 'view' and binding['accepted_use_ref'] == second_reference
            for binding in record['input_bindings'])
        assert rendered.output('product').data == expected_bytes
        current = box.evidence.currentness(CurrentnessRequest(reference,SCOPE,
            box.evidence.knowledge_cut(),datetime.now(timezone.utc)))
        assert current.status == 'current' and current.complete, current
    assert sum(http.calls.values()) == 2
