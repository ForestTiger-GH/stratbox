"""Select exact input obligations and use the canonical batch's own cut."""
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from stratbox.actions.model import PortContract
from stratbox.core.execution.acceptance.index import AcceptedSnapshot
from stratbox.core.execution.admission.reliance import InputReliance, InputRelianceAdmission
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.qualifications import (
    QualificationClaim, QualificationRequirement, QualificationSubject, RuleRef, ScopeRef,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


def test_each_exact_requirement_survives_but_identical_obligations_share_one_read():
    value = SourceDataset('fixture.source', ())
    identity = value.identity
    reference = AcceptedUseRef('stream', 'occurrence', identity)
    scope = ScopeRef('dataset', 'fixture.source', ('table-a', 'table-b'))
    rule = RuleRef('fixture.rule', 'v1')
    claim = QualificationClaim('valid_observations', QualificationSubject(identity, accepted_use=reference),
        scope, rule, 'basis', 'conditional', ObjectRef('proof.fixture', 1, '1' * 64, 10, 'stream'),
        ('estimated',))
    exact = QualificationRequirement(claim.kind, scope, rule, ('conditional',), ('estimated',))
    requirements = (
        exact,
        replace(exact, scope=replace(scope, members=('table-a',))),
        replace(exact, rule=None),
        replace(exact, allowed_outcomes=('conditional', 'pass')),
        replace(exact, permitted_assumptions=('estimated', 'adjusted')),
    )
    record = {'id': reference.accepted_value_id, 'value_identity': identity, 'accepted_use_ref': reference,
        'qualification_claims': (claim,), 'source_uses': (), 'source_use_ids': (), 'trusted_source_use_ids': ()}
    inputs = {'left': value, 'right': value, 'unqualified': SourceDataset('fixture.other', ())}
    snapshot = AcceptedSnapshot({'left': (record,), 'right': (record,)}, {}, frozenset(),
        qualification_bindings={'left': {(): (record,)}, 'right': {(): (record,)}})
    port = PortContract('dataset', SourceDataset, qualification_requirements=requirements)
    command = SimpleNamespace(inputs={'left': port, 'right': port, 'optional': replace(port, required=False)},
        settings={'semantic_profile': 'scientific', 'permitted_assumptions': ('estimated',)})
    early, late = KnowledgeCut('stream', 10, 0), KnowledgeCut('stream', 11, 0)
    reader = SimpleNamespace(stream_id='stream', knowledge_cut=Mock(),
        verify_qualification_reliance=Mock(side_effect=(early, late)))
    admission = InputRelianceAdmission(values=SimpleNamespace(identity=lambda item: item.identity), evidence=reader)

    reliance = admission.prepare(command, inputs, snapshot)
    expected = tuple((reference, item, item.permitted_assumptions) for item in requirements)
    assert reliance.declared == expected * 2
    assert reliance.scientific == expected[:1]
    assert reliance.obligations == expected
    assert admission.admit(reliance) is early
    reader.verify_qualification_reliance.assert_called_once_with(expected)
    assert admission.recheck(reliance.obligations) is None
    assert [call.args for call in reader.verify_qualification_reliance.call_args_list] == [(expected,), (expected,)]
    reader.knowledge_cut.assert_not_called()


def test_empty_package_does_not_read_currentness_and_keeps_the_ordinary_cut():
    cut = KnowledgeCut('stream', 10, 1)
    reader = SimpleNamespace(stream_id='stream', knowledge_cut=Mock(return_value=cut),
        verify_qualification_reliance=Mock())
    admission = InputRelianceAdmission(values=None, evidence=reader)

    assert admission.admit(InputReliance((), ())) is cut
    assert admission.recheck(()) is None
    reader.knowledge_cut.assert_called_once_with()
    reader.verify_qualification_reliance.assert_not_called()


def test_port_selection_cannot_transfer_a_claim_between_equal_occurrences():
    value = SourceDataset('fixture.source', ())
    identity = value.identity
    original = AcceptedUseRef('stream', 'old', identity)
    actual = replace(original, accepted_value_id='new')
    scope = ScopeRef('dataset', 'fixture.source')
    claim = QualificationClaim('valid_observations', QualificationSubject(identity, accepted_use=original),
        scope, RuleRef('fixture.rule', 'v1'), 'basis', 'pass',
        ObjectRef('proof.fixture', 1, '1' * 64, 10, 'stream'))
    record = {'id': 'new', 'value_identity': identity, 'accepted_use_ref': actual, 'qualification_claims': (claim,)}
    snapshot = AcceptedSnapshot({'dataset': (record,)}, {}, frozenset(),
        qualification_bindings={'dataset': {(): (record,)}})
    port = PortContract('dataset', SourceDataset, qualification_requirements=(QualificationRequirement(claim.kind, scope),))
    command = SimpleNamespace(inputs={'dataset': port}, settings={})
    reader = SimpleNamespace(stream_id='stream', verify_qualification_reliance=Mock())
    admission = InputRelianceAdmission(values=SimpleNamespace(identity=lambda item: item.identity), evidence=reader)

    with pytest.raises(StratboxValueError, match='qualification.authority_required'):
        admission.prepare(command, {'dataset': value}, snapshot)
    reader.verify_qualification_reliance.assert_not_called()
