"""Resolve each financial form and date independently across a data space and feed."""

from dataclasses import dataclass
from pathlib import Path

from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.acquisition.dbf import analytical_fit, dbf_inventory, verified_technical
from stratbox.sdk.analytical.history.replay import history_dependencies, reference_key
from stratbox.sdk.analytical.forms.calendar import form_calendar, window_complete
from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED, local_publications, select_originals, source_key
from stratbox.sdk.analytical._retained import retained_materials


@dataclass
class FormInput:
    asset: object = None
    digest: str | None = None
    technical: tuple = ()
    record: object = None
    parent: object = None
    material: object = None
    error: Exception | None = None


@dataclass
class FormPlan:
    expected: dict
    reports: dict
    items: dict
    inventory: object
    retained: dict
    unavailable: dict
    probe: bool
    summary: dict
    local_snapshot: object = None
    started: float = 0
    save_models: bool = False


def rows_basis(code, issue, digest, choices):
    return ('forms.source_rows', code, issue, digest,
            tuple(sorted((choice.namespace, choice.subject_id) for choice in choices)))


def _digest(ref):
    return ref.metadata.get('source_sha256', ref.sha256)


def _accepted_record(space, ref, choices):
    from stratbox.sdk.space.acquisition.writer import record_method
    from stratbox.shared.data.space.observation_csv import SCHEMA, WRITER, empty_selection
    meta = ref.metadata
    subjects = tuple(sorted((choice.namespace, choice.subject_id) for choice in choices))
    return (meta.get('schema') == SCHEMA and meta.get('writer') == WRITER
            and meta.get('table_sha256') == ref.sha256 and meta.get('dataset_identity')
            and meta.get('identity') == meta.get('forms_accepted', {}).get('value_identity')
            and tuple(sorted(tuple(v) for v in meta.get('subjects', ()))) == subjects
            and (meta.get('row_count', 0) > 0 or empty_selection(meta))
            and meta.get('method_identity') == record_method(space, space.routes.resolve(meta['target']))
            and space.store.check_members((ref,)))


def _record_heads(space, sources):
    prefix = space.routes.resolve('cbr.reporting_forms.f101').prefix
    records = tuple(ref for ref in space.store.list('records', prefix) if ref.metadata.get('forms_signature'))
    order = space.store.delivery_order((*records, *(values[-1] for values in sources.values())))
    heads = {key: values[-1] for key, values in sources.items()}
    latest = {}
    for ref in sorted(records, key=lambda ref: (order.get(ref.key, 0), ref.revision, ref.build)):
        coordinate = ref.metadata['slot'][-3:], ref.metadata['issue']
        # Different subject sets can share one source revision. An older
        # revision is eligible only when its digest is the current one.
        latest.setdefault(coordinate, {})[ref.metadata['forms_signature']] = ref
        previous = heads.get(coordinate)
        if previous is None or order.get(ref.key, 0) > order.get(previous.key, 0):
            heads[coordinate] = ref
    return latest, heads


def preview_records(space, box, options, codes, *, snapshot=None):
    """Match the current selection without opening or repairing any stored member."""
    from stratbox.sdk.analytical.forms.selection import _choices_for_forms
    subjects = _choices_for_forms(codes, options.get('banks'), options.get('banking_groups'),
                                  options.get('subjects_by_form'))
    versions = history_dependencies()
    records, heads = snapshot or _record_heads(space, dbf_inventory(space))
    found = {}
    for (code, day), candidates in records.items():
        if code in subjects:
            digest = _digest(heads[code, day])
            signature = reference_key(box.build_identity, versions, rows_basis(code, day, digest, subjects[code]))
            ref = candidates.get(signature)
            if ref is not None and _digest(ref) == digest and _accepted_record(space, ref, subjects[code]):
                found[code, day] = ref
    return found


def select_form_source(group, head, manual_digest):
    """A redelivered source controls currency across observations, originals and CSV."""
    digest = _digest(head) if head is not None else None
    registered = next((ref for ref in reversed(group)
                       if ref.role == 'originals' and ref.member.startswith('source.')), None)
    if manual_digest is not None and (registered is None or manual_digest != registered.sha256):
        digest = manual_digest
    parent = registered if registered is not None and registered.sha256 == digest else None
    return digest, parent


