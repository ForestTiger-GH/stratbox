"""Cross-owner retention keeps live scientific witnesses and exact horizons."""
import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.source_state import SQLiteSourceState, SourceStateRetention
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.datasets.models import SnapshotRef


def accepted(store, capability, accepted_id, *, source='s', basis='validator', certificate_ids=(),
             dependencies=(), reference=None, output='dataset'):
    from test_source_state_projection import accepted as commit
    from stratbox.shared.data.source_context import SourceUse, SourceCoordinate
    return commit(store, command=capability, accepted_id=accepted_id, value_id=accepted_id + '-content',
        output=output, uses=() if source is None else (SourceUse(SourceCoordinate(source, issue_id='issue')),),
        processing_basis=(basis,), certificate_ids=certificate_ids, certificate_dependencies=dependencies,
        reference=reference)


def authorized(evidence, certificate, accepted_id):
    from stratbox.shared.data.state_evidence import AuthorityQuery, AcceptedUseRef
    return evidence.authority(AuthorityQuery('validation_certificate', certificate,
        AcceptedUseRef(evidence.stream_id, accepted_id, accepted_id + '-content'))).authorized


def maintain(store, journal, disposition="discard", *, through=None):
    for _ in range(20):
        report = store.maintain(stream_id=journal.stream_id, policy=SourceStateRetention(
            journal.checkpoint().tail if through is None else through, disposition,
            limit=4, retire_persistent=True))
        if not report.has_more:
            return
    raise AssertionError("finite fixture maintenance failed to terminate")


@pytest.mark.parametrize("archive_first", (False, True))
def test_current_retained_history_keeps_its_original_validation_witness(tmp_path, archive_first):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    accepted(owner, "command.observations.validate", "old-validator", certificate_ids=("original-certificate",))
    reference = SnapshotRef("history", "datasets.files", "history-content", "fixture")
    accepted(owner, "command.observations.resolve_revisions", "history", basis="history",
        dependencies=("original-certificate",), reference=reference)
    accepted(owner, "command.observations.validate", "new-validator", certificate_ids=("new-certificate",))
    with SQLiteSourceState(tmp_path / "state.sqlite") as store:
        SourceStateIndex(store).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        if archive_first:
            maintain(store, journal, "archive")
        maintain(store, journal)
        current = store.read(("s",), stream_id=journal.stream_id)
        assert any(value.accepted_value_id == "history" and value.persistent for value in current.results)
        assert not any(value.accepted_value_id == "old-validator" for value in
            store.read(("s",), stream_id=journal.stream_id, view="history").results)
        assert authorized(owner.evidence, "original-certificate", "old-validator")
        assert authorized(owner.evidence, "new-certificate", "new-validator")


def test_referenced_certificate_does_not_create_its_own_authority(tmp_path):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    accepted(owner, "command.observations.resolve_revisions", "history", basis="history",
        dependencies=("unadmitted-certificate",))
    with SQLiteSourceState(tmp_path / "state.sqlite") as store:
        SourceStateIndex(store).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        maintain(store, journal)
        assert not authorized(owner.evidence, "unadmitted-certificate", "history")


def test_discard_horizon_does_not_remove_a_later_retention_link(tmp_path):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    reference = ImmutableMaterialRef("objects/value", ByteIdentity.of(b"value"),
        accepted_value_id="later-encoded-value", effect_id="effect", provider_scope="fixture")
    accepted(owner, "command.value.encode", "later-encoded-value", source=None, output="representation")
    accepted(owner, "command.artifact.commit", "receipt", source=None, basis="retention",
        reference=reference, output="reference")
    with SQLiteSourceState(tmp_path / "state.sqlite") as store:
        SourceStateIndex(store).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        assert all(value == reference for value in store.retained_references())
        maintain(store, journal, through=0)
        assert all(value == reference for value in store.retained_references())


def maintain_policy(store, stream_id, policy):
    reports = []
    for _ in range(100):
        report = store.maintain(stream_id=stream_id, policy=policy)
        assert report.retired_current + report.records + report.source_links + report.representations + report.coordinates <= policy.limit
        reports.append(report)
        if not report.has_more:
            return reports
    raise AssertionError("bounded retirement did not converge")


