"""Integrate a pinned set of source records in the shared economic model."""

from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal
from io import BytesIO, TextIOWrapper
from itertools import islice
from pathlib import Path
from typing import Mapping

from stratbox.core.storage import universe as storage
from stratbox.shared.data.space.refs import FileRef


def _csv_rows(data):
    with TextIOWrapper(BytesIO(data), encoding="utf-8-sig", newline="") as stream:
        parsed = csv.reader(stream, strict=True)
        fields = next(parsed, ())
        if (not fields or len(set(fields)) != len(fields)
                or any(not name.strip() for name in fields)):
            raise ValueError("universe.header_invalid")
        for record in parsed:
            if len(record) != len(fields):
                raise ValueError("universe.record_invalid")
            yield dict(zip(fields, record))


def _literal(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Mapping):
        return {key: _literal(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_literal(item) for item in value]
    return value


def _members(refs, max_file_bytes):
    if isinstance(refs, Mapping):
        refs = refs.values()
    if isinstance(refs, FileRef):
        refs = (refs,)
    group = tuple(islice(refs, 10001))
    if not 0 < len(group) <= 10000:
        raise ValueError("universe.record_set_required")
    for item in group:
        if (not isinstance(item, FileRef) or item.role != "records"
                or not item.member.lower().endswith(".csv")
                or not isinstance(item.metadata.get("target"), str) or not item.metadata["target"]):
            raise ValueError("universe.records_required")
        if item.size > max_file_bytes:
            raise ValueError("universe.input_size_limit")
    if len({item.key for item in group}) != len(group):
        raise ValueError("universe.duplicate_input")
    return tuple(sorted(group, key=lambda item: item.key))


class Universe:
    """A local SQLite economic model with versioned declarative reference inputs.

    integrate(refs) retains the source rows and their exact lineage. To promote
    observations, supply explicit model and mapping editions. No default
    cross-publisher equivalence or implicit numerical aggregation is assumed.

    Example with a reviewed mapping and a source series named "example.regions".
    Its CSV rows use subject_namespace, subject, metric, period_kind, period,
    measure_kind, unit, scale, perimeter, value_status and value columns.

        u = space.universe
        geography = u.register("dictionaries", "geography", {"entities": {"central": "Central Region"}})
        mapping = u.register("mappings", "regions", {"entities": [
            {"namespace": "region", "subject": "007", "entity": "central", "from": "2026-01-01"}]})
        model = u.register("models", "economy", {"measures": [
            {"target": "example.regions", "metric": "total", "measure": "enterprise-count",
             "unit": "count", "scale": "1", "measure_kind": "stock"}]})
        frozen = u.integrate(refs, model=model, mappings=[mapping], dictionaries=[geography])
        rows = list(u.facts(frozen.snapshot_id))
    """

    def __init__(self, root: Path, store, *, box=None):
        self._store = store
        self._box = box
        if Path(root).expanduser().absolute() != store.root:
            raise ValueError("universe.space_mismatch")

    def register(self, kind: str, name: str, document: dict) -> str:
        """Pin a reviewed JSON dictionary, mapping or model and return its exact ID."""
        return storage.register(self._store, kind, name, document)

    def install_references(self) -> dict[str, str]:
        """Install the verified package editions offline, without inferring any mappings."""
        from stratbox.shared.reference.assets import load_reference, REFERENCE_REQUIRED_ROLES

        tokens = {}
        for name in sorted(REFERENCE_REQUIRED_ROLES):
            bundle = load_reference("stratbox.shared.reference." + name)
            reference = bundle.reference
            pack = {
                "reference_id": reference.reference_id, "sha256": bundle.snapshot_identity.sha256,
                "publisher": reference.publisher, "curator": reference.curator,
                "published_at": reference.published_at, "source_url": reference.source_url,
                "effective_from": reference.effective_from, "effective_to": reference.effective_to,
                "assets": [
                    {"role": asset.role, "path": asset.path, "media_type": asset.media_type,
                     "sha256": asset.identity.sha256, "size": asset.identity.size,
                     "required": asset.required, "source_url": asset.source_url,
                     "publisher": asset.publisher, "curator": asset.curator, "origin_kind": asset.origin_kind}
                    for asset in sorted(reference.assets, key=lambda member: member.role)
                ],
            }
            tokens[name] = storage.register(self._store, "dictionaries", name,
                                            {"reference_pack": _literal(pack)}, bundle=bundle)
        return tokens

    def edition(self, token: str) -> dict:
        return storage.edition(self._store, token)

    def population_model(self):
        """Register January and annual-mean measures and explicit regional correspondences."""
        from stratbox.sdk.space.population import population_model
        return population_model(self)

    def _rows(self, ref):
        data = self._store.read(ref)
        if ref.metadata.get("tables") and ref.metadata.get("publication_channel") in {"bulletin", "operational"}:
            from stratbox.domains.rosstat.common.population.records import rows, observations, table_metadata
            metadata = table_metadata(ref)
            role, target = ref.member.partition("/")[0], ref.metadata["target"]
            for row in rows(data, role, target, ref.metadata["issue"], metadata=metadata,
                            source_hash=ref.metadata["source_sha256"]):
                yield from observations(row, role, target)
        elif ref.metadata["target"] == "cbr.service_network.bank_offices":
            from stratbox.sdk.space.acquisition.tables import office_dataset
            from stratbox.sdk.client import StrategyBox
            with (self._box or StrategyBox)() as box:
                dataset = office_dataset(box, data, dict(ref.metadata))
                for row in dataset.rows:
                    yield _literal(row)
        else:
            yield from _csv_rows(data)

    def _observations(self, members, max_rows):
        total = 0
        for item in members:
            count = 0
            for count, row in enumerate(self._rows(item), 1):
                total += 1
                if total > max_rows:
                    raise ValueError("universe.row_limit")
                # Only a qualified adapter can withhold semantic projection.
                # A column supplied by an arbitrary CSV is ordinary source data.
                restriction = (row.get("projection_restriction", "") if item.metadata.get("tables")
                               and item.metadata.get("publication_channel") in {"bulletin", "operational"} else "")
                yield item, count, row, restriction
            if count == 0:
                raise ValueError("universe.empty_table")
            if item.metadata.get("schema") == "source-observations.v1" and count != item.metadata.get("row_count"):
                raise ValueError("universe.observation_count_mismatch")

    def integrate(self, refs, *, model=None, mappings=(), dictionaries=(), strict=False,
                  max_file_bytes=128 * 1024**2, max_rows=5_000_000) -> storage.IntegrationSnapshot:
        """Commit a complete integration snapshot. Strict mode blocks gaps and conflicts."""
        if (type(strict) is not bool or type(max_file_bytes) is not int or max_file_bytes <= 0
                or type(max_rows) is not int or max_rows <= 0):
            raise ValueError("universe.invalid_policy")
        members = _members(refs, max_file_bytes)
        mapping_ids, dictionary_ids = sorted(mappings), sorted(dictionaries)
        incomplete = [ref.key for ref in members
                      if ref.metadata.get("coverage", "complete") != "complete"]
        if strict and incomplete:
            raise ValueError("universe.partial_inputs")
        load = storage.edition
        try:
            review = storage.Review(
                load(self._store, model, expected="models") if model is not None else None,
                [load(self._store, token, expected="mappings") for token in mapping_ids],
                [load(self._store, token, expected="dictionaries") for token in dictionary_ids],
            )
        except (KeyError, AttributeError, TypeError) as error:
            raise ValueError("universe.invalid_review") from error
        basis = {"engine": "universe/economy/1", "model": model, "incomplete_inputs": incomplete,
                 "mappings": mapping_ids, "dictionaries": dictionary_ids}
        population = [ref for ref in members if ref.metadata.get("tables")
                      and ref.metadata.get("publication_channel") in {"bulletin", "operational"}]
        if population:
            basis["population"] = {"projection": "published-counts-by-role",
                "inputs": [(r.key, r.metadata["publication_channel"], r.metadata["source_sha256"],
                            r.metadata["tables"][r.member]["schema"]) for r in population]}
        inputs = self._store.snapshot(members, metadata=basis)
        # Multiple revisions can share one public filename. Keep their labels in
        # the frozen integration so evidence never consults today's visible CSV.
        paths = {ref.key: ref.relative_path for ref in members if ref.key != ref.relative_path}
        integration = {**basis, "input_snapshot_id": inputs}
        if paths:
            integration["record_paths"] = paths
        return storage.integrate(self._store, integration, review, self._observations(members, max_rows),
                                 strict=strict)

    def snapshot(self, snapshot_id: str) -> storage.IntegrationSnapshot:
        return storage.snapshot(self._store, snapshot_id)

    def observations(self, snapshot_id: str):
        """Read source observations, including unmapped rows and their restrictions."""
        return storage.records(self._store, snapshot_id, "observations")

    def facts(self, snapshot_id: str):
        """Yield one row per resolved semantic coordinate, with decimal text values."""
        return storage.records(self._store, snapshot_id, "facts")

    def conflicts(self, snapshot_id: str):
        """Yield competing values separately. Counts refer to conflicting coordinates."""
        return storage.records(self._store, snapshot_id, "conflicts")

    def evidence(self, snapshot_id: str, fact_id: str):
        """Trace each contributor to its row, public path, immutable key, source and file digest."""
        return storage.records(self._store, snapshot_id, "evidence", fact_id)
