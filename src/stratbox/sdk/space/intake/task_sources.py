"""Derive shared source collections from existing analytical task contracts."""
from __future__ import annotations


def _targets(space, task):
    from stratbox.sdk.analytical.catalog import TASKS

    spec = TASKS[task]
    if spec.targets:
        return spec.targets
    if task == "industry_apk":
        from stratbox.sdk.analytical.history.naming import SOURCES
        return tuple(SOURCES.values())
    if task == "frank_rg":
        from stratbox.sdk.analytical.frank_directory import _families
        return _families(None)
    if task == "cbr_originals":
        from stratbox.sdk.analytical.originals import _selection
        with space.box() as box:
            return tuple(_selection(box, None).source_ids)
    if task == "regional_mart":
        from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
        from stratbox.actions.products.regional_mart.periods.catalog import sheets_for, targets_for
        from stratbox.actions.products.regional_mart.pilot.profile import SHEETS
        from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, OPERATIONAL
        targets = {s.series_id for s in SHEETS}
        for profile in PERIOD_PROFILES:
            targets.update(targets_for(sheets_for(profile)))
        if BULLETIN in targets:
            targets.add(OPERATIONAL)
        return targets
    raise ValueError("directory.task_sources_missing")


def source_collections(space, task):
    """Include every asset in the task's collections, including numbered feeds.

    A release links parents only within the same full prefix. Keeping every
    source role of a collection preserves all included ancestors and companions.
    """
    targets = frozenset(_targets(space, task))
    paths = {r.prefix for r in (*space.routes.entries, *space.routes.numbered)
             if r.target in targets or r.publication_id in targets or targets.intersection(r.aliases)}
    if not paths:
        raise ValueError("directory.task_sources_missing")
    return frozenset(paths)
