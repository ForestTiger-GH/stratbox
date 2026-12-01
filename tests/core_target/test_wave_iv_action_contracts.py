"""Selected rule competence and exact claim authority at action boundaries."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.catalog.definitions import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import CommandDefinition, CommandSpec, CalculationSpec, DomainSpec, MethodRef, PortContract
from stratbox.actions.preparation.binding import preserve_port_contract
from stratbox.actions.route.processing import processing_routes
from stratbox.shared.data.datasets.models import SourceDataset, DerivedDataset
from stratbox.shared.data.qualifications import QualificationClaim, QualificationRequirement, QualificationSubject, ScopeRef, RuleRef
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


def test_matching_candidate_claim_has_no_authority_by_itself():
    scope = ScopeRef('source', 'fixture')
    requirement = QualificationRequirement('valid_observations', scope)
    reference = AcceptedUseRef('stream', 'occurrence', 'content')
    claim = QualificationClaim('valid_observations', QualificationSubject('content', accepted_use=reference),
        scope, RuleRef('rule', 'edition'), 'basis', 'pass', ObjectRef('value.canonical', 1, 'a' * 64, 1, 'realm'))
    port = PortContract('dataset', SourceDataset, qualification_requirements=(requirement,))
    assert requirement.matches(claim)
    with pytest.raises(StratboxValueError, match='qualification.authority_required'):
        port.validate_qualifications((claim,), authority=lambda candidate: False)
    assert port.validate_qualifications((claim,), authority=lambda candidate: candidate.subject.accepted_use == reference) == (claim,)


def test_recipe_port_preserves_authored_qualification_obligation():
    requirement = QualificationRequirement('valid_observations', ScopeRef('source', 'fixture'))
    authored = PortContract('dataset', SourceDataset, qualification_requirements=(requirement,))
    narrowed = replace(authored, qualification_requirements=())
    assert preserve_port_contract(authored, narrowed).qualification_requirements == (requirement,)
    assert not authored.compatible_with(narrowed)


def test_dangling_scientific_rule_ref_is_refused_before_execution():
    specification = CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'),
        semantic_rules=(RuleRef('missing.rule', 'edition'),))
    record = CalculationSpec('fixture.calculation', {'command.calculate.change': specification})
    domain = DomainSpec('fixture', {}, {}, calculations={record.id: record})
    with pytest.raises(StratboxValueError, match='qualification.rule_unresolved'):
        catalog_snapshot(domains=DomainCatalog({domain.id: domain}))


def test_processing_routes_follow_authored_typed_edges_for_custom_action_ids():
    method = MethodRef('stratbox.core.commands.processing:processing_assess')
    origin = CommandDefinition('command.acme.input', method=method,
        outputs={'dataset': PortContract('acme.dataset', SourceDataset)},
        data_stages={'dataset': 'observations'}, action_stage='acquire')
    compute = CommandDefinition('command.acme.compute', method=method,
        inputs={'operand': PortContract('acme.dataset', SourceDataset)},
        outputs={'derived': PortContract('acme.derived', DerivedDataset)},
        data_stages={'derived': 'calculation'}, action_stage='calculate')
    opaque = CommandDefinition('command.acme.opaque', method=method,
        inputs={'unknown': PortContract('unknown')},
        outputs={'dataset': PortContract('acme.dataset', SourceDataset)},
        data_stages={'dataset': 'observations'}, action_stage='extract')
    catalog = ActionCatalog({value.id: value for value in (origin, compute, opaque)})
    routes = processing_routes(catalog)
    route = next(value for value in routes if value.action_id == compute.id)
    assert route.input_stages == ('observations',)
    assert route.input_ports == ('operand',)
    assert all(value.action_id != opaque.id for value in routes)