class FormInventory:
    def __init__(self, context):
        self.context = context
        self.space = context.capture.space
        self.sources = dbf_inventory(self.space)
        self.records, self.heads = _record_heads(self.space, self.sources)
        self.versions = history_dependencies()

    def signature(self, basis):
        return reference_key(self.context.box.build_identity, self.versions, basis)

    def record(self, coordinate, digest, choices):
        if self.context.mode not in {'offline', 'update'}:
            return None
        signature = self.signature(rows_basis(*coordinate, digest, choices))
        ref = self.records.get(coordinate, {}).get(signature)
        if ref is None or _digest(ref) != digest or not _accepted_record(self.space, ref, choices):
            return None
        state = self.space.store.probe(ref)
        if state == 'conflict':
            raise ValueError(f'Data-space member changed: {ref.relative_path}')
        if state == 'missing':
            return None
        if state == 'restorable':
            self.space.store.restore(ref)
        return ref

    def resolve(self, coordinate, asset, choices, save_originals):
        manual = self.context.store.inspect_file(asset.locator).identity.sha256 if asset is not None else None
        digest, parent = select_form_source(self.sources.get(coordinate, ()), self.heads.get(coordinate), manual)
        if manual is not None and manual != digest:
            asset = None
        item = FormInput(asset=asset, digest=digest)
        if digest is None:
            return item
        item.parent = parent
        if save_originals and asset is None and item.parent is None:
            return item
        item.record = self.record(coordinate, digest, choices)
        if not item.record or self.context.mode == 'rebuild':
            item.technical = verified_technical(self.space, *coordinate, source_sha256=digest,
                                                 inventory=self.sources)
            if item.technical and not analytical_fit(self.space, item.technical):
                item.technical = ()
        return item


def _retained_format(candidate, selected, formats):
    fmt = candidate.reference.metadata.get('format')
    if fmt not in formats and selected is not None:
        fmt = selected.format
    if fmt not in formats:
        fmt = Path(str(candidate.reference.metadata.get('filename', ''))).suffix.lstrip('.').lower()
    return fmt if fmt in formats else None


