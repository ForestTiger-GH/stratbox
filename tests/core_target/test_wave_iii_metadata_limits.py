"""Canonical metadata has its own finite lifetime, including tombstones."""
import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.state_evidence import AcceptedUseRef


def _consume_and_prune(journal, fact):
    journal.journal.acknowledge('metadata-audit', journal.journal.read_page(after=fact.sequence - 1))
    journal.journal.prune(fact.sequence)


@pytest.mark.parametrize('mode', ('empty', 'reported', 'forwarded'))
def test_group_capacity_counts_no_new_acceptance_and_retired_tombstones(mode):
    with StateEvidenceStore.memory(capacity=1, max_accepted_uses=1, max_acceptance_groups=3) as journal:
        journal.journal.register_consumer('metadata-audit')
        records = ()
        if mode == 'forwarded':
            original = {'accepted_value_id': 'original', 'value_identity': 'value',
                'producer_action_id': 'command.fixture', 'producer_authority': 'none',
                'output_role': 'data', 'output_disposition': 'accepted'}
            fact = journal.acceptance.commit_acceptance(commit_id='origin', records=(original,), run_id='same-run')
            _consume_and_prune(journal, fact)
            records = ({**original, 'forwarded': True,
                'accepted_use_ref': AcceptedUseRef(journal.journal.stream_id, 'original', 'value')},)
        kind = 'output.reported' if mode == 'reported' else 'acceptance.committed'
        commits = []
        while journal.usage()['acceptance_groups'] < 3:
            identity = 'group-' + str(len(commits))
            fact = journal.acceptance.commit_acceptance(commit_id=identity, records=records, run_id='same-run', kind=kind)
            commits.append((identity, fact))
            _consume_and_prune(journal, fact)
        before = journal.usage()
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.acceptance.commit_acceptance(commit_id='overflow', records=records, run_id='new-run', kind=kind)
        assert journal.usage() == before
        for identity, _ in commits:
            assert journal.retire_group(identity)
        journal.collect_objects(limit=100)
        assert journal.usage()['acceptance_groups'] == 3
        assert journal.usage()['acceptance_groups_retired'] == len(commits)
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.acceptance.commit_acceptance(commit_id='after-retirement', records=records, run_id='same-run', kind=kind)
        # Exact repeated commitments remain resolvable when every slot is full.
        identity, fact = commits[-1]
        assert journal.acceptance.commit_acceptance(commit_id=identity, records=records, run_id='same-run', kind=kind) == fact
        journal.validate_integrity()


def test_group_capacity_survives_checkpoint_and_bounds_suffix_import(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'live', max_acceptance_groups=2) as live:
        live.acceptance.commit_acceptance(commit_id='first', records=(), run_id='same-run')
        live.export_checkpoint(tmp_path / 'saved')
        assert live.recovery_metadata()['limits']['max_acceptance_groups'] == 2
        live.acceptance.commit_acceptance(commit_id='second', records=(), run_id='same-run')
        with StateEvidenceStore.open(tmp_path / 'saved', max_acceptance_groups=1) as pending:
            before = pending.recovery_metadata()
            objects = dict(pending._backend.objects._sizes)
            with pytest.raises(RuntimeError, match='capacity_exhausted'):
                pending.import_suffix(live, after=1)
            assert pending.recovery_metadata() == before
            assert pending._backend.objects._sizes == objects
            assert pending.usage()['acceptance_groups'] == 1
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            with StateEvidenceStore.checkpoint_view(tmp_path / 'live', immutable=False, max_acceptance_groups=1) as view:
                view.validate_integrity()


@pytest.mark.parametrize('limit', (0, -1, True, '10'))
def test_group_limit_is_a_positive_finite_integer(limit):
    with pytest.raises(ValueError, match='invalid_limits'):
        StateEvidenceStore.memory(max_acceptance_groups=limit)


def _certified(identity, certificates=('certificate',), **extra):
    return {'accepted_value_id': identity, 'value_identity': 'value-' + identity,
        'producer_action_id': 'command.fixture.validate', 'producer_authority': 'validation',
        'certificate_ids': certificates, 'output_role': 'data', 'output_disposition': 'accepted', **extra}


def test_authority_capacity_is_reserved_before_any_cas_publication_and_retirement_releases_rows():
    with StateEvidenceStore.memory(max_authority_rows=1, max_accepted_uses=2) as journal:
        journal.journal.register_consumer('metadata-audit')
        before = journal.usage()
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.acceptance.commit_acceptance(commit_id='too-wide', run_id='audit',
                records=(_certified('too-wide', ('first', 'second')),))
        assert journal.usage() == before
        fact = journal.acceptance.commit_acceptance(commit_id='first', run_id='audit', records=(_certified('first'),))
        _consume_and_prune(journal, fact)
        assert journal.usage()['authority_rows'] == 1
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.acceptance.commit_acceptance(commit_id='second', run_id='audit', records=(_certified('second'),))
        journal.retire_accepted((AcceptedUseRef(journal.journal.stream_id, 'first', 'value-first'),))
        usage = journal.usage()
        assert usage['authority_rows'] == usage['accepted_uses'] == 0
        assert usage['accepted_uses_total'] == usage['accepted_uses_retired'] == 1
        journal.acceptance.commit_acceptance(commit_id='second', run_id='audit', records=(_certified('second'),))
        assert journal.usage()['authority_rows'] == 1


