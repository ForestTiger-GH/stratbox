"""Regional credit by OKVED2. Publish one coherent SORS edition in records."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from types import MappingProxyType
from typing import Mapping

from stratbox.domains.cbr.calculations.sors.inputs.model_tables import model_sources, model_tables
from stratbox.domains.cbr.calculations.sors.records import (
    PROFILE, SCHEMA, SERIES, TABLES, project, validate_records,
)
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.data.space.statistical_csv import (
    MAX_BYTES, MAX_DESCRIPTOR, encode_group, verify_group,
)
from stratbox.shared.identity import canonical_manifest_bytes


__all__ = ("SorsRecords", "model_tables", "model_sources", "restore", "retain", "reopen")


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


def restore(space, datasets, *, config, save=True, observer=None):
    """Run the standard solver once. Create six reusable derived tables, optionally in memory."""
    from stratbox.actions.model.targets import CalculationTarget

    if type(save) is not bool:
        raise ValueError("sors.save_flag_required")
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
        if (reference.role != "records" or reference.prefix != prefix
                or reference.metadata.get("schema") != SCHEMA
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
