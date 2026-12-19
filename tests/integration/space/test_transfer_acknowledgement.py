"""Only an exact recipient acknowledgement can settle an external attempt."""
from dataclasses import replace

import pytest

from stratbox.sdk import DataSpace
from stratbox.shared.data.space.transfer import HandoffEvidence


class Recipient:
    scope_id = 'recipient-a'
    atomic_batch = False
    token = 'empty'
    lose = None
    wrong = False

    def __init__(self):
        self.sent, self.saved = [], {}

    def precondition(self, target):
        return self.token

    def send(self, intent, payload):
        assert self.token == intent.expected_token
        for name in payload.names:
            self.sent.append((name, b''.join(payload.chunks(name))))
        evidence = HandoffEvidence(intent, 'receipt-' + intent.effect_id)
        self.saved[intent.effect_id] = evidence
        if intent.ordinal == self.lose:
            raise TimeoutError('Lost acknowledgement.')
        return evidence

    def lookup(self, intent):
        saved = self.saved.get(intent.effect_id)
        if saved and self.wrong:
            return replace(saved, intent=replace(intent, target='unrelated'))
        return saved


def _files(space):
    return tuple(space.capture('fns.sme', '2026-0' + day + '-10', day.encode(),
                               filename=day + '.json')[0] for day in '123')


def test_changed_destination_and_unknown_attempt(tmp_path):
    host, journal = Recipient(), tmp_path / 'journal'
    with DataSpace.open(tmp_path / 'data', mode='offline') as space:
        with space.offer(_files(space)) as transfer:
            plan = transfer.plan_send(host, target='box', journal=journal)
            with pytest.raises(ValueError):
                transfer.send(host, plan=plan, journal=tmp_path / 'other')
            host.token = 'occupied'
            denied = transfer.send(host, plan=plan, journal=journal)
            assert denied.status == 'rejected' and host.sent == []
            host.token, host.lose = 'empty', 0
            interrupted = transfer.send(host, plan=plan, journal=journal)
            assert interrupted.status == 'unknown'
            assert interrupted.remaining == transfer.members
            host.wrong = True
            unresolved = transfer.send(host, plan=plan, journal=journal)
            assert unresolved.status == 'unknown' and len(host.sent) == 1
            host.wrong = False
            recovered = transfer.send(host, plan=plan, journal=journal)
            assert recovered.status == 'confirmed' and not recovered.remaining
            assert recovered.confirmed == transfer.members and len(host.sent) == 3
            assert transfer.send(host, plan=plan, journal=journal) == recovered
            assert len(host.sent) == 3


def test_resume_delivery_without_rebuild(tmp_path):
    root, journal, host = tmp_path / 'data', tmp_path / 'journal', Recipient()
    host.lose = 1
    with DataSpace.open(root) as space:
        selected = space.freeze(_files(space))
        with space.offer(selected) as transfer:
            plan = transfer.plan_send(host, target='box', journal=journal, level='stored')
            failed = transfer.send(host, plan=plan, journal=journal)
            assert failed.confirmed == transfer.members[:1]
            assert failed.remaining == transfer.members[1:]
        assert len(host.sent) == 2
    with DataSpace.read_only(root) as reader:
        proof = reader.reconcile_transfer(host, journal=journal, attempt_id=plan.attempt_id, ordinal=1)
        assert proof.status == 'confirmed' and len(host.sent) == 2
        with reader.offer(selected) as again:
            assert again.descriptor.offer_id != transfer.descriptor.offer_id
            restored = again.send(host, plan=plan, journal=journal)
            assert restored.confirmed == again.members
            assert restored.status == 'confirmed' and len(host.sent) == 3
            assert [name for name, body in host.sent] == list(again.members)


def test_lease_identity_is_independent_of_attempt_identity(tmp_path):
    host, journal = Recipient(), tmp_path / 'journal'
    host.atomic_batch = True
    with DataSpace.open(tmp_path / 'data') as space:
        files = _files(space)
        with space.export_zip(files) as first:
            plan = first.plan_send(host, target='box', journal=journal)
            with pytest.raises(ValueError):
                first.send(host, plan=plan, journal=space.root / 'journal')
            assert first.send(host, plan=plan, journal=journal).status == 'confirmed'
        with space.export_zip(files[:1]) as different:
            assert different.path.name == first.path.name
            with pytest.raises(ValueError):
                different.send(host, plan=plan, journal=journal)
        with space.export_zip(files) as second:
            assert second.send(host, plan=plan, journal=journal).status == 'confirmed'
            assert len(host.sent) == 1
            fresh = second.plan_send(host, target='box', journal=journal)
            assert fresh.attempt_id != plan.attempt_id
            assert second.send(host, plan=fresh, journal=journal).status == 'confirmed'
            assert len(host.sent) == 2


def test_false_confirmation_or_foreign_receipt_cannot_settle(tmp_path):
    host, journal = Recipient(), tmp_path / 'journal'
    host.atomic_batch = True
    with DataSpace.open(tmp_path / 'data') as space:
        with space.offer(_files(space)) as transfer:
            host.send = lambda intent, payload: HandoffEvidence(intent, 'unconsumed')
            plan = transfer.plan_send(host, target='box', journal=journal)
            outcome = transfer.send(host, plan=plan, journal=journal)
            assert outcome.status == 'unknown' and not outcome.confirmed
            host.send = lambda intent, payload: pytest.fail('A retry must start with lookup.')
            host.lookup = lambda intent: {'status': 'confirmed'}
            receipt = space.reconcile_transfer(host, journal=journal, attempt_id=plan.attempt_id)
            assert receipt.status == 'unknown'
            host.scope_id = 'other'
            with pytest.raises(ValueError):
                space.reconcile_transfer(host, journal=journal, attempt_id=plan.attempt_id)