def test_changing_content_is_bounded_under_explicit_host_basis_retirement(tmp_path):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    previous = None
    with SQLiteSourceState(tmp_path / "state.sqlite", max_records=8) as store:
        index = SourceStateIndex(store)
        for number in range(40):
            identity = f"revision-{number}"
            accepted(owner, "command.observations.resolve_revisions", identity, basis=f"body-{number}",
                reference=SnapshotRef(identity, "datasets.files", identity + "-content", "fixture"))
            index.advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
            policy = SourceStateRetention(journal.checkpoint().tail, "discard", 4, retire_persistent=True,
                retire_current_accepted_ids=() if previous is None else (previous,))
            reports = maintain_policy(store, journal.stream_id, policy)
            assert sum(report.retired_current for report in reports) == int(previous is not None)
            current = store.read(("s",), stream_id=journal.stream_id)
            assert current.complete and [value.accepted_value_id for value in current.results] == [identity]
            assert store.storage_usage()["hot_records"] == 5
            assert store.storage_usage()["archive_records"] == 0
            previous = identity
        assert not store.read(("s",), stream_id=journal.stream_id, view="history").complete


def test_explicit_retirement_preserves_pinned_unselected_and_future_current_bases(tmp_path):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    for identity in ("unselected", "obsolete", "pinned", "after-horizon"):
        accepted(owner, "command.observations.resolve_revisions", identity, basis=identity)
    owner.record_source_observation(run_id="observation", data={"source_id": "s", "issue_id": "issue",
        "observation_id": "latest-source", "evidence_identity": "source-evidence"})
    with SQLiteSourceState(tmp_path / "state.sqlite") as store:
        SourceStateIndex(store).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        reports = maintain_policy(store, journal.stream_id, SourceStateRetention(3, "discard", 4,
            retire_persistent=True, protected_accepted_ids=("pinned",),
            retire_current_accepted_ids=("obsolete", "pinned", "after-horizon", "latest-source")))
        current = store.read(("s",), stream_id=journal.stream_id)
        assert {value.accepted_value_id for value in current.results} == {"unselected", "pinned", "after-horizon"}
        assert [value.observation_id for value in current.observations] == ["latest-source"]
        assert sum(report.retired_current for report in reports) == 1


def test_retirement_pointer_work_consumes_the_same_page_budget(tmp_path):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    for identity in ("one", "two", "three"):
        accepted(owner, "command.observations.resolve_revisions", identity, basis=identity)
    with SQLiteSourceState(tmp_path / "state.sqlite") as store:
        SourceStateIndex(store).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        policy = SourceStateRetention(3, "archive", 1, retire_current_accepted_ids=("one", "two", "three"))
        first = store.maintain(stream_id=journal.stream_id, policy=policy)
        assert first.retired_current == 1 and first.records == 0 and first.has_more
        with pytest.raises(ValueError, match="capacity_exhausted"):
            maintain_policy(store, journal.stream_id, policy)
        policy = SourceStateRetention(3, "archive", 3, retire_current_accepted_ids=("one", "two", "three"))
        reports = maintain_policy(store, journal.stream_id, policy)
        assert first.retired_current == 1 and store.storage_usage()["logical_rows"]["current_pointers"] == 0
        assert not store.read(("s",), stream_id=journal.stream_id).results
        history = store.read(("s",), stream_id=journal.stream_id, view="history")
        assert history.complete and len(history.results) == 3


def test_archive_failure_rolls_back_explicit_pointer_retirements(tmp_path):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    for identity in ("one", "two"):
        accepted(owner, "command.observations.resolve_revisions", identity, basis=identity)
    with SQLiteSourceState(tmp_path / "state.sqlite", max_archive_records=1) as store:
        SourceStateIndex(store).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        policy = SourceStateRetention(2, "archive", 4, retire_current_accepted_ids=("one", "two"))
        with pytest.raises(ValueError, match="source_state.capacity_exhausted") as failure:
            store.maintain(stream_id=journal.stream_id, policy=policy)
        assert failure.value.context['dimension'].startswith('archive_')
        assert {value.accepted_value_id for value in store.read(("s",), stream_id=journal.stream_id).results} == {"one", "two"}
        assert store.storage_usage()["archive_records"] == 0


def test_recovery_metadata_preserves_every_source_state_limit(tmp_path):
    limits = {"max_records": 23, "max_bytes": 100003, "max_record_bytes": 1009,
        "max_archive_records": 47, "max_archive_bytes": 200003}
    with SQLiteSourceState(tmp_path / "state.sqlite", **limits) as store:
        assert store.recovery_metadata()["limits"] == limits
