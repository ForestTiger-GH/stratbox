"""Finite physical CBR form batches through the ordinary StrategyBox SDK.

Exact dates request their Cartesian form/date membership. A date window selects
actual observed publisher issues; it never synthesizes a monthly calendar.
Caller policy determines whether unobserved coordinates or processing failures
abort the batch or remain explicit in a partially completed delivered archive.
"""
from __future__ import annotations

from contextlib import ExitStack
from datetime import date
import json
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from examples.selective_form_exports import FEED, _checked, _form_asset
from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery


def _json_material(value):
    return Material((json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8'),
        media_type='application/json', source_id=FEED,
        metadata={'representation': 'physical_dbf_task_manifest'})


def export_dbf_batch(box, forms, *, formats, policy, output, issues=(), date_from=None,
                     date_to=None, missing_policy, failure_policy, max_exports=500,
                     max_coordinates=5000, max_archive_bytes=8 * 1024**3):
    """Discover once, fetch each selected archive once and preserve all DBFs.

    ``missing_policy`` is ``reject`` or ``eligible``. ``failure_policy`` is
    ``reject`` or ``record``. An eligible/record result never upgrades source
    completeness: root and per-coordinate manifests retain missing/failure
    dispositions separately from confirmed physical archive delivery.
    """
    if not isinstance(policy, DBFPreservationPolicy) or not policy.include_deleted:
        raise ValueError('Supply an explicit DBFPreservationPolicy with include_deleted=True.')
    if missing_policy not in {'reject', 'eligible'} or failure_policy not in {'reject', 'record'}:
        raise ValueError('Explicit missing and failure policies are required.')
    if type(max_exports) is not int or not 1 <= max_exports <= 5000:
        raise ValueError('max_exports must be between one and 5000.')
    if type(max_coordinates) is not int or not 1 <= max_coordinates <= 5000:
        raise ValueError('max_coordinates must be between one and 5000.')
    asset_ids = tuple(dict.fromkeys(_form_asset(value) for value in forms))
    issues = tuple(dict.fromkeys(date.fromisoformat(str(value)).isoformat() for value in issues))
    formats = tuple(dict.fromkeys(formats))
    if not asset_ids or not formats or any(value not in {'zip', 'rar', 'dbf'} for value in formats):
        raise ValueError('Select forms and ordered ZIP/RAR/DBF format preferences.')
    if issues:
        if date_from is not None or date_to is not None:
            raise ValueError('Choose exact dates or a date window.')
        query = IssueQuery(mode='exact', issues=issues, asset_ids=asset_ids,
            formats=formats, ambiguity='report', max_items=max_coordinates, coverage_intent='selected')
    else:
        if date_from is None or date_to is None:
            raise ValueError('A date window requires both bounds.')
        query = IssueQuery(mode='range', date_from=date.fromisoformat(str(date_from)),
            date_to=date.fromisoformat(str(date_to)), asset_ids=asset_ids,
            formats=formats, ambiguity='report', max_items=max_coordinates, coverage_intent='selected')
    with box.invoke('operation.source.check', target=FeedTarget(FEED), inputs={'query': query}) as observed:
        _checked(observed, 'operation.source.check')
        selection, report = observed.output('selection'), observed.output('report')
        entries = tuple(selection.entries)
    observed_dates = issues or tuple(sorted({asset.issue_id for asset in entries}))
    by_coordinate = {(asset.asset_id, asset.issue_id): asset for asset in entries}
    # Exact dates express caller-owned Cartesian obligations. A window only
    # enumerates actual publisher coordinates: one form's cadence establishes
    # no obligation for another form at the same date.
    coordinates = (tuple((form, issue) for form in asset_ids for issue in observed_dates)
        if issues else tuple(sorted(by_coordinate, key=lambda value: (asset_ids.index(value[0]), value[1]))))
    if len(coordinates) > max_coordinates:
        raise RuntimeError('The selected form/date membership exceeds max_coordinates.')
    missing = tuple(coordinate for coordinate in coordinates if coordinate not in by_coordinate)
    unobserved_forms = tuple(form for form in asset_ids if not any(asset.asset_id == form for asset in entries))
    if missing_policy == 'reject' and (missing or unobserved_forms or report.missing or report.ambiguous or not entries):
        raise RuntimeError('The observed feed does not establish every requested form/date archive.')
    archive_members, exports, outcomes = [], [], []
    member_selection = ArchiveMemberSelection(suffixes=('.dbf',), allow_empty=False)
    for form, issue in coordinates:
        asset = by_coordinate.get((form, issue))
        outcome = {'asset_id': form, 'issue_id': issue, 'exports': [], 'failures': [],
            'status': 'not_observed' if asset is None else 'pending'}
        if asset is not None:
            try:
                with ExitStack() as owned:
                    received = owned.enter_context(box.invoke('operation.material.receive', target=FeedTarget(FEED),
                        inputs={'locator': asset, 'destination': 'originals'}))
                    _checked(received, 'operation.material.receive')
                    if not received.output('assessment').complete:
                        raise RuntimeError('Selected original admission is incomplete.')
                    material, inspection = received.output('material'), received.output('inspection')
                    outcome['original'] = {'sha256': material.identity.sha256, 'size': material.identity.size,
                        'format': inspection.format, 'locator': asset.locator}
                    if inspection.format in {'zip', 'rar'}:
                        unpacked = owned.enter_context(box.invoke('command.archive.unpack',
                            inputs={'material': material, 'selection': member_selection},
                            parameters={'placement': 'staged'}))
                        _checked(unpacked, 'command.archive.unpack')
                        dbfs = tuple(unpacked.output('members'))
                    elif inspection.format == 'dbf':
                        dbfs = (material,)
                    else:
                        raise RuntimeError('The selected original is neither an admitted archive nor a DBF.')
                    outcome['observed_dbf_members'] = len(dbfs)
                    if len(exports) + len(dbfs) > max_exports:
                        raise RuntimeError('The selected DBF count exceeds max_exports.')
                    for dbf in dbfs:
                        name = dbf.metadata.get('member') or dbf.metadata.get('filename')
                        if not name and inspection.format == 'dbf':
                            name = PurePosixPath(urlsplit(asset.locator).path).name
                        try:
                            if not isinstance(name, str) or not name:
                                raise RuntimeError('An admitted DBF has no exact physical member name.')
                            with box.invoke('operation.dbf.export_csv', inputs={'material': dbf,
                                    'policy': policy, 'destination': 'representations'},
                                    parameters={'placement': 'staged'}) as exported:
                                _checked(exported, 'operation.dbf.export_csv')
                                csv_ref = exported.output('csv_reference')
                                evidence_ref = exported.output('evidence_reference')
                                receipts = exported.output('receipts')
                                if (len(receipts) != 2 or any(value.status != 'confirmed' for value in receipts)
                                        or {value.effect_id for value in receipts} != {csv_ref.effect_id, evidence_ref.effect_id}
                                        or not exported.output('physical_assessment').complete):
                                    raise RuntimeError('CSV and full preservation evidence must both be retained.')
                                prefix = f'{form}/{issue}/{name}'
                                archive_members.extend(({'name': prefix + '.csv', 'material': csv_ref},
                                    {'name': prefix + '.preservation.json', 'material': evidence_ref}))
                                value = {'member': name, 'csv_sha256': csv_ref.identity.sha256,
                                    'evidence_sha256': evidence_ref.identity.sha256,
                                    'receipt_ids': [receipt.effect_id for receipt in receipts],
                                    'summary': dict(exported.output('summary'))}
                                outcome['exports'].append(value)
                                exports.append({'asset_id': form, 'issue_id': issue, **value})
                        except Exception as error:
                            if failure_policy == 'reject':
                                raise
                            outcome['failures'].append({'member': name, 'error_type': type(error).__name__,
                                'reason': str(error)[:2048]})
                    outcome['status'] = 'partial' if outcome['failures'] else 'succeeded'
            except Exception as error:
                if failure_policy == 'reject':
                    raise
                outcome['failures'].append({'member': None, 'error_type': type(error).__name__,
                    'reason': str(error)[:2048]})
                outcome['status'] = 'partial' if outcome['exports'] else 'failed'
        outcomes.append(outcome)
        archive_members.append({'name': f'{form}/{issue}/manifest.json', 'material': _json_material(outcome)})
    complete = (bool(outcomes) and all(value['status'] == 'succeeded' for value in outcomes)
        and not unobserved_forms and not report.ambiguous)
    manifest = {'status': 'complete' if complete else 'partial', 'query_identity': query.identity,
        'selection_basis_identity': report.basis_identity,
        'requested_forms': list(asset_ids), 'selected_issue_dates': list(observed_dates),
        'unobserved_forms': list(unobserved_forms),
        'selection_scope': 'exact_requested_dates' if issues else 'observed_publisher_issues_in_window',
        'date_window': None if issues else [query.date_from.isoformat(), query.date_to.isoformat()],
        'source_completeness': 'observed_only', 'publisher_calendar_claimed': False,
        'missing_policy': missing_policy, 'failure_policy': failure_policy,
        'selection_missing': list(report.missing), 'selection_not_observed': list(report.not_observed),
        'selection_ambiguous': list(report.ambiguous), 'outcomes': outcomes,
        'preservation': {'field_order': 'physical', 'row_order': 'physical', 'numeric_values': 'lexical',
            'blank_cells': 'preserved', 'deleted_records': 'included_and_indexed',
            'encoding': policy.encoding, 'encoding_basis': policy.encoding_basis,
            'scoped_encoding_overrides': len(policy.overrides)}}
    archive_members.append({'name': 'task-manifest.json', 'material': _json_material(manifest)})
    with box.invoke('operation.archive.retain', inputs={'members': tuple(archive_members),
            'destination': 'archives', 'named_destination': output}, parameters={'placement': 'staged',
            'compression': 'deflated', 'max_bytes': max_archive_bytes,
            'max_members': 2 * max_exports + max_coordinates + 1, 'policy': 'create_only'}) as retained:
        _checked(retained, 'operation.archive.retain')
        delivery, reference = retained.output('delivery_receipt'), retained.output('reference')
        if delivery.status != 'confirmed' or not retained.output('assessment').complete:
            raise RuntimeError('The outer physical archive delivery is incomplete.')
        return {**manifest, 'exports': exports, 'output': output,
            'archive_sha256': reference.identity.sha256, 'archive_location': reference.location,
            'archive_members': [entry['name'] for entry in retained.output('manifest')],
            'delivery_status': delivery.status, 'delivery_effect_id': delivery.effect_id}
