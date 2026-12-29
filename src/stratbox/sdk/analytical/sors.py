"""Regional credit by OKVED2. Publish one coherent SORS edition in records."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from types import MappingProxyType
from typing import Mapping

from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import DEPENDENCIES
from stratbox.domains.russia.cbr.calculations.sors.inputs.model_tables import admit_worksheets, model_sources, model_tables
from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE as NATIVE
from stratbox.domains.russia.cbr.calculations.sors.records import (
    PROFILE, SCHEMA, SERIES, TABLES, project, validate_records,
)
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.data.space.statistical_csv import (
    MAX_BYTES, MAX_DESCRIPTOR, encode_group, verify_group,
)
from stratbox.shared.identity import canonical_manifest_bytes


__all__ = ("SorsRecords", "model_tables", "model_sources", "restore", "retain", "reopen",
           "retain_inputs", "input_snapshot", "reopen_inputs")


@dataclass(frozen=True)
class SorsRecords:
    tables: Mapping[str, StatisticalTable]
    references: tuple[FileRef, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "tables", MappingProxyType(dict(self.tables)))


def _prefix(issue):
    if type(issue) is not str or date.fromisoformat(issue).isoformat() != issue:
        raise ValueError("sors.issue_required")
    return f"russia/authorities/cbr/corporate-lending/{issue[:4]}/{issue}/sors-okved2"


def _members(name):
    slug = name.replace(".", "-").replace("_", "-")
    return slug + ".csv", slug + ".json"


def _basis(issue, edition, members):
    return fingerprint((SCHEMA, PROFILE.identity, issue, edition, tuple(sorted(members.items()))))


def _decode(data, descriptor, metric):
    if len(descriptor) > MAX_DESCRIPTOR + 256 or len(data) > MAX_BYTES:
        raise ValueError("sors.record_limit")
    group = json.loads(descriptor)
    if canonical_manifest_bytes(group) != descriptor:
        raise ValueError("sors.descriptor_invalid")
    # JSON arrays encode both schema tuples and mutable codec type runs.
    for field in ("columns", "source_columns", "losses"):
        group["descriptor"][field] = tuple(group["descriptor"][field])
    group["data"] = data
    table = verify_group(group, PROFILE, "full", purpose="analysis")["dataset"]
    return validate_records(table, metric)


def _publish(space, tables):
    if set(tables) != set(TABLES.values()):
        raise ValueError("sors.incomplete_regional_matrix")
    first = next(iter(tables.values()))
    issue, edition = first.issue, first.edition
    prefix = _prefix(issue)
    files = {}
    for metric, name in TABLES.items():
        table = tables[name]
        if (table.issue, table.edition, table.semantics) != (issue, edition, first.semantics):
            raise ValueError("sors.mixed_edition")
        csv, sidecar = _members(name)
        group = encode_group(table, PROFILE, "full", purpose="analysis")
        files[csv] = group.pop("data")
        files[sidecar] = canonical_manifest_bytes(group)
        # Exercise the actual persisted inverse before reserving any members.
        _decode(files[csv], files[sidecar], metric)
    digests = {name: sha256(value).hexdigest() for name, value in files.items()}
    names = {name: f"{issue[:4]}/sors-okved2--{issue}--{name}" for name in files}
    metadata = dict(target=SERIES, issue=issue, asset_id="main", kind="derived",
                    schema=SCHEMA, source_sha256=edition, record_names=names,
                    member_sha256=digests, tables=tuple(TABLES.values()))
    with space._gate:
        space._check()
        refs = space.store.publish("records", prefix, files, metadata=metadata,
                                   basis=_basis(issue, edition, digests))
        if not space.store.check_members(refs) or {r.member: r.sha256 for r in refs} != digests:
            raise ValueError("sors.unverified_edition")
    return SorsRecords(tables, tuple(refs))


def retain(space, dataset):
    """Persist an existing operation.constraints.restore dataset without re-solving."""
    space._check()
    return _publish(space, project(dataset))


def restore(space, datasets=None, *, config, save=True, observer=None, snapshot_id=None):
    """Run the standard solver once. Create six reusable derived tables, optionally in memory."""
    from stratbox.actions.model.targets import CalculationTarget

    if type(save) is not bool:
        raise ValueError("sors.save_flag_required")
    if datasets is None:
        datasets = reopen_inputs(space, issue=config.as_of_date, snapshot_id=snapshot_id,
                                 publication_step=config.publication_step)
    elif snapshot_id is not None:
        raise ValueError("sors.ambiguous_inputs")
    with space.box(observer=observer) as box:
        outcome = box.invoke("operation.constraints.restore", target=CalculationTarget(SERIES),
                             inputs={"datasets": datasets}, parameters={"config": config})
        if outcome.outcome != "succeeded":
            raise ValueError("sors.restoration_failed", outcome.diagnostics)
        tables = project(outcome.output("dataset"))
    return _publish(space, tables) if save else SorsRecords(tables)


def reopen(space, *, issue, reference=None, table=None):
    """Read an exact issue or pinned build without source files, network or a solver run."""
    prefix = _prefix(issue)
    if table is not None and table not in TABLES.values():
        raise ValueError("sors.unknown_metric_table")
    with space._gate:
        space._check()
        store = space.store
        if reference is None:
            anchor = _members(TABLES["debt_total"])[0]
            current = [r for r in store.list("records", prefix)
                       if r.prefix == prefix and r.member == anchor and store.is_current(r)]
            if len(current) != 1:
                raise ValueError("sors.current_edition_required")
            reference, = current
        if (not isinstance(reference, FileRef) or reference.space_id != space.store.space_id
                or reference.role != "records" or reference.prefix != prefix
                or reference.metadata.get("schema") != SCHEMA
                or reference.metadata.get("kind") != "derived"
                or tuple(reference.metadata.get("tables", ())) != tuple(TABLES.values())
                or reference.metadata.get("target") != SERIES
                or reference.metadata.get("issue") != issue):
            raise ValueError("sors.wrong_edition")
        refs = store.edition_members(reference)
        files = {r.member: r for r in refs}
        edition = reference.metadata["source_sha256"]
        digests = {r.member: r.sha256 for r in refs}
        expected = {member for name in TABLES.values() for member in _members(name)}
        if (set(files) != expected or len(files) != len(refs)
                or reference.basis != _basis(issue, edition, digests)):
            raise ValueError("sors.unverified_edition")
        tables = {}
        for metric, name in TABLES.items():
            if table is not None and name != table:
                continue
            csv, sidecar = _members(name)
            if files[csv].size > MAX_BYTES or files[sidecar].size > MAX_DESCRIPTOR + 256:
                raise ValueError("sors.record_limit")
            value = _decode(store.read(files[csv]), store.read(files[sidecar]), metric)
            if (value.issue != issue or value.edition != edition
                    or tables and value.semantics != next(iter(tables.values())).semantics):
                raise ValueError("sors.mixed_edition")
            tables[name] = value
    return SorsRecords(tables, refs)


def _input_scope(issue, publication_step):
    from math import isfinite

    _prefix(issue)
    if type(publication_step) not in (int, float) or not isfinite(publication_step) or publication_step <= 0:
        raise ValueError("sors.publication_policy_invalid")
    return fingerprint((SERIES, "stock-inputs.v1", issue, float(publication_step).hex()))


def input_snapshot(space, *, issue, publication_step=1.0):
    """The last accepted complete input vector, or the empty string before first publication."""
    scope = _input_scope(issue, publication_step)
    with space._gate:
        space._check()
        return space.store.record_heads(scope)[1]


def _input_manifest(bundle, ordered):
    return dict(target=SERIES, kind="stock_inputs", issue=bundle.as_of_date,
                publication_step=float(bundle.publication_step).hex(),
                method=bundle.method_fingerprint, profile=NATIVE.identity,
                bundle=bundle.evidence.output.sha256,
                vector=fingerprint(tuple((t.series, t.table, t.edition, t.identity) for t in ordered)))


def retain_inputs(space, worksheet_sets, *, issue, publication_step=1.0, expected_snapshot=""):
    """Save native worksheet groups and publish their complete, coupled selection in one step."""
    scope = _input_scope(issue, publication_step)
    space._check()
    ordered, bundle = admit_worksheets(worksheet_sets, as_of_date=issue,
                                       publication_step=float(publication_step))
    metadata = _input_manifest(bundle, ordered)
    with space._gate:
        space._check()
        candidate, accepted = space.store.record_heads(scope)
        if candidate != expected_snapshot:
            # An interrupted acknowledgement can be retried if the exact vector is still active.
            if candidate and candidate == accepted and space.store.snapshot_info(candidate)["metadata"] == dict(
                    metadata, complete=True, scope=scope):
                space.store.load_snapshot(candidate)
                return candidate
            raise ValueError("records.stale_generation")
        refs = []
        for table in ordered:
            retained = space.retain_records(profile=NATIVE, selection=table.coverage.scope,
                                            dataset=table, purpose="model_candidate")
            ref, = retained["references"]
            refs.append(ref)
        return space.store.publish_record_snapshot(scope, refs, metadata=metadata,
            expected_candidate=expected_snapshot, complete=True)


def reopen_inputs(space, *, issue, publication_step=1.0, snapshot_id=None):
    """Rebuild the validated source bundle from an exact, pinned native worksheet selection."""
    scope = _input_scope(issue, publication_step)
    with space._gate:
        space._check()
        if snapshot_id is None:
            snapshot_id = space.store.record_heads(scope)[1]
        if not snapshot_id:
            raise ValueError("sors.input_snapshot_required")
        manifest = space.store.snapshot_info(snapshot_id)["metadata"]
        if (manifest.get("scope") != scope or manifest.get("target") != SERIES
                or manifest.get("kind") != "stock_inputs" or manifest.get("issue") != issue
                or manifest.get("profile") != NATIVE.identity or manifest.get("complete") is not True):
            raise ValueError("sors.input_snapshot_mismatch")
        refs = space.store.inspect_snapshot(snapshot_id)
    roles = {dep.series_id: dep.input_name for dep in DEPENDENCIES}
    worksheet_sets = {}
    for ref in refs:
        role = roles.get(ref.metadata.get("target"))
        if (role is None or ref.role != "records" or ref.metadata.get("profile_id") != NATIVE.id
                or not ref.metadata.get("selection_id")):
            raise ValueError("sors.input_snapshot_mismatch")
        table = space.open_records(ref, profile=NATIVE, selection=ref.metadata["selection_id"],
                                   purpose="model_candidate")["dataset"]
        worksheet_sets.setdefault(role, []).append(table)
    ordered, bundle = admit_worksheets(worksheet_sets, as_of_date=issue,
                                       publication_step=float(publication_step))
    if dict(_input_manifest(bundle, ordered), complete=True, scope=scope) != manifest:
        raise ValueError("sors.input_snapshot_mismatch")
    return bundle