def plan_forms(context, subjects, first, last, evaluated_at, *, open_end, formats, originals_dir,
               managed, index, probe, save_originals):
    codes = tuple(subjects)
    inventory = FormInventory(context) if managed else None
    allowed = context.mode in {'update', 'refresh'} and (
        inventory is None or inventory.space.network_allowed(FEED.id))
    recheck = managed and allowed and (
        context.mode == 'refresh' or inventory.space.reuse == 'validate')
    local, items, declared = {}, {}, {}
    if managed and not recheck:
        if originals_dir:
            local = {(asset.asset_id[-3:], asset.issue_id): asset
                     for asset in local_publications(context, originals_dir).entries
                     if asset.asset_id[-3:] in codes and first.isoformat() <= asset.issue_id <= last.isoformat()
                     and asset.format in formats}
        for coordinate in inventory.heads.keys() | local.keys():
            code, day = coordinate
            if code not in subjects or not first.isoformat() <= day <= last.isoformat():
                continue
            try:
                item = inventory.resolve(coordinate, local.get(coordinate), subjects[code], save_originals)
            except (RuntimeError, ValueError, OSError, StratboxError) as error:
                item = FormInput(error=error)
            if item.error or item.record or item.technical or item.asset:
                items[coordinate] = item

    closed = True
    for code in codes:
        dates, basis, end = form_calendar(context.box, code, first, last, evaluated_at, open_end=open_end,
            observed_days=(day for form, day in items if form == code))
        declared[code] = dates, basis, end
        closed = closed and basis.closed
    missing = {(code, day) for code, (days, _, _) in declared.items() for day in days
               if (code, day) not in items}
    retained, unavailable = {}, {}
    if managed and not recheck and missing:
        retained = retained_materials(context.box, tuple(source_key(*key) for key in sorted(missing)),
                                      failures=unavailable)
        for key in sorted(missing):
            candidate = retained.get(source_key(*key))
            if candidate is None or not _retained_format(candidate, None, formats):
                continue
            head = inventory.heads.get(key)
            if head is not None and _digest(head) != candidate.reference.identity.sha256:
                # A newer delivery may only exist as selected rows. A different
                # subject selection must not silently resurrect an older archive.
                retained.pop(source_key(*key))
                unavailable[source_key(*key)] = 'forms.original_superseded'
                continue
            items[key] = FormInput(digest=candidate.reference.identity.sha256)
            missing.remove(key)

    discover = (not managed or index is not None or recheck or
                (allowed and (missing or open_end or not closed)))
    index_source = ('data_space' if not discover else 'caller_local' if not managed and originals_dir is not None
                    else 'caller_index' if index is not None else 'publisher_index')
    context.expect('publication_index', (index_source,), source=index_source, required=False)
    listed, ambiguous, index_report, listing_error = {}, set(), None, None
    try:
        if discover:
            query = IssueQuery(mode='range', date_from=first, date_to=last, formats=formats,
                asset_ids=tuple('form-0409' + code for code in codes), ambiguity='report')
            selected, ambiguous, index_report = select_originals(context, query,
                originals_dir=None if managed else originals_dir, index=index)
            listed = {(asset.asset_id[-3:], asset.issue_id): asset for asset in selected}
        context.record(index_source, group='publication_index')
    except (RuntimeError, OSError, ValueError, StratboxError) as error:
        listing_error = {'code': getattr(error, 'code', 'forms.publication_index_failed'), 'message': str(error)}
        context.record(index_source, group='publication_index', status='failed',
                       diagnostic=listing_error['code'], detail=listing_error['message'])
    expected, reports = {}, {}
    existing = set(items)
    for code in codes:
        observed = {day for form, day in existing | listed.keys() | ambiguous if form == code}
        days, basis, end = declared[code]
        if open_end and observed and max(observed) > end.isoformat():
            days, basis, end = form_calendar(context.box, code, first, last, evaluated_at,
                                             open_end=True, observed_days=observed)
        expected[code] = tuple(sorted(set(days) | observed))
        # A reviewed segment can be complete while its unbounded continuation
        # is unknown. A publisher listing witnesses issues, never their absence.
        checked = index_source == 'caller_index' or index_source == 'publisher_index' and allowed
        witnessed = checked and index_report is not None and any(form == code for form, _ in listed)
        complete = window_complete(days, basis, end, last, open_end=open_end,
                                   witnessed=witnessed, observed=observed)
        freshness = ('unavailable' if listing_error else 'local' if not checked
                     else 'verified' if witnessed else 'unconfirmed')
        context.expect(f'form_{code}_issues', expected[code], source='form_calendar_and_observed_index',
                       closed=complete, phase='interpreted', basis_identity=basis.identity)
        report = reports[code] = {'calendar': {'basis_identity': basis.identity, 'closed': complete,
            'open_end': open_end, 'calendar_closed': basis.closed, 'index_checked': witnessed,
            'freshness': freshness, 'observed_through': max(observed, default=None),
            'limits': basis.limitations, 'date_to': end.isoformat(), 'requested_date_to': last.isoformat(),
            'observed_outside_calendar': tuple(sorted(observed - set(days)))}, 'expected': expected[code],
            'subjects': tuple((choice.namespace, choice.subject_id, choice.label) for choice in subjects[code]),
            'issues': {}}
        for day in expected[code]:
            key = code, day
            report['issues'][day] = {'inventory_sources': tuple(name for name, present in
                (('declared_calendar', day in days), ('data_space', key in existing),
                 (index_source, key in listed or key in ambiguous)) if present)}
            if key not in items:
                items[key] = FormInput(asset=listed.get(key),
                    error=ValueError('forms.ambiguous_publication') if key in ambiguous else None)
    if (recheck or not managed and originals_dir is None) and context.mode != 'refresh':
        retained = retained_materials(context.box, tuple(source_key(*key) for key in sorted(items)),
                                      failures=unavailable)
    summary = {'forms': reports, 'index_error': listing_error, 'index_source': index_source,
               'index_identity': index_report.basis_identity if index_report else None}
    return FormPlan(expected, reports, items, inventory, retained, unavailable,
                    allowed and probe and (managed or originals_dir is None), summary)
