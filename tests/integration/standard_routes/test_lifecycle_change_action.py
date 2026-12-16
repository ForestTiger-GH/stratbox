"""Public canonical changes preserve exact effect grants and lost-ack recovery."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from stratbox.actions.model import AccessRequirement, CommandDefinition, MethodRef, PortContract
from stratbox.core.effects.contracts import EffectGrant, EffectReceipt
from stratbox.core.runtime.grants import permits
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import ChangeObservation
from stratbox.shared.errors import StratboxValueError
from tests.integration.standard_routes.test_domain_lifecycle_qualification import _case, _accepted


def _validated_change(box):
    source, action, original, parameters, issue = _case('cbr')
    original = replace(original, metadata={'issue_id': issue})
    validated = box.invoke(action, target=source, inputs={'material': original, 'issue': issue}, parameters=parameters)
    assert validated.outcome == 'succeeded', validated.diagnostic_codes
    record = next(record for record in _accepted(box, validated.run_id) if any(
        claim.kind == 'valid_observations' for claim in record.get('qualification_claims', ())))
    use = next(use for use in record['basis_uses'] if use.kind == 'method')
    receipt = next(receipt for receipt in record['change_receipts'] if receipt[:2] == (
        use.subject_key, use.relevant_scope))
    return ChangeObservation('sdk-method-observation', 'initial_observation', use.subject_key,
        use.relevant_scope, None, use.exact_identity, record['accepted_use_ref'], datetime.now(timezone.utc), receipt[2])


def _change_facts(journal):
    return tuple(fact for fact in journal.read() if fact.kind == 'lifecycle.change_observed')


def test_public_change_action_commits_real_cbr_evidence_once():
    with StrategyBox() as box:
        change = _validated_change(box)
        first = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert first.outcome == 'succeeded', first.diagnostic_codes
        record = first.output('change')
        receipt = first.output('receipt')
        assert record.change == change and receipt.status == 'confirmed'
        assert receipt.evidence['provider_scope'] == box.session.journal.stream_id
        second = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert second.outcome == 'succeeded', second.diagnostic_codes
        assert second.output('change') == record and second.output('receipt').effect_id == receipt.effect_id
        assert len(_change_facts(box.session.journal)) == 1


def submit_other_change(inputs, settings, context):
    intended, submitted = inputs['intended'], inputs['submitted']
    provider = context.provider('lifecycle')
    scope = provider.storage_scope()
    # Bind the ordinary grant to the intended change. Only the submitted operand differs.
    effect_id = 'lifecycle:' + fingerprint((scope, intended.change_id, intended))
    receipt = context.effect('lifecycle.change', effect_id,
        lambda: provider.observe_change(submitted), resource=intended.change_id,
        intent={'change_identity': fingerprint(intended), 'provider_scope': scope})
    return {'receipt': receipt}


@pytest.mark.parametrize('replacement', ('other_id', 'other_body'))
def test_public_provider_rejects_another_change_under_the_active_grant(monkeypatch, replacement):
    with StrategyBox() as box:
        change = _validated_change(box)
        submitted = (replace(change, change_id='other-change') if replacement == 'other_id'
            else replace(change, observed_at=change.observed_at + timedelta(seconds=1)))
        action = CommandDefinition('command.fixture.lifecycle-swap',
            inputs={name: PortContract('change', ChangeObservation) for name in ('intended', 'submitted')},
            outputs={'receipt': PortContract('receipt', EffectReceipt)},
            method=MethodRef(__name__ + ':submit_other_change'),
            required_providers=frozenset(('lifecycle',)), effects=frozenset(('lifecycle.change',)),
            access_requirements=(AccessRequirement('lifecycle', 'storage_scope'),))
        snapshot = box.overlay(action)
        calls = []
        original = box.session.store._backend.observe_change
        def observe(*args, **kwargs):
            calls.append(args[0])
            return original(*args, **kwargs)
        monkeypatch.setattr(box.session.store._backend, 'observe_change', observe)
        result = box.invoke(action.id, inputs={'intended': change, 'submitted': submitted}, snapshot=snapshot)
        assert result.outcome == 'unknown', result.diagnostic_codes
        assert 'effect.identity_conflict' in result.diagnostic_codes
        assert 'internal.error' not in result.diagnostic_codes
        assert not calls and not _change_facts(box.session.journal)


def test_lifecycle_grant_rejects_wrong_kind_and_missing_resource():
    with StrategyBox() as box:
        change = _validated_change(box)
        class Provider:
            def storage_scope(self):
                return box.session.journal.stream_id
        intent = {'change_identity': fingerprint(change), 'provider_scope': box.session.journal.stream_id}
        wrong_kind = EffectGrant('effect', 'storage.write', 'lease', change.change_id, intent)
        no_resource = EffectGrant('effect', 'lifecycle.change', 'lease', None, intent)
        assert not permits(wrong_kind, 'lifecycle', 'observe_change', (change,), {}, Provider())
        assert not permits(no_resource, 'lifecycle', 'observe_change', (change,), {}, Provider())


def test_lost_change_acknowledgement_reconciles_exact_record_without_resubmitting(monkeypatch):
    with StrategyBox() as box:
        change = _validated_change(box)
        journal = box.session.store
        original = journal._backend.observe_change
        calls = []
        def lose_after_commit(submitted, **kwargs):
            calls.append(submitted)
            result = original(submitted, **kwargs)
            if len(calls) == 1:
                raise OSError('canonical mutation committed; acknowledgement lost')
            return result
        monkeypatch.setattr(journal._backend, 'observe_change', lose_after_commit)
        first = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert first.outcome == 'unknown', first.diagnostic_codes
        previous, = first.effects.values()
        assert previous.status == 'unknown' and len(calls) == 1
        canonical = journal.lifecycle.resolve_change(change)
        second = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert second.outcome == 'succeeded', second.diagnostic_codes
        assert second.output('change') == canonical
        receipt = second.output('receipt')
        assert receipt.status == 'confirmed' and receipt.effect_id == previous.effect_id
        assert receipt.evidence['provider_scope'] == journal.journal.stream_id
        assert receipt.evidence['intent_identity'] == fingerprint(previous.intent)
        assert len(calls) == 1 and len(_change_facts(journal.journal)) == 1
        altered = replace(change, observed_at=change.observed_at + timedelta(seconds=1))
        with pytest.raises(StratboxValueError, match='evidence.commit_conflict'):
            journal.lifecycle.resolve_change(altered)
        rejected = box.invoke('command.lifecycle.observe_change', inputs={'change': altered})
        assert rejected.outcome == 'unknown', rejected.diagnostic_codes
        assert 'evidence.commit_conflict' in rejected.diagnostic_codes
        assert len(_change_facts(journal.journal)) == 1


def test_real_cbr_source_revision_reaches_scientific_dependents_through_public_actions(tmp_path):
    from hashlib import sha256
    from io import BytesIO
    from zipfile import ZipFile, ZipInfo
    from stratbox.core.network.contracts import HttpResponse
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.shared.data.lifecycle import CurrentnessRequest, ImpactRequest
    from stratbox.shared.data.qualifications import ScopeRef
    from tests.unit.macrobanks.cbr_forms.support import character_dbf
    source_id, issue = 'cbr.reporting_forms.f102', '2026-04-01'
    scope = ScopeRef('source', source_id)
    def archive(value):
        output = BytesIO()
        with ZipFile(output, 'w') as package:
            package.writestr(ZipInfo('form102.dbf', date_time=(2026, 4, 1, 0, 0, 0)),
                character_dbf(('REGN', 'CODE', 'SIM_ITOGO'), (('1000', '11101', value),)))
        return output.getvalue()
    class HTTP:
        data = archive('100.0000')
        calls = 0
        def fetch(self, request):
            self.calls += 1
            return HttpResponse(200, self.data, {'content-type': 'application/zip'},
                datetime.now(timezone.utc), 'https://www.cbr.ru/',
                target_sha256=sha256(request.url.encode()).hexdigest())
    http = HTTP()
    journal_directory, state_file = tmp_path / 'journal', tmp_path / 'state.sqlite'
    with StateEvidenceStore.open(journal_directory) as journal, SQLiteSourceState(state_file) as state, StrategyBox(
            store=journal, providers={'http': http, 'source_state': state}) as box:
        def acquire():
            identified = box.invoke('operation.material.acquire_http', target=source_id,
                inputs={'query': {'issue_id': issue, 'format': 'zip'}})
            assert identified.outcome == 'succeeded', identified.diagnostic_codes
            assert box.evidence.qualifications(identified.accepted_use('material')).claims
            return identified
        original = acquire()
        original_reference = original.accepted_use('material')
        result = box.invoke('operation.series.extract_archive', target=source_id,
            inputs={'material': original.output('material'), 'issue': issue}, parameters={'format': 'zip'})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        scientific_reference = result.accepted_use('dataset')
        assert any(claim.kind == 'valid_observations' for claim in box.evidence.qualifications(scientific_reference).claims)
        scientific_data = result.output('dataset')
        assert str(scientific_data.rows[0]['value']) == '100.0000'
        before = box.evidence.currentness(CurrentnessRequest(scientific_reference, scope,
            box.evidence.knowledge_cut(), datetime.now(timezone.utc)))
        assert before.status == 'current' and before.complete, before
        http.data = archive('150.0000')
        revised = acquire()
        candidate = revised.accepted_use('material')
        assert candidate.value_identity != original_reference.value_identity and http.calls == 2
        unclosed = box.evidence.currentness(CurrentnessRequest(scientific_reference, scope,
            box.evidence.knowledge_cut(), datetime.now(timezone.utc)))
        before_builder = box.evidence.knowledge_cut()
        automatic = box.evidence.source_change(original_reference, candidate)
        assert box.evidence.source_change(original_reference, candidate) == automatic
        change = box.evidence.source_change(original_reference, candidate, observed_at=datetime.now(timezone.utc))
        assert box.evidence.knowledge_cut() == before_builder
        assert change.kind == 'source_revision_observed' and change.evidence == candidate
        assert change.previous_evidence == original_reference
        committed = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert committed.outcome == 'succeeded', committed.diagnostic_codes
        cut = box.evidence.knowledge_cut()
        latest = box.evidence.currentness(CurrentnessRequest(scientific_reference, scope, cut,
            datetime.now(timezone.utc)))
        pinned = box.evidence.currentness(CurrentnessRequest(scientific_reference, scope, cut,
            datetime.now(timezone.utc), policy='pinned'))
        assert latest.status == 'stale' and latest.complete, latest
        assert pinned.status == 'historical' and pinned.complete, pinned
        current_candidate = box.evidence.currentness(CurrentnessRequest(candidate, scope, cut,
            datetime.now(timezone.utc)))
        impact = box.evidence.impact(ImpactRequest(change.change_id, cut, max_bytes=16*1024**2))
        members = {member.accepted_use: member for member in impact.affected}
        assert impact.complete and original_reference in members and scientific_reference in members, impact
        assert candidate not in members
        assert box.evidence.value(scientific_reference) == result.output('dataset')
        assert len(_change_facts(box.session.journal)) == 1
        with pytest.raises(StratboxValueError, match='source.change_order_unproved'):
            box.evidence.source_change(candidate, original_reference, observed_at=datetime.now(timezone.utc))
        false_reversal = replace(change, change_id='false-source-reversal',
            previous_identity=change.candidate_identity, candidate_identity=change.previous_identity,
            evidence=original_reference, previous_evidence=candidate, observed_at=datetime.now(timezone.utc))
        rejected_reversal = box.invoke('command.lifecycle.observe_change', inputs={'change': false_reversal})
        assert rejected_reversal.outcome in {'failed', 'unknown'}, rejected_reversal.diagnostic_codes
        assert 'evidence.authority_query_invalid' in rejected_reversal.diagnostic_codes
        assert len(_change_facts(box.session.journal)) == 1
        http.data = archive('100.0000')
        reobserved = acquire()
        reversion_reference = reobserved.accepted_use('material')
        assert reversion_reference != original_reference and http.calls == 3
        reversion = box.evidence.source_change(candidate, reversion_reference)
        reverted = box.invoke('command.lifecycle.observe_change', inputs={'change': reversion})
        assert reverted.outcome == 'succeeded', reverted.diagnostic_codes
        assert len(_change_facts(box.session.journal)) == 2
        restored_head = box.evidence.currentness(CurrentnessRequest(scientific_reference, scope,
            box.evidence.knowledge_cut(), datetime.now(timezone.utc)))
        assert restored_head.status == 'current' and restored_head.complete, restored_head
        # A controlled negative reviewer fixture revokes the exact competent
        # attribution rule. It supplies no source-byte revision authority.
        from tests.integration.standard_routes.test_required_qualification_reliance import negative_qualification
        candidate_claim = next(claim for claim in box.evidence.qualifications(candidate).claims
            if claim.kind == 'source_attribution')
        negative_qualification(box.session.store, candidate_claim, 'fail')
        with pytest.raises(StratboxValueError, match='source.change_qualification_unproved'):
            box.evidence.source_change(original_reference, candidate, observed_at=datetime.now(timezone.utc))
        assert unclosed.status in {'unknown', 'disputed'}, unclosed
        assert current_candidate.status == 'current' and current_candidate.complete, (current_candidate.status, current_candidate.reasons)

    with StateEvidenceStore.open(journal_directory) as journal, SQLiteSourceState(state_file) as state, StrategyBox(
            store=journal, providers={'source_state': state}) as reopened:
        assert reopened.evidence.value(scientific_reference) == scientific_data
        assert journal.lifecycle.resolve_change(change).change == change
        assert any(claim.kind == 'valid_observations' for claim in reopened.evidence.qualifications(scientific_reference).claims)
        assert http.calls == 3
