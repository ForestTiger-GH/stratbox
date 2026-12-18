"""Prepare selected managed inputs for reporting forms."""
from __future__ import annotations
from datetime import date
from hashlib import sha256
from stratbox.sdk.space.intake.staging import _native_file


def _forms(space, task, options, tmp):
    from stratbox.sdk.analytical.forms.calendar import form_now
    from stratbox.sdk.analytical.forms.selection import FORMS
    from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED, FORMATS, manual_forms
    if space.network_allowed(FEED.id) and (space.mode == 'refresh' or space.reuse == 'validate'):
        return
    conversion = task == 'dbf_csv'
    formats = options.get('format_preference', FORMATS)
    prefix = space.routes.resolve('cbr.reporting_forms.f101').prefix
    first = str(options.get('date_from', '2023-01-01' if conversion else '2024-01-01'))
    last = str(options.get('date_to', '2028-01-01') or '9999-12-31') if conversion else str(
        options.get('date_to') or form_now().date())
    codes = {str(code).removeprefix('form-').removeprefix('0409')
             for code in options.get('form_codes', () if conversion else FORMS) or ()}
    days = {date.fromisoformat(str(d)).isoformat() for d in options.get('dates_override') or ()}

    def requested(code, issue):
        return (not codes or code in codes) and (issue in days if days else first <= issue <= last)
    files, conflicts = {}, {}
    from stratbox.sdk.space.acquisition.dbf import dbf_inventory
    retained = {}
    for key, group in dbf_inventory(space).items():
        if not requested(*key):
            continue
        head = group[-1]
        digest = head.metadata.get('source_sha256', head.sha256)
        carrier = next((r for r in reversed(group) if r.role == 'originals'
                        and r.member.startswith('source.') and r.member[7:] in formats and r.sha256 == digest), None)
        if carrier:
            retained[key] = carrier
    if space.mode != 'rebuild':
        manual, conflicts = manual_forms(space._scan_collection(prefix), formats, requested)
        if conflicts and not conversion:
            raise ValueError(next(iter(conflicts.values())))
        files.update((key, item.path) for key, item in manual.items() if key not in conflicts)
    # Open only the chosen revision, and let a new manual delivery supersede it.
    for key, ref in retained.items():
        if key not in files and key not in conflicts:
            state = space.store.probe(ref)
            if conversion and state == 'conflict':
                conflicts[key] = f'Data-space member changed: {ref.relative_path}'
                continue
            if state == 'missing':
                continue
            if state == 'restorable':
                space.store.restore(ref)
            files[key] = _native_file(space, ref, tmp)
    if files:
        options['space_form_files'] = files
    if conflicts:
        options['space_form_conflicts'] = tuple((code, day, reason) for (code, day), reason in sorted(conflicts.items()))