def test_physical_ledger_page_budget_rolls_back_a_canonical_commit():
    with StateEvidenceStore.memory() as probe:
        base = probe.usage()['ledger_bytes']
        page_size = probe._backend._db.execute('PRAGMA page_size').fetchone()[0]
    with StateEvidenceStore.memory(max_ledger_bytes=base + page_size) as journal:
        before = journal.recovery_metadata()
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.acceptance.commit_acceptance(commit_id='large-metadata', run_id='audit', records=(
                _certified('large', producer_action_id='x' * (page_size * 8)),))
        assert journal.recovery_metadata() == before
        assert journal.usage()['accepted_uses_total'] == 0
        assert journal.usage()['acceptance_groups'] == 0
        assert journal.usage()['authority_rows'] == 0
        assert journal.usage()['ledger_bytes'] <= base + page_size
        journal.validate_integrity()
        # A rejected allocation does not poison the existing writer or horizon.
        assert journal.journal.append(kind='fixture', run_id='small').sequence == 1


@pytest.mark.parametrize('config', (
    {'capacity': 1}, {'max_bytes': 1}, {'max_record_bytes': 1}, {'max_accepted_uses': 1},
    {'max_edges': 1}, {'max_authority_rows': 1}, {'max_acceptance_groups': 1}, {'max_ledger_bytes': 1},
))
def test_reopen_cannot_claim_limits_below_the_existing_canonical_cut(tmp_path, config):
    with StateEvidenceStore.open(tmp_path / 'owner') as journal:
        first = _certified('first')
        journal.acceptance.commit_acceptance(commit_id='first', run_id='audit', records=(first,))
        one = AcceptedUseRef(journal.journal.stream_id, 'first', 'value-first')
        journal.acceptance.commit_acceptance(commit_id='second', run_id='audit',
            records=(_certified('second', dependency_uses=(one,)),))
        two = AcceptedUseRef(journal.journal.stream_id, 'second', 'value-second')
        journal.acceptance.commit_acceptance(commit_id='third', run_id='audit',
            records=(_certified('third', dependency_uses=(one, two)),))
    with pytest.raises(RuntimeError, match='capacity_exhausted'):
        with StateEvidenceStore.checkpoint_view(tmp_path / 'owner', immutable=False, **config):
            pytest.fail('A checkpoint view admitted limits below the canonical cut')
    with pytest.raises(RuntimeError, match='capacity_exhausted'):
        StateEvidenceStore.open(tmp_path / 'owner', **config)
    with StateEvidenceStore.open(tmp_path / 'owner') as reopened:
        reopened.validate_integrity()
        assert reopened.journal.checkpoint().tail == 3


def test_suffix_authority_quota_rejects_before_copying_any_new_objects(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'live', max_authority_rows=2) as live:
        live.acceptance.commit_acceptance(commit_id='first', run_id='audit', records=(_certified('first'),))
        live.export_checkpoint(tmp_path / 'saved')
        live.acceptance.commit_acceptance(commit_id='second', run_id='audit', records=(_certified('second'),))
        with StateEvidenceStore.open(tmp_path / 'saved', max_authority_rows=1) as pending:
            before = pending.recovery_metadata()
            objects = dict(pending._backend.objects._sizes)
            with pytest.raises(RuntimeError, match='capacity_exhausted'):
                pending.import_suffix(live, after=1)
            assert pending.recovery_metadata() == before
            assert pending._backend.objects._sizes == objects
            pending.validate_integrity()


def test_suffix_physical_quota_rolls_back_new_rows_and_preserves_prior_authority(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'live') as live:
        live.acceptance.commit_acceptance(commit_id='first', run_id='audit', records=(_certified('first'),))
        live.export_checkpoint(tmp_path / 'saved')
        base = live.usage()['ledger_bytes']
        page_size = live._backend._db.execute('PRAGMA page_size').fetchone()[0]
        live.acceptance.commit_acceptance(commit_id='second', run_id='audit', records=(
            _certified('second', producer_action_id='x' * (page_size * 16)),))
        with StateEvidenceStore.open(tmp_path / 'saved', max_ledger_bytes=base + page_size) as pending:
            before = pending.recovery_metadata()
            with pytest.raises(RuntimeError, match='capacity_exhausted'):
                pending.import_suffix(live, after=1)
            assert pending.recovery_metadata() == before
            assert pending.usage()['accepted_uses_total'] == pending.usage()['authority_rows'] == 1
            assert pending.evidence.accepted_record(AcceptedUseRef(pending.journal.stream_id, 'first', 'value-first'))['accepted_value_id'] == 'first'
            with pytest.raises(ValueError, match='accepted_use_missing'):
                pending.evidence.accepted_record(AcceptedUseRef(pending.journal.stream_id, 'second', 'value-second'))
            pending.validate_integrity()
