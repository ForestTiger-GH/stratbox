"""Reliance checks also protect outcomes without a canonical value record."""
from dataclasses import replace
from threading import Event

import pytest

from tests.integration.standard_routes.test_lifecycle_science import TARGET, scientific_domain, source
from tests.integration.standard_routes.test_required_qualification_reliance import negative_qualification, strict_action
from stratbox.actions.model import MethodRef, ParameterContract, PortContract
from stratbox.core.execution.contracts import CommandCompletion
from stratbox.sdk import StrategyBox


def reliance_candidate(inputs, settings, context):
    output = context.parameters['output']
    if output == 'empty':
        return {}
    if output == 'session_only':
        return {'value': object()}
    if output == 'two_members':
        return {'value': 1, 'other': object()}
    if output == 'unknown':
        def lose_reply():
            raise OSError('fixture effect reply lost')

        context.effect('storage.write', 'reliance-effect', lose_reply, resource='fixture')
    return CommandCompletion({'value': 1}, 'failed')


@pytest.fixture
def qualified_candidate():
    with StrategyBox() as box:
        work = replace(strict_action(), method=MethodRef(__name__ + ':reliance_candidate'),
            outputs={'value': PortContract('value', required=False,
                outcomes=frozenset({'succeeded', 'failed', 'unknown'})),
                'other': PortContract('value', required=False)},
            parameters={'output': ParameterContract(str)}, effects=frozenset({'storage.write'}))
        snapshot = box.overlay(work, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                snapshot=snapshot) as original:
            assert original.outcome == 'succeeded', original.diagnostic_codes
            reference = original.accepted_use('dataset')
        claim, = box.evidence.qualifications(reference).claims

        def submit(output):
            return box.submit(work.id, inputs={'dataset': reference}, parameters={'output': output},
                snapshot=snapshot)

        yield box.session.store, reference, claim, submit


def candidate_groups(journal, run_id):
    return tuple(fact for fact in journal.journal.read(run_id=run_id)
        if fact.kind in {'acceptance.committed', 'output.reported'})


@pytest.mark.parametrize(('output', 'prior_kind', 'final_outcome'), (
    ('empty', None, 'failed'),
    ('reported', 'output.reported', 'failed'),
    ('unknown', 'output.reported', 'unknown'),
))
def test_preparation_rechecks_without_an_accepted_member(qualified_candidate, monkeypatch,
        output, prior_kind, final_outcome):
    journal, reference, claim, submit = qualified_candidate
    with submit(output).result(5) as prior:
        assert prior.outcome == ('succeeded' if output == 'empty' else final_outcome)
        groups = candidate_groups(journal, prior.run_id)
        assert tuple(fact.kind for fact in groups) == ((prior_kind,) if prior_kind else ())
    verify = journal.evidence.verify_qualification_reliance
    checks = []

    def invalidate_on_preparation(required):
        checks.append(required)
        if len(checks) == 3:
            negative_qualification(journal, claim, 'fail')
        return verify(required)

    monkeypatch.setattr(journal.evidence, 'verify_qualification_reliance', invalidate_on_preparation)
    with submit(output).result(5) as result:
        assert result.outcome == final_outcome, result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not result.outputs and not candidate_groups(journal, result.run_id)
        if output == 'unknown':
            assert result.effects['reliance-effect'].status == 'unknown'
    assert len(checks) == 3 and checks[0] == checks[1] == checks[2]
    assert checks[2][0][0] == reference
    assert not journal._backend._prepared


def test_session_only_member_passes_reliance_to_the_atomic_writer(qualified_candidate, monkeypatch):
    journal, reference, claim, submit = qualified_candidate
    with submit('session_only').result(5) as first:
        assert first.outcome == 'succeeded', first.diagnostic_codes
        group, = candidate_groups(journal, first.run_id)
        member, = journal.evidence.acceptance_records(group)
        assert member['payload_status'] == 'session_only' and 'accepted_value_id' not in member
        assert member['required_input_qualifications'][0][0] == reference

    commit = journal._backend.commit_acceptance
    attempted = []

    def revoke_before_commit(**kwargs):
        if kwargs.get('command_id') == group.command_id:
            item, = kwargs['records']
            attempted.append(item)
            negative_qualification(journal, claim, 'fail')
        return commit(**kwargs)

    monkeypatch.setattr(journal._backend, 'commit_acceptance', revoke_before_commit)
    with submit('session_only').result(5) as result:
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not result.outputs and not candidate_groups(journal, result.run_id)
    item, = attempted
    assert item['required_input_qualifications'] == member['required_input_qualifications']
    assert not journal._backend._prepared


def test_serialized_group_limit_counts_session_only_members_before_commit(qualified_candidate, monkeypatch):
    from stratbox.core.execution.acceptance import engine

    journal, _, _, submit = qualified_candidate
    monkeypatch.setattr(engine, 'MAX_RELIANCE_OBLIGATIONS', 1)
    with submit('two_members').result(5) as result:
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert 'journal.publication_failed' not in result.diagnostic_codes
        assert not candidate_groups(journal, result.run_id)


def test_cancellation_during_a_refused_preparation_recheck(qualified_candidate, monkeypatch):
    journal, _, claim, submit = qualified_candidate
    entered, resume = Event(), Event()
    verify = journal.evidence.verify_qualification_reliance
    checks = []

    def gated_recheck(required):
        checks.append(required)
        if len(checks) == 3:
            entered.set()
            assert resume.wait(5)
        return verify(required)

    monkeypatch.setattr(journal.evidence, 'verify_qualification_reliance', gated_recheck)
    handle = submit('session_only')
    try:
        assert entered.wait(5)
        assert handle.cancel()
        negative_qualification(journal, claim, 'fail')
    finally:
        resume.set()
    with handle.result(5) as result:
        assert result.outcome == 'cancelled', result.diagnostic_codes
        assert 'qualification.authority_required' not in result.diagnostic_codes
        assert not candidate_groups(journal, result.run_id)
    assert not journal._backend._prepared
