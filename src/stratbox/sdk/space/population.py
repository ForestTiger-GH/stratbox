"""Plan mixed imports and select qualified releases without touching file bodies."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS, candidate
from stratbox.domains.russia.rosstat.common.population.records import MEMBERS
from stratbox.domains.russia.rosstat.common.population.selection import choose
from stratbox.sdk.space.acquisition.population import qualified, eligible_pair
from stratbox.sdk.space.intake.tree import _tree
from stratbox.shared.data.space.refs import FileRef


@dataclass(frozen=True)
class PopulationChoice:
    issue: str
    target: str
    digest: str
    reason: str
    alternatives: tuple
    restriction: str = ""
    original: FileRef | None = None
    regions_ref: FileRef | None = None
    municipalities_ref: FileRef | None = None

    averages_ref: FileRef | None = None
    localities_ref: FileRef | None = None

    @property
    def publication_channel(self):
        return CHANNELS.get(self.target)

    @property
    def records_refs(self):
        if self.restriction:
            raise ValueError(f"Unresolved population release {self.issue}: {self.restriction}")
        return tuple(r for r in (self.regions_ref, self.municipalities_ref,
                                 self.averages_ref, self.localities_ref) if r is not None)

    def evidence(self):
        first = self.records_refs[0]
        return dict(issue=self.issue, target=self.target, source_sha256=self.digest,
                    publication_channel=self.publication_channel, revision=first.revision,
                    build=first.build, reason=self.reason, alternatives=self.alternatives,
                    members=[(r.key, r.sha256) for r in self.records_refs])


def import_plans(space, directory):
    groups, ignored, unrecognized = defaultdict(list), [], []
    for path, _ in _tree(Path(directory).absolute()):
        name = Path(path).name
        identity = candidate(name)
        if identity:
            groups[identity[0]].append(path)
        elif name.startswith(("~$", ".")) or name.lower() == "readme.md":
            ignored.append(path)
        else:
            unrecognized.append(path)
    return dict(plans=tuple(space.plan_import(key, directory, paths=groups[key])
                            for key in CHANNELS if groups[key]),
                ignored=tuple(ignored), unrecognized=tuple(unrecognized))


def select_population(space, issues=None, *, known_at=None, published_by=None, revisions=None, pinned=None,
                      channels=None, preview=False, roles=()):
    if isinstance(roles, str):
        roles = (roles,)
    if set(roles) - set(MEMBERS):
        raise ValueError("population.invalid_member")
    if channels is None:
        channels = tuple(CHANNELS)
    if isinstance(channels, str):
        channels = (channels,)
    channels = tuple(channels)
    if not channels or not set(channels) <= set(CHANNELS) or len(channels) != len(set(channels)):
        raise ValueError("population.invalid_channels")
    if pinned and (known_at is not None or published_by is not None or revisions):
        raise ValueError("population.pinned_selection_immutable")
    grouped = defaultdict(list)
    if pinned:
        saved = space.store.snapshot_info(pinned)["metadata"]
        if saved.get("selection") != "population":
            raise ValueError("population.invalid_snapshot")
        decisions = {item["issue"]: item for item in saved["decisions"]}
        refs = (space.store.inspect_snapshot if preview else space.store.load_snapshot)(pinned)
        if len(refs) != sum(len(d['members']) for d in decisions.values()) or set(decisions) != {r.metadata["issue"] for r in refs}:
            raise ValueError("population.invalid_snapshot")
        if any(r.metadata.get("target") not in channels or r.role != "records" for r in refs):
            raise ValueError("population.invalid_snapshot")
    else:
        refs = tuple(r for target in channels for role in ("originals", "records")
                     for r in space.inventory(target, role=role))
    for ref in refs:
        if ref.role == "originals" and not ref.member.startswith("source."):
            continue
        grouped[ref.metadata["issue"]].append(ref)
    if isinstance(issues, (str, int)):
        issues = (issues,)
    keys = sorted(grouped if issues is None else set(map(str, issues)))
    selections = []
    for year in keys:
        sources = [r for r in grouped[year] if r.role == "originals"]
        records = [r for r in grouped[year] if r.role == "records"]
        # A detached record cannot provide a missing publisher timestamp.
        origins = {(r.metadata["target"], r.sha256) for r in sources}
        evidence = sources + [r for r in records if
            (r.metadata["target"], r.metadata.get("source_sha256")) not in origins]
        candidates = [(r.metadata["target"], r.metadata.get("source_sha256", r.sha256),
                       r.metadata.get("received_at"), r.metadata.get("published_on") or
                       r.metadata.get("publication_date")) for r in evidence]
        decision = choose(year, candidates, known_at=known_at, published_by=published_by,
                          preferred=(revisions or {}).get(year))
        result = PopulationChoice(**vars(decision))
        if not result.restriction:
            original = next((r for r in sources if r.metadata["target"] == result.target
                             and r.sha256 == result.digest), None)
            versions = defaultdict(list)
            for ref in records:
                if (ref.metadata["target"] == result.target
                        and ref.metadata.get("source_sha256") == result.digest
                        and (not ref.parent_path or pinned or original is None or original.key == ref.parent_path)):
                    versions[ref.revision, ref.build].append(ref)
            complete = [key for key, group in versions.items()
                        if set(roles) <= {r.member.partition("/")[0] for r in group}]
            latest = versions[max(complete)] if complete else ()
            if ((qualified if pinned else eligible_pair)(latest)
                    and space.store.check_members(latest)):
                members = {r.member: r for r in latest}
                result = replace(result, original=original,
                    reason="pinned" if pinned else result.reason,
                    regions_ref=members.get(MEMBERS["regions"]),
                    municipalities_ref=members.get(MEMBERS["municipalities"]),
                    averages_ref=members.get(MEMBERS["averages"]),
                    localities_ref=members.get(MEMBERS["localities"]))
            else:
                result = replace(result, original=original, restriction="records_required")
        if pinned:
            if result.restriction:
                raise ValueError("population.invalid_snapshot")
            saved = decisions[year]
            if (saved["target"] != result.target or saved["source_sha256"] != result.digest
                    or saved["members"] != [[r.key, r.sha256] for r in result.records_refs]):
                raise ValueError("population.invalid_snapshot")
            result = replace(result, alternatives=tuple(map(tuple, saved["alternatives"])))
        selections.append(result)
    return tuple(selections)


def population_model(universe):
    """Register explicit mappings for the supported region rows only."""
    from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN
    from stratbox.domains.russia.rosstat.common.population.records import COMPONENTS
    from stratbox.shared.reference.geography.regional import ROWS
    names = {r.row_id: r.display_ru for r in ROWS if r.kind == "subject"}
    dictionary = universe.register("dictionaries", "population-regions", {"entities": names})
    mapping = universe.register("mappings", "population-regions", {"entities": [
        dict(namespace="stratbox.regional", subject=key, entity=key) for key in sorted(names)]})
    measures = []
    for target in CHANNELS:
        for family in (("population", "population_mean") if target == BULLETIN else ("population",)):
            for key in COMPONENTS:
                metric = family + "." + key
                measures.append(dict(target=target, metric=metric, measure=metric,
                                     unit="person", scale="1", measure_kind="count"))
    model = universe.register("models", "rosstat-population", {"measures": measures})
    return dict(model=model, mappings=(mapping,), dictionaries=(dictionary,))


def extract(target, data, *, issue, roles=("regions",), box=None):
    """Return one or more statistical CSVs without opening a data space."""
    from stratbox.domains.russia.rosstat.common.population import compact
    if box is not None:
        return compact.extract(target, data, issue=issue, roles=roles, box=box)
    from stratbox.sdk import StrategyBox
    with StrategyBox() as engine:
        return compact.extract(target, data, issue=issue, roles=roles, box=engine)


def import_records(space, directory):
    """Explicit local intake of copied statistical CSVs. No originals or network required."""
    from stratbox.domains.russia.rosstat.common.population.compact import bound_file
    from stratbox.sdk.space.acquisition.population import retain_tables
    from stratbox.domains.russia.rosstat.common.population.editions import COLLECTION
    root = Path(directory)
    if root.is_symlink() or root.parts[-4:] != tuple(COLLECTION.split("/")):
        raise ValueError("population.path_invalid")
    grouped = defaultdict(list)
    for path in sorted(root.glob("*.csv")):
        from stratbox.domains.russia.rosstat.common.population.compact import identify
        target, issue, role = identify(path.name)
        grouped[target, issue].append(path)
    refs = []
    for (target, issue), paths in grouped.items():
        tables = {}
        for path in paths:
            (source, year, role), raw = bound_file(path)
            if (source, year) != (target, issue) or role in tables:
                raise ValueError("population.ambiguous_member")
            tables[role] = raw
        refs.extend(retain_tables(space, target, issue, tables))
    return tuple(refs)
