"""Repeated input and output obligations cost one evaluation per phase."""

from dataclasses import replace

from stratbox.actions.model import MethodRef
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.sdk import StrategyBox
from tests.integration.standard_routes.test_lifecycle_science import TARGET, scientific_domain, source
from tests.integration.standard_routes.test_required_qualification_reliance import strict_action


def repeated_outputs(inputs, settings, context):
    size = len(inputs['dataset'].rows)
    return {'value': size, 'other': size + 1, 'another': size + 2}


def test_duplicate_reliance_across_ports_and_outputs_stays_batched(monkeypatch):
    action = strict_action(cached=True)
    input_port, output_port = action.inputs['dataset'], action.outputs['value']
    action = replace(action,
        inputs=dict.fromkeys(('dataset', 'left', 'right'), input_port),
        outputs=dict.fromkeys(('value', 'other', 'another'), output_port),
        method=MethodRef(f'{__name__}:repeated_outputs', work_dependencies=()))
    with StrategyBox() as box:
        snapshot = box.overlay(action, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                snapshot=snapshot) as original:
            assert original.outcome == 'succeeded', original.diagnostic_codes
            reference = original.accepted_use('dataset')

        backend = box.session.store._backend
        verify, assess = backend.verify_qualification_reliance, backend.currentness
        batches, assessments = [], []

        def capture_batch(obligations, **bounds):
            if obligations:
                batches.append(len(obligations))
            return verify(obligations, **bounds)

        def capture_assessment(request):
            if request.qualification_only:
                assessments.append(request.accepted_use)
            return assess(request)

        monkeypatch.setattr(backend, 'verify_qualification_reliance', capture_batch)
        monkeypatch.setattr(backend, 'currentness', capture_assessment)
        inputs = dict.fromkeys(action.inputs, CanonicalValueRef(reference))
        for expected_batches, expected_hits in (([1, 1, 1, 3], 0), ([1, 1, 3], 1)):
            batches.clear()
            assessments.clear()
            with box.invoke(action.id, inputs=inputs, snapshot=snapshot) as result:
                assert result.outcome == 'succeeded', result.diagnostic_codes
                assert result.work_accounting.total.counts.cache_hits == expected_hits
            assert batches == expected_batches
            assert assessments == [reference] * len(expected_batches)
