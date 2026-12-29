"""Regional obligations supplied to the workspace review by the SDK facade."""
from collections import defaultdict
from datetime import timedelta


class _RegionalScope:
    """One bounded regional source selection for this assessment."""

    roles = ('originals', 'records')

    def __init__(self, target, limit):
        from stratbox.sdk.analytical.regional.inputs import _REVIEWED
        self.target, self.limit = target, limit
        self.reviewed = _REVIEWED.get(target)
        self.requires_index = self.reviewed is not None
        self.unsupported = set()
        self.alternate_inputs = ()

    @staticmethod
    def validate_delivery(route):
        return route.partition == 'rolling'

    @staticmethod
    def archive_applies(ref):
        return ref.metadata.get('schema') == 'regional-archive.v1'

    def candidates(self, route, raw):
        from stratbox.sdk.analytical.regional.inputs import _reviewed_inputs
        from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN
        if self.target == BULLETIN:
            self.alternate_inputs = raw
        selected, skipped = _reviewed_inputs(route, raw, self.limit)
        self.unsupported.update(skipped)
        return selected

    def accepts(self, ref):
        from stratbox.sdk.analytical.regional.inputs import _eligible
        from stratbox.sdk.analytical.regional.prepare import _issues
        if _eligible(ref, (self.target,), self.limit):
            return True
        if self.requires_index and ref.role == 'originals':
            issues = _issues(self.target, self.limit, (ref.metadata['issue'],))
            self.unsupported.update(issues - self.reviewed)
        return False

    def select(self, space, refs):
        from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN
        if self.target == BULLETIN:
            from stratbox.sdk.analytical.regional.inputs import regional_population
            return regional_population(space, self.limit, preview=True, bulletin_years=self.unsupported)
        from stratbox.sdk.analytical.regional.inputs import _current
        return _current(space, refs)

    def discover(self, review, route, path, online, known):
        from stratbox.sdk.analytical.regional.prepare import _issues
        entries = review.listing(self.target, path, open_window=online, online=online)
        observed = _issues(self.target, self.limit,
                           (e.issue_id for e in entries if e.asset_id == route.asset_id))
        from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, OPERATIONAL
        from stratbox.sdk.analytical.regional.inputs import _reviewed_inputs, _REVIEWED
        self.unsupported.update(observed - self.reviewed)
        alternate, admitting = set(), set()
        if self.target == BULLETIN:
            other = review.space.routes.resolve(OPERATIONAL)
            items, skipped = _reviewed_inputs(other, self.alternate_inputs, self.limit)
            for issue in skipped:
                review.record(self.target, issue, "unsupported", "originals", path, "Unknown operational form.")
            for year, item, _ in review.space._candidates(OPERATIONAL, inspected=items, locators=True):
                if year not in known and year not in observed and year not in self.unsupported:
                    admitting.add(year)
                    review.record(self.target, year, "admit", "originals", item.path.name, "Operational population.")
            if online and review.discover:
                entries = review.listing(OPERATIONAL, path, open_window=False, online=True)
                alternate = _issues(OPERATIONAL, self.limit,
                    (e.issue_id for e in entries if e.asset_id == other.asset_id)) & _REVIEWED[OPERATIONAL]
                alternate -= self.unsupported | admitting
        for issue in sorted(self.unsupported):
            review.record(self.target, issue, 'unsupported', route.entry_role, path, 'Unreviewed Rosstat layout.')
        days = _issues(self.target, self.limit, known | (observed & self.reviewed) | alternate)
        if not days and not admitting and (not online or entries):
            review.record(self.target, '', 'missing', route.entry_role, path, 'No reviewed release found.')
        return days


def review_regional(review, args):
    """Expand pilot, pinned and live inputs before any publication can occur."""
    from stratbox.actions.products.regional_mart.contracts import regional_route
    if regional_route(args.get('profile', 'ru-macro')) == 'pilot':
        from stratbox.actions.products.regional_mart.pilot.profile import SHEETS
        for target in dict.fromkeys(sheet.series_id for sheet in SHEETS):
            review.source(target, manual=True, compute=True)
        return

    from stratbox.sdk.analytical.regional.run import _pinned, _settings
    from stratbox.actions.scenarios.regional_mart.recipe import selection
    from stratbox.sdk.analytical.regional.archive import preview_archive
    from stratbox.sdk.analytical.regional.inputs import issue_limit, validate_pinned
    from stratbox.sdk.analytical.regional.prepare import _DATED, _issues
    space = review.space
    pinned, previous = _pinned(space, args.get('snapshot_id'), preview=True)
    settings, as_of, end = _settings(args, previous)
    cutoff = end + timedelta(days=1)
    targets = selection(settings, args, cutoff, as_of)
    if pinned:
        refs = space.store.inspect_snapshot(pinned)
        validate_pinned(refs, targets, cutoff, as_of)
        for ref in refs:
            review.known(ref)
        return
    archive = defaultdict(dict)
    try:
        for entry in preview_archive(space, args.get('archive_folder'), auto=True,
                                     targets=targets, cutoff=cutoff):
            archive[entry.target][entry.issue] = entry
    except review.errors as exc:
        review.problem('regional_mart', 'records', 'regional-archive', exc)
        return
    for target in targets:
        limit = issue_limit(target, cutoff, as_of)
        manual = args.get('prepare') == 'local' or target not in (args.get('network_targets') or targets)
        review.source(target, days=_issues(target, limit) if target in _DATED else None,
                      scope=_RegionalScope(target, limit), manual=manual, refresh=args.get('prepare') == 'refresh',
                      compute=True, archive=archive.get(target))
