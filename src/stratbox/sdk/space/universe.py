"""Integrate a pinned set of source records in the shared economic model."""

from __future__ import annotations

from hashlib import sha256
from datetime import date
from decimal import Decimal
from itertools import islice
from pathlib import Path
from typing import Mapping

from stratbox.core.storage import universe as storage
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.data.space.layout import LAYOUT_VERSION
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.core.storage.universe import database, queries
from stratbox.core.storage.universe.staging import Budget, Limits, Stage
from stratbox.core.storage.universe.registry import digest
from stratbox.shared.data.space.universe import SliceQuery, UniversePin, UniverseSlice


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


def _expected(items):
    result = []
    allowed = {"entity", "measure", "period_start", "period_end", "period_kind", "perimeter"}
    for item in items:
        if (len(result) >= 10000 or not isinstance(item, Mapping)
                or set(item) - allowed or not {"entity", "measure"} <= set(item)
                or any(not isinstance(v, str) or not v or len(v) > 1024 for v in item.values())):
            raise ValueError("universe.expected_invalid")
        for key in ("period_start", "period_end"):
            if key in item and date.fromisoformat(item[key]).isoformat() != item[key]:
                raise ValueError("universe.expected_invalid")
        if item.get("period_start", "") > item.get("period_end", "9999-12-31"):
            raise ValueError("universe.expected_invalid")
        result.append(dict(item))
    if len(set(map(digest, result))) != len(result):
        raise ValueError("universe.duplicate_expected")
    return sorted(result, key=digest)


def _receipt_id(store, members, basis):
    return sha256(canonical_manifest_bytes(dict(version=LAYOUT_VERSION, space_id=store.space_id,
                  metadata=basis, members=[m.to_dict() for m in members]))).hexdigest()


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

    def _read(self, item, profile, max_rows):
        from stratbox.sdk.space.acquisition.contributions import contributions
        for row, blocked in contributions(self._store, item, profile, max_rows, self._box):
            yield _literal(row), blocked

    def integrate(self, refs, *, model=None, mappings=(), dictionaries=(), strict=False,
                  max_file_bytes=128 * 1024**2, max_rows=5_000_000, scope="source-observations",
                  expected=(), min_facts=0, checkpoint=None, _reconcile=False, _previous=None, **bounds):
        """Freeze approved rows. Verify every input and policy even on a cache hit."""
        if (type(strict) is not bool or type(min_facts) is not int or min_facts < 0
                or not isinstance(scope, str) or not 1 <= len(scope) <= 1024):
            raise ValueError("universe.invalid_policy")
        limits = Limits(max_rows=max_rows, max_file_bytes=max_file_bytes, **bounds)
        budget = Budget(limits, checkpoint)
        budget.check()
        members = _members(refs, max_file_bytes)
        mapping_ids, dictionary_ids = sorted(mappings), sorted(dictionaries)
        incomplete = [ref.key for ref in members if ref.metadata.get("coverage", "complete") != "complete"]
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
        from stratbox.sdk.space.acquisition.contributions import member_proofs
        readers = member_proofs(self._store, members, budget, migration=_previous is not None)
        basis = dict(engine="universe/economy/2", kind="integration", scope=scope,
                     space_id=self._store.space_id, model=model, mappings=mapping_ids,
                     dictionaries=dictionary_ids, incomplete_inputs=incomplete, readers=readers,
                     projection="source-measurements/2", expected=_expected(expected))
        if _previous is not None:
            basis["migration"] = _previous
        inputs = _receipt_id(self._store, members, basis)
        try:
            self._store.inspect_snapshot(inputs)
        except KeyError:
            if _reconcile:
                return None
            if self._store.snapshot(members, metadata=basis) != inputs:
                raise ValueError("universe.input_snapshot_changed")
        paths = {m.key: m.relative_path for m in members if m.key != m.relative_path}
        integration = {**basis, "input_snapshot_id": inputs, "record_paths": paths}
        admit = database.integration_policy(budget, strict, min_facts, _previous)
        prior = database.lookup(self._store, integration, admit, budget.check)
        if prior or _reconcile:
            return prior
        with Stage(members, budget) as staged:
            staged.prepare(lambda item, schema: self._read(item, schema, max_rows), [r[1] for r in readers])
            budget.check()
            return storage.integrate(self._store, integration, review, staged, strict=strict, min_facts=min_facts)

    def upgrade_snapshot(self, snapshot_id, *, strict=False, checkpoint=None, **bounds):
        """Rebuild from exact pinned records and keep the verified original untouched."""
        from stratbox.core.storage.universe import migration
        if set(bounds) - Limits.__dataclass_fields__.keys():
            raise ValueError("universe.invalid_policy")
        basis, previous = migration.inspect(self._store, snapshot_id, checkpoint)
        members = self._store.inspect_snapshot(basis["input_snapshot_id"])
        result = self.integrate(members, model=basis["model"], mappings=basis["mappings"],
                                dictionaries=basis["dictionaries"], strict=strict, checkpoint=checkpoint,
                                _previous=previous, **bounds)
        migration.record(self._store, previous, result)
        return result

    def execute(self, operation, **options):
        """Provider boundary. Callers hold the selected space grant."""
        methods = {"operation.universe.integrate": self.integrate, "operation.universe.slice": self.slice,
                   "operation.universe.derive": self.derive}
        if operation not in methods or any(key.startswith("_") for key in options):
            raise ValueError("universe.operation_invalid")
        return methods[operation](**options)

    def reconcile(self, operation, **options):
        """Return a known committed result or absence, without running a new writer."""
        if any(key.startswith("_") for key in options):
            raise ValueError("universe.operation_invalid")
        if operation == "operation.universe.integrate":
            return self.integrate(**options, _reconcile=True)
        if operation == "operation.universe.derive":
            return self.derive(**options, _reconcile=True)
        if operation == "operation.universe.slice":
            return self.slice(**options)
        raise ValueError("universe.operation_invalid")

    def slice(self, snapshot_id, query=None, *, cursor="", content_sha256=None, checkpoint=None) -> UniverseSlice:
        return queries.page(self._store, snapshot_id, query, cursor=cursor, content_sha256=content_sha256,
                            checkpoint=checkpoint)

    def iter_slice(self, snapshot_id, query=None, *, content_sha256=None, checkpoint=None):
        return queries.stream(self._store, snapshot_id, query, content_sha256=content_sha256,
                              checkpoint=checkpoint)

    def export_query(self, snapshot_id, query=None, *, columns=None, max_bytes=64 * 1024**2, checkpoint=None):
        return queries.export(self._store, snapshot_id, query, columns=columns, max_bytes=max_bytes,
                              checkpoint=checkpoint)

    def derive(self, snapshot_id, dataset, *, method="regional.stationary_offices_per_100k", gaps=(),
               parameters=None, references=(), cutoff="", scenario="", strict=False,
               checkpoint=None, _reconcile=False):
        from stratbox.sdk.space.derivations import derive
        return derive(self._store, snapshot_id, dataset, method=method, gaps=gaps, parameters=parameters,
                      references=references, cutoff=cutoff, scenario=scenario, strict=strict,
                      checkpoint=checkpoint, reconcile=_reconcile)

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
