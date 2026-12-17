"""Public admission diagnostics and bounded state mismatch evidence."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from stratbox.core.execution.results import RunResult
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.processing.evidence import _verify_projected_output
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError, standard_error_catalog
from stratbox.shared.errors.failures import ExecutionFailure


def test_cycle_diagnostics_are_registered_and_preserved_by_the_sdk():
    with StrategyBox() as box:
        plan = box.prepare('command.value.encode', inputs={'value': 7})
        root = plan.scopes[0]
        task = plan.tasks[0]
        cases = {
            'plan.scope_cycle': replace(plan, scopes=(replace(root, required_scopes=(root.scope_id,)),)),
            'plan.scope_parent_cycle': replace(plan, scopes=(replace(root, parent_id=root.scope_id),)),
            'plan.cycle': replace(plan, tasks=(replace(task, deps=(task.task_id,)), *plan.tasks[1:])),
        }
        for code, invalid in cases.items():
            with pytest.raises(ExecutionFailure) as caught:
                box.run(invalid)
            assert caught.value.diagnostic.code == caught.value.code == code
            assert caught.value.diagnostic.location.stage == 'admission'
            assert box.describe_error(code)['code'] == code
        assert not box.session.journal.read()
        with box.run(plan) as result:
            assert result.outcome == 'succeeded'


def test_canonical_mismatch_only_admits_known_evidence_subjects():
    catalog = standard_error_catalog()
    definition = catalog['processing.canonical_state_mismatch']
    assert definition.validate_context({}) == {}
    with pytest.raises(ValueError):
        definition.validate_context({'subject': 'user supplied text'})

    ref = SimpleNamespace(accepted_value_id='accepted', value_identity='identity')
    fields = dict(accepted_value_id='accepted', value_identity='identity', stage='calculate',
                  basis_identity=fingerprint(()), payload_status='session_only', value_payload_ref=None,
                  payload_durability='session_only', output_name='value')
    record = dict(data_stage='calculate', output_name='value', persistent=True,
                  retained_reference=SimpleNamespace(location='verified'))
    output = SimpleNamespace(**fields, accepted_use_ref=ref, retained_reference=record['retained_reference'])
    _verify_projected_output(output, record, ())
    for subject in (*fields, 'retained_reference', 'source_link'):
        candidate = SimpleNamespace(**vars(output))
        links = ()
        if subject == 'source_link':
            links = (SimpleNamespace(ordinal=0),)
        else:
            setattr(candidate, subject, 'different')
        with pytest.raises(StratboxValueError) as caught:
            _verify_projected_output(candidate, record, links)
        error = caught.value
        assert error.code == definition.code
        assert definition.validate_context(error.context) == {'subject': subject}
        assert normalize_exception(error, catalog=catalog)[-1].context == error.context


def test_unresolved_result_preserves_outcome_when_primary_diagnostic_is_absent():
    binding = SimpleNamespace(intent_id='intent', plan_identity='plan', catalog_identity='catalog', binding_id='binding')
    result = RunResult(run_id='run', action_id='command.value.encode', binding=binding,
                       error_catalog=standard_error_catalog(), outcome='unknown', outputs={}, diagnostics=(),
                       scopes={}, effects={}, effect_ids=(), unresolved_effect_ids=(), resources={}, failure_refs=(),
                       diagnostics_omitted_count=0, accepted_keys=(), accepted_uses={}, release=lambda: None)
    with pytest.raises(ExecutionFailure) as caught:
        result.require()
    assert caught.value.code == 'execution.result_unsuccessful'
    assert caught.value.outcome == 'unknown'
