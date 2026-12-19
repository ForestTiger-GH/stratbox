"""Only an exact recipient acknowledgement can settle an external attempt."""
from dataclasses import replace
from hashlib import sha256

import pytest

from stratbox.sdk import DataSpace
from stratbox.transfer import HandoffEvidence, coverage_digest


class Recipient:
    scope_id = 'recipient-a'
    atomic_batch = False
    supported_levels = frozenset(('accepted', 'delivered', 'stored'))
    token = 'empty'
    lose = None
    wrong = False

    def __init__(self):
        self.sent, self.saved = [], {}

    def precondition(self, target, member):
        return self.token

    def send(self, intent, payload):
        assert self.token == intent.expected_token
        members = []
        for name in payload.names:
            data = b''.join(payload.chunks(name))
            self.sent.append((name, data))
            members.append((name, sha256(data).hexdigest(), len(data)))
        evidence = HandoffEvidence(intent, 'receipt-' + intent.effect_id, intent.level,
                                   coverage_digest(members), sum(row[2] for row in members))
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
            host.send = lambda intent, payload: HandoffEvidence(
                intent, 'unconsumed', 'accepted', intent.coverage_digest, intent.size)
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


def test_member_conditions_and_target_side_race(tmp_path):
    from stratbox.transfer import MutationRejected

    class ConditionalRecipient(Recipient):
        def precondition(self, target, member):
            return versions[member]

        def send(self, intent, payload):
            name, = payload.names
            if intent.ordinal == 2:
                versions[name] = 'competing-write'
            if versions[name] != intent.expected_token:
                raise MutationRejected('Conditional create failed.')
            self.token = versions[name]
            evidence = super().send(intent, payload)
            versions[name] = 'stored'
            versions[None] = 'new-directory-version'
            return evidence

    host, journal = ConditionalRecipient(), tmp_path / 'journal'
    with DataSpace.open(tmp_path / 'data') as space, space.offer(_files(space)) as lease:
        versions = {name: str(ordinal) for ordinal, name in enumerate(lease.members)}
        plan = lease.plan_send(host, journal=journal, target='reports')
        assert plan.conditions == tuple((idx, name, str(idx)) for idx, name in enumerate(lease.members))
        outcome = lease.send(host, plan=plan, journal=journal)
        assert outcome.status == 'rejected' and outcome.confirmed == lease.members[:2]
        assert outcome.remaining == lease.members[2:]
        assert versions[None] == 'new-directory-version' and len(host.sent) == 2
        assert versions[lease.members[-1]] == 'competing-write'
        assert lease.plan_send(host, journal=journal, target='reports', attempt_id=plan.attempt_id) == plan


def test_atomic_batch_binds_one_condition_and_all_file_bytes(tmp_path):
    host, journal, checked = Recipient(), tmp_path / 'journal', []
    host.atomic_batch = True
    host.precondition = lambda target, member: checked.append(member) or 'empty'
    with DataSpace.open(tmp_path / 'data') as space, space.offer(_files(space)) as lease:
        plan = lease.plan_send(host, journal=journal, target='reports', level='stored')
        assert plan.conditions == ((0, None, 'empty'),)
        result = lease.send(host, plan=plan, journal=journal)
        assert checked == [None, None] and result.confirmed == lease.members
        proof = space.reconcile_transfer(host, journal=journal, attempt_id=plan.attempt_id, plan=plan)
        assert proof.value['status'] == 'stored' and proof.value['read_back'] is True
        assert proof.value['size'] == lease.size and proof.intent['count'] == 3
        assert proof.intent['plan_digest'] == plan.digest and proof.value['intent'] == proof.intent


def test_lower_ack_or_wrong_size_digest_or_id_cannot_confirm_storage(tmp_path):
    host, journal = Recipient(), tmp_path / 'journal'
    host.supported_levels = frozenset({'accepted'})
    with DataSpace.open(tmp_path / 'data') as space, space.offer(_files(space)[:1]) as lease:
        with pytest.raises(ValueError):
            lease.plan_send(host, journal=journal, target='reports', level='stored')
        assert not journal.exists()
        host.supported_levels = frozenset({'stored'})
        send, lookup = host.send, host.lookup
        for changes in ({'actual_level': 'accepted'}, {'size': 25}, {'coverage_digest': '1' * 64}):
            def wrong(intent, payload):
                evidence = replace(send(intent, payload), **changes)
                host.saved[intent.effect_id] = evidence
                return evidence

            host.send = wrong
            plan = lease.plan_send(host, journal=journal, target='reports', level='stored')
            assert lease.send(host, plan=plan, journal=journal).status == 'unknown'
            assert space.resume_transfer(host, journal=journal, plan=plan).status == 'unknown'
        host.send = send
        host.lookup = lambda intent: replace(lookup(intent), acknowledgement='another-ack')
        plan = lease.plan_send(host, journal=journal, target='reports', level='stored')
        assert lease.send(host, plan=plan, journal=journal).status == 'unknown'
        host.lookup = lambda intent: None
        assert space.resume_transfer(host, journal=journal, plan=plan).status == 'unknown'
        host.lookup = lookup
        assert space.resume_transfer(host, journal=journal, plan=plan).confirmed_level == 'stored'
        assert len(host.sent) == 4


