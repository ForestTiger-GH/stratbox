"""Shared native work distinguishes exact source claims from equal replayed data."""
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
from stratbox.sdk import StrategyBox
from stratbox.shared.data.datasets.models import SourceDataset
from tests.integration.standard_routes.test_lifecycle_science import TARGET, scientific_domain, source

CALLS = []


def scientific_input_probe(inputs, settings, context):
    qualified = context.scientific_inputs_qualified()
    CALLS.append(qualified)
    return {'qualified': qualified}


def test_shared_scientific_input_check_partitions_qualified_and_replayed_equal_bodies():
    CALLS.clear()
    probe = CommandDefinition('command.fixture.scientific-input-probe',
        inputs={'dataset': PortContract('dataset', SourceDataset)},
        outputs={'qualified': PortContract('qualified', bool)},
        method=MethodRef(__name__ + ':scientific_input_probe', work_dependencies=()),
        reuse=ReuseContract.deterministic_work(completed=True))
    with StrategyBox() as box:
        snapshot = box.overlay(probe, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET,
                inputs={'dataset': source()}, snapshot=snapshot) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            validated_ref = validated.accepted_use('dataset')
            original = validated.output('dataset')
        with box.invoke('command.value.encode', inputs={'value': box.evidence.bind(validated_ref)},
                snapshot=snapshot) as encoded:
            assert encoded.outcome == 'succeeded', encoded.diagnostics
            encoded_ref = encoded.accepted_use('representation')
        with box.invoke('command.value.decode', inputs={'representation': box.evidence.bind(encoded_ref)},
                snapshot=snapshot) as decoded:
            assert decoded.outcome == 'succeeded', decoded.diagnostics
            replayed_ref = decoded.accepted_use('value')
            assert decoded.output('value') == original
        for reference, expected in ((validated_ref, True), (replayed_ref, False),
                                    (validated_ref, True), (replayed_ref, False)):
            with box.invoke(probe.id, inputs={'dataset': box.evidence.bind(reference)},
                    snapshot=snapshot) as checked:
                assert checked.outcome == 'succeeded', checked.diagnostics
                assert checked.output('qualified') is expected
        assert CALLS == [True, False]
        assert not box.evidence.qualifications(replayed_ref).claims


def test_shared_science_preserves_exact_and_detached_equal_nested_bindings():
    CALLS.clear()
    probe = CommandDefinition('command.fixture.scientific-collection-probe',
        inputs={'datasets': PortContract('datasets', tuple, element_types=(SourceDataset,))},
        outputs={'qualified': PortContract('qualified', bool)},
        method=MethodRef(__name__ + ':scientific_input_probe', work_dependencies=()),
        reuse=ReuseContract.deterministic_work(completed=True))
    with StrategyBox() as box:
        snapshot = box.overlay(probe, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET,
                inputs={'dataset': source()}, snapshot=snapshot) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            accepted = box.evidence.bind(validated.accepted_use('dataset'))
            detached = validated.output('dataset')
        bound = (accepted, accepted)
        mixed = (accepted, detached)
        for datasets, expected, cache_hits in ((bound, True, 0), (mixed, False, 0),
                                                (bound, True, 1), (mixed, False, 1)):
            with box.invoke(probe.id, inputs={'datasets': datasets}, snapshot=snapshot) as checked:
                assert checked.outcome == 'succeeded', checked.diagnostics
                assert checked.output('qualified') is expected
                assert checked.work_accounting.total.counts.cache_hits == cache_hits
        assert CALLS == [True, False]