def test_journal_and_disposable_payload_never_overlap(tmp_path):
    host, scratch = Recipient(), tmp_path / 'scratch'
    scratch.mkdir()
    with DataSpace.open(tmp_path / 'data') as space:
        files = _files(space)
        with space.export_zip(files, scratch=scratch) as lease:
            for journal in (lease.path.parent / 'journal', lease.path.parents[2] / 'other', scratch):
                with pytest.raises(ValueError):
                    lease.plan_send(host, target='reports', journal=journal)
            journal = tmp_path / 'journal'
            lease.plan_send(host, target='reports', journal=journal)
        assert (journal / 'effects.sqlite').is_file()
        with pytest.raises(ValueError), space.export_zip(files, scratch=journal):
            pytest.fail('A transfer journal hosted temporary files.')


def test_manifest_conflicts_stop_before_recipient_access(tmp_path):
    import sqlite3

    host, journal = Recipient(), tmp_path / 'journal'
    with DataSpace.open(tmp_path / 'data') as space, space.export_zip(_files(space)) as lease:
        plan = lease.plan_send(host, journal=journal, target='reports')
        with pytest.raises(ValueError):
            lease.send(host, plan=replace(plan, target='other'), journal=journal)
        with pytest.raises(ValueError):
            space.transfer_plan(host, journal=journal, target='other', attempt_id=plan.attempt_id)
        host.lose = 0
        assert lease.send(host, plan=plan, journal=journal).status == 'unknown'
        host.lookup = lambda intent: pytest.fail('Unexpected lookup on an unbound plan.')
        with sqlite3.connect(journal / 'effects.sqlite') as db:
            db.execute('UPDATE transfer_plans SET manifest=?', (b'{}',))
        with pytest.raises(ValueError):
            space.reconcile_transfer(host, journal=journal, attempt_id=plan.attempt_id)
        with pytest.raises(ValueError):
            space.resume_transfer(host, journal=journal, plan=plan)
        assert len(host.sent) == 1


def test_slow_observer_sees_durable_safe_facts_outside_the_writer_gate(tmp_path):
    from threading import Event
    import sqlite3
    from stratbox.transfer import TransferObserver

    host, journal = Recipient(), tmp_path / 'journal'
    entered, release, facts = Event(), Event(), []

    def observe(fact):
        with sqlite3.connect(journal / 'effects.sqlite') as db:
            db.execute('BEGIN IMMEDIATE')
            status, = db.execute('SELECT status FROM receipts WHERE effect_id=?', (fact.effect_id,)).fetchone()
        facts.append((fact, status))
        entered.set()
        release.wait(5)
        raise RuntimeError('Optional observer failed.')

    try:
        with DataSpace.open(tmp_path / 'data') as space, space.offer(_files(space)) as lease:
            plan = lease.plan_send(host, target='private-target', journal=journal)
            with TransferObserver(observe) as observer:
                result = lease.send(host, plan=plan, journal=journal, observer=observer)
                assert entered.wait(3) and observer.status().active
                assert result.status == 'confirmed'
                fact, status = facts[0]
                assert fact.run_id == lease.run_id and fact.selection_digest == plan.selection_digest
                assert fact.attempt_id == plan.attempt_id and fact.status == status == 'confirmed'
                assert 'private-target' not in repr(fact) and 'receipt-' not in repr(fact)
    finally:
        release.set()


@pytest.mark.parametrize('size', [0, -1, True, 16 * 1024**3 + 1])
def test_direct_transfer_provider_zip_output_is_bounded(size):
    from types import SimpleNamespace
    from stratbox.core.commands.space import archive
    from stratbox.shared.errors.failures import ExecutionFailure

    def prepare(digest, mode):
        return dict(offer_id='offer', selection_digest=digest, package_digest='1' * 64,
                    status='ready', mode=mode, count=1, input_bytes=1, output_bytes=size)

    context = SimpleNamespace(provider=lambda key: SimpleNamespace(prepare=prepare))
    with pytest.raises(ExecutionFailure):
        archive({'selection': '0' * 64}, {}, context)


def test_zip_framing_and_unexpected_staged_files_count_against_budget(tmp_path):
    from stratbox.core.formats.archives.members import ArchiveError

    scratch = tmp_path / 'scratch'
    scratch.mkdir()
    with DataSpace.open(tmp_path / 'data') as space:
        files = _files(space)
        with pytest.raises(ArchiveError), space.export_zip(files, scratch=scratch, max_scratch_bytes=3):
            pytest.fail('The archive headers exceeded the scratch budget.')

        def inject_extra_file(completed):
            if completed == len(files):
                path, = scratch.rglob('payload')
                (path / 'unexpected').write_bytes(b'extra')

        with pytest.raises(ArchiveError), space.offer(files, scratch=scratch, progress=inject_extra_file):
            pytest.fail('Unaccounted scratch data.')
        assert not list(scratch.rglob('payload'))
