"""Select, archive, and conditionally organize one Frank RG directory."""
from __future__ import annotations

from collections import defaultdict
from csv import DictWriter
from dataclasses import dataclass
from io import StringIO
from pathlib import Path

from stratbox.actions.model.targets import FeedTarget
from stratbox.core.limits import BudgetMeter, ExecutionBudget
from stratbox.domains.russia.frank_rg.common.recognition import RULES
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.errors import StratboxError, StratboxValueError
from stratbox.shared.identity import ByteIdentity

from stratbox.sdk.analytical._archive import archive, json_material
from stratbox.actions.operations.originals.material.retain_local import RETAIN_BYTES
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical.execution.parallel import parallelism


_FEED = FeedTarget('frank_rg.delivered_reports')
_REPORT = 'selection_report.json'
_ARCHIVE = 'FRG_latest.zip'
_FAMILIES = tuple(rule.source_id for rule in RULES)
_GROUP = 'report_families'
_MODES = {'archive_only', 'copy_latest', 'rename_remove_old'}


@dataclass(frozen=True)
class _RegisteredVersion:
    identity: ByteIdentity
    revision: str


def _catalog(context, location, max_files, registered=None):
    with context.invoke('command.material.list', inputs={'location': location},
                        parameters={'max_items': max_files}) as listed:
        inventory = listed.require().output('inventory')
    known, older = [], []
    for path, ref in (registered or {}).items():
        meta = ref.metadata
        if not meta.get('issue_order') or not meta.get('canonical_filename') or context.mode in {'refresh', 'rebuild'}:
            older.append({'path': path, 'filename': meta['filename'], 'size': ref.size})
            continue
        known.append(PublicationAsset(meta['target'], meta['issue'], 'main', path, meta['format'],
            {'filename': meta['filename'], 'size': ref.size, 'issue_order': meta['issue_order'],
             'canonical_filename': meta['canonical_filename']}))
    rows = (*inventory, *older) if registered else inventory
    if not rows and known:
        return rows, tuple(known), ()
    with context.invoke('command.publication.scan', target=_FEED, inputs={'index': rows},
                        parameters={'max_items': max_files}) as scanned:
        listing = scanned.require().output('listing')
    return rows, (*listing.entries, *known), listing.assessment.findings


def _families(expected_families):
    if expected_families is None:
        return _FAMILIES
    if not isinstance(expected_families, (tuple, list)) or not expected_families:
        raise ValueError('Choose a nonempty list of expected Frank RG family IDs.')
    if (any(not isinstance(family, str) or family not in _FAMILIES for family in expected_families)
            or len(set(expected_families)) != len(expected_families)):
        raise ValueError('Expected Frank RG families must be distinct IDs from the Frank RG catalog.')
    return tuple(family for family in _FAMILIES if family in expected_families)


def _versions(versions):
    return tuple(sorted((path, value.identity, value.revision) for path, value in versions.items()))


def _recheck_maintenance(context, location, max_files, families, assets, versions, actions):
    _, current, _ = _catalog(context, location, max_files)
    observed = tuple(asset.locator for asset in current if asset.source_id in families)
    if observed != tuple(asset.locator for asset in assets):
        return 'frank_rg.maintenance_inventory_changed'
    for path, version in versions.items():
        try:
            revision = context.store.current_revision(path)
        except (OSError, ValueError):
            return 'frank_rg.maintenance_source_changed'
        if version.revision != revision:
            return 'frank_rg.maintenance_source_changed'
    if any((destination := Path(action['destination'])).exists() or destination.is_symlink()
           for action in actions if action['operation'] in {'copy', 'move'}):
        return 'frank_rg.maintenance_destination_changed'
    return None


def _latest_candidates(recognized, observe):
    groups = defaultdict(list)
    for asset in recognized:
        groups[asset.source_id].append(asset)
    selected, issues, duplicates = {}, {}, []
    for source_id, entries in sorted(groups.items()):
        newest = max(asset.metadata['issue_order'] for asset in entries)
        candidates = sorted((asset for asset in entries if asset.metadata['issue_order'] == newest),
                            key=lambda asset: (asset.metadata['filename'] != asset.metadata['canonical_filename'],
                                               asset.locator))
        winner = candidates[0]
        try:
            identities = {observe(asset).identity for asset in candidates}
        except (StratboxError, OSError) as exc:
            if getattr(exc, 'outcome', None) == 'cancelled':
                raise
            issues[source_id] = {'code': getattr(exc, 'code', 'frank_rg.member_unavailable'),
                                 'paths': [asset.locator for asset in candidates]}
            continue
        if len(candidates) > 1:
            if len(identities) > 1:
                issues[source_id] = {'code': 'frank_rg.conflicting_latest',
                                     'paths': [asset.locator for asset in candidates]}
                continue
            duplicates.append({'source_id': source_id, 'selected': winner.locator,
                               'alternatives': [asset.locator for asset in candidates[1:]],
                               'sha256': observe(winner).identity.sha256})
        selected[source_id] = winner
    return selected, issues, duplicates


def _planned_actions(assets, selected, conflicts, mode, observe):
    if mode == 'archive_only':
        return []
    actions = []
    for source_id, asset in selected.items():
        source = Path(asset.locator)
        destination = source.with_name(asset.metadata['canonical_filename'])
        if source == destination:
            continue
        if destination.exists() or destination.is_symlink():
            conflicts[source_id] = {'code': 'frank_rg.destination_occupied',
                                    'paths': [str(source), str(destination)]}
            continue
        version = observe(asset)
        actions.append({'action_id': 'latest:' + source_id, 'source': asset.locator,
                        'operation': 'move' if mode == 'rename_remove_old' else 'copy',
                        'destination': str(destination), 'expected_identity': version.identity,
                        'expected_source_revision': version.revision})
    if mode == 'rename_remove_old' and not conflicts:
        dependencies = {action['action_id'] for action in actions}
        selected_paths = {asset.locator for asset in selected.values()}
        for index, asset in enumerate(assets, 1):
            if asset.locator in selected_paths:
                continue
            latest_action = 'latest:' + asset.source_id
            version = observe(asset)
            actions.append({'action_id': f'old:{index}', 'source': asset.locator,
                            'operation': 'delete', 'expected_identity': version.identity,
                            'expected_source_revision': version.revision,
                            'depends_on': (latest_action,) if latest_action in dependencies else ()})
    return actions


def _retain_files(context, assets, observe, max_bytes):
    """Keep dependent read and retention steps inside each ordinary plan."""
    selected = {observe(asset).identity: asset for asset in assets}
    snapshot = context.box.overlay(RETAIN_BYTES)
    destination = context.relative(context.workspace / 'retained' / 'frank-originals')
    jobs = tuple((identity, RETAIN_BYTES.id, {
        'inputs': {'location': asset.locator, 'destination': destination},
        'parameters': {'expected_identity': identity, 'max_bytes': max_bytes},
        'snapshot': snapshot,
    }) for identity, asset in selected.items())
    references = {}
    with phase(context, 'acquisition'), context.completed(jobs, window=parallelism(context)) as results:
        for identity, result in results:
            result.require()
            if result.output('receipt').status != 'confirmed':
                raise RuntimeError('A Frank RG input has no confirmed retention receipt.')
            references[identity] = result.output('reference')
    return references


def _publish_catalog(context, recognized, selected):
    text = StringIO(newline='')
    writer = DictWriter(text, fieldnames=('source_id', 'issue_id', 'filename', 'canonical_filename', 'selected'))
    writer.writeheader()
    for asset in recognized:
        writer.writerow({'source_id': asset.source_id, 'issue_id': asset.issue_id,
                         'filename': asset.metadata['filename'],
                         'canonical_filename': asset.metadata['canonical_filename'],
                         'selected': asset == selected.get(asset.source_id)})
    context.materialize(Material(text.getvalue().encode('utf-8-sig'), 'text/csv'), 'FRG_catalog.csv', role='report')


def _apply(context, location, inventory, actions, references):
    plan_actions = []
    for action in actions:
        reference = references[action['expected_identity']]
        edit = {**action, 'prerequisites': (reference,)}
        if action['operation'] == 'copy':
            edit['retained_ancestor'] = reference
        plan_actions.append(edit)
    parameters = {'scope': location, 'max_actions': max(1000, len(plan_actions))}
    with context.invoke('command.material.maintenance_plan', inputs={'inventory': inventory},
                            parameters={**parameters, 'actions': tuple(plan_actions)}) as prepared:
        plan = prepared.require().output('plan')
    with context.invoke('command.material.maintenance_apply', inputs={'plan': plan}, parameters={
        **parameters, 'require_preservation': True, 'preserve_sources': True,
    }) as applied:
        outcomes = tuple(dict(value) for value in applied.outputs.get('outcomes', ()))
        diagnostics = [{'id': item.diagnostic_id, 'code': item.code} for item in applied.diagnostics]
        return applied.outcome, outcomes, diagnostics


def _selection_summary(selected, observe):
    selection = []
    for asset in selected.values():
        version = observe(asset)
        selection.append({'source_id': asset.source_id, 'issue_id': asset.issue_id, 'path': asset.locator,
                          'canonical_filename': asset.metadata['canonical_filename'],
                          'sha256': version.identity.sha256, 'bytes': version.identity.size})
    names = [item['canonical_filename'] for item in selection]
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError('The selected report families have conflicting archive names.')
    return selection


def _maintain(context, *, location, max_files, inventory, families, scoped, actions, versions, references,
              max_member_bytes, observe, confirmation):
    by_path = {asset.locator: asset for asset in scoped}
    remaining = tuple(by_path[action['source']] for action in actions
                      if action['expected_identity'] not in references)
    if remaining:
        references.update(_retain_files(context, remaining, observe, max_member_bytes))
    backups = {action['source']: {
        'location': references[action['expected_identity']].location,
        'effect_id': references[action['expected_identity']].effect_id,
        'sha256': action['expected_identity'].sha256,
    } for action in actions}
    review_name = 'FRG_maintenance_backups.json'
    context.materialize(json_material({'confirmation': confirmation, 'backups': backups}, review_name),
                        review_name, role='report')
    invalid = _recheck_maintenance(context, location, max_files, families, scoped, versions, actions)
    if invalid:
        return 'blocked', (), ({'code': invalid},), backups
    try:
        outcome, outcomes, diagnostics = _apply(context, location, inventory, actions, references)
    except (StratboxError, OSError) as exc:
        if getattr(exc, 'outcome', None) == 'cancelled':
            raise
        outcome, outcomes, diagnostics = (getattr(exc, 'outcome', 'failed'), (),
            ({'code': getattr(exc, 'code', 'frank_rg.maintenance_failed')},))
    return outcome, outcomes, diagnostics, backups


def _accept_deliveries(context, scoped, selected, observe, max_member_bytes, registered):
    """Retain all unambiguous issues and expose just the selected latest editions."""
    groups = defaultdict(list)
    for asset in scoped:
        groups[asset.source_id, asset.issue_id].append(asset)
    unambiguous = []
    for (source_id, _), group in groups.items():
        # A conflicting delivery never becomes an implicit latest revision.
        if len({observe(asset).identity for asset in group}) == 1:
            winner = selected.get(source_id)
            unambiguous.append(winner if winner in group else group[0])
    new = tuple(asset for asset in unambiguous if asset.locator not in registered)
    references = _retain_files(context, new, observe, max_member_bytes) if new else {}
    for asset in unambiguous:
        if asset.locator in registered:
            if asset == selected.get(asset.source_id):
                context.capture.select(registered[asset.locator])
            continue
        context.capture.original(asset.source_id, asset.issue_id, references[observe(asset).identity],
            asset.metadata['filename'], metadata={'format': asset.format, 'attribution': 'delivery_name',
            'canonical_filename': asset.metadata['canonical_filename'], 'issue_order': asset.metadata['issue_order'],
            'workbook_validation': 'container_and_preview.v1'},
            selected=asset == selected.get(asset.source_id))


def run(context, *, input_dir='/content', cleanup_mode='archive_only', confirmation=None,
        zip_compression='stored', include_report_in_zip=True, show_catalog=True,
        max_files=1000, max_archive_gib=16, expected_families=None, allow_partial=True,
        max_member_bytes=None, max_unpacked_bytes=None, registered_reports=(), inventory_problem=None,
        rejected_reports=()):
    """Qualify the requested report families and archive their exact latest bytes."""
    if context.capture is None and (registered_reports or inventory_problem or rejected_reports):
        raise ValueError('Managed reports require a data space.')
    registered = {ref.key: ref for ref in registered_reports}
    if context.capture is not None and cleanup_mode != 'archive_only':
        raise ValueError('A managed selection cannot modify source deliveries.')
    if cleanup_mode not in _MODES or zip_compression not in {'stored', 'deflated'}:
        raise ValueError('Select a supported cleanup mode and ZIP compression.')
    if type(max_files) is not int or not 1 <= max_files <= 10000:
        raise ValueError('Choose an integer file limit from 1 to 10000.')
    if type(max_archive_gib) is not int or max_archive_gib <= 0:
        raise ValueError('Choose a positive integer ZIP limit in GiB.')
    if any(type(value) is not bool for value in (include_report_in_zip, show_catalog, allow_partial)):
        raise TypeError('Frank RG output switches must be booleans.')
    families = _families(expected_families)
    max_bytes = max_archive_gib * 1024**3
    max_member_bytes = max_bytes if max_member_bytes is None else max_member_bytes
    max_unpacked_bytes = max_bytes if max_unpacked_bytes is None else max_unpacked_bytes
    if any(type(value) is not int or value < 1 for value in (max_member_bytes, max_unpacked_bytes)):
        raise ValueError('Choose positive byte limits for a Frank RG member and the unpacked archive.')
    context.expect(_GROUP, families, source='frank_rg.delivered_reports', phase='discovery')
    context.require_product('selection_report', _REPORT, role='report')
    if context.capture is None:
        context.require_product('archive', _ARCHIVE)
    context.allow_partial = allow_partial
    if inventory_problem:
        for family in families:
            context.record(family, group=_GROUP, status='not_attempted', diagnostic=inventory_problem)
        details = {'phase': 'blocked', 'coverage': 'unknown', 'inventory_complete': False,
                   'reason': inventory_problem['code'], 'diagnostic': inventory_problem,
                   'max_files': max_files, 'expected_families': families}
        context.materialize(json_material(details, _REPORT), _REPORT, role='report', product_key='selection_report')
        return details
    folder = Path(input_dir).expanduser().resolve(strict=True)
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    location = context.relative(folder)
    with phase(context, 'discovery'):
        inventory, recognized, findings = _catalog(context, location, max_files, registered)
    recognized_by_path = {asset.locator for asset in recognized}
    scoped = tuple(asset for asset in recognized if asset.source_id in families)
    versions = {}

    def observe(asset):
        path = asset.locator
        if path not in versions:
            size = asset.metadata['size']
            if size is not None and size > max_member_bytes:
                raise StratboxValueError('archive.member_size_limit')
            if path in registered:
                ref = registered[path]
                if asset.source_id != ref.metadata['target'] or asset.issue_id != ref.metadata['issue']:
                    raise ValueError('The retained report belongs to another family or issue.')
                versions[path] = _RegisteredVersion(ByteIdentity(ref.sha256, ref.size), ref.key)
            else:
                with phase(context, 'discovery'):
                    versions[path] = context.store.inspect_file_budgeted(path,
                        budget=BudgetMeter(ExecutionBudget(input_bytes=max_member_bytes)))
        return versions[path]

    selected, family_conflicts, duplicates = _latest_candidates(scoped, observe)
    selection = _selection_summary(selected, observe)
    by_family = {item['source_id']: item for item in selection}
    missing = tuple(family for family in families if family not in selected and family not in family_conflicts)
    for family in families:
        if family in family_conflicts:
            context.record(family, group=_GROUP, status='failed', detail=family_conflicts[family])
        elif family in selected:
            context.record(family, group=_GROUP, detail=by_family[family])
        else:
            context.record(family, group=_GROUP, status='missing', diagnostic={'code': 'frank_rg.family_missing'})
    if rejected_reports:
        context.expect('rejected_workbooks', range(len(rejected_reports)), source='frank_rg.delivered_reports',
                       phase='discovery')
        for index, rejection in enumerate(rejected_reports):
            context.record(str(index), group='rejected_workbooks', status='failed',
                           diagnostic=rejection['code'], detail=rejection)
    complete = not missing and not family_conflicts and not rejected_reports
    maintenance_conflicts = dict(family_conflicts)
    actions = []
    if cleanup_mode != 'rename_remove_old' or complete:
        try:
            actions = _planned_actions(scoped, selected, maintenance_conflicts, cleanup_mode, observe)
        except (StratboxError, OSError) as exc:
            if getattr(exc, 'outcome', None) == 'cancelled':
                raise
            maintenance_conflicts['inventory'] = {'code': getattr(exc, 'code', 'frank_rg.member_unavailable')}
    cleanup_blocked = cleanup_mode == 'rename_remove_old' and (not complete or bool(maintenance_conflicts))
    if cleanup_blocked:
        actions = []
    digest = fingerprint((location, cleanup_mode, families, zip_compression, include_report_in_zip, allow_partial,
                          _versions(versions), tuple(actions), tuple(selection), maintenance_conflicts))
    planned = [{**{key: value for key, value in action.items() if key != 'expected_identity'},
                'source_sha256': action['expected_identity'].sha256} for action in actions]
    cleanup_status = ('blocked' if cleanup_blocked or maintenance_conflicts and not actions and cleanup_mode == 'copy_latest'
                      else 'awaiting_confirmation'
                      if cleanup_mode == 'rename_remove_old' and actions and confirmation != digest else
                      'ready' if actions else 'not_requested' if cleanup_mode == 'archive_only' else 'no_changes')
    member_names = tuple(item['canonical_filename'] for item in selection)
    if include_report_in_zip:
        member_names = (*member_names, _REPORT)
    validation = ('container_and_preview.v1' if context.capture is not None else 'inventory_and_transfer_only')
    report = {'confirmation': digest, 'input_directory': location, 'cleanup_mode': cleanup_mode,
              'validation_scope': validation, 'rejected_reports': rejected_reports,
              'zip_compression': zip_compression, 'selected': selection, 'duplicate_resolutions': duplicates,
              'unknown_files': [row['path'] for row in inventory if row['path'] not in recognized_by_path],
              'recognition_findings': findings,
              'expected_families': families, 'missing_families': missing, 'family_conflicts': family_conflicts,
              'maintenance_conflicts': maintenance_conflicts, 'archive_members': member_names if selection else (),
              'coverage': 'complete' if complete else 'partial' if selection else 'none',
              'inventory_count': len(inventory), 'recognized_count': len(recognized),
              'planned_actions': planned}
    if context.capture is None:
        context.require_product('archive', _ARCHIVE, members=member_names if selection else ())
    else:
        report.update(inventory_complete=True, inventory_count=len(recognized) + len(report['unknown_files']) + len(rejected_reports),
                      registered_count=len(registered))
        report.pop('archive_members')
        report.pop('zip_compression')
        if complete or allow_partial:
            _accept_deliveries(context, scoped, selected, observe, max_member_bytes, registered)
    report_material = json_material(report, _REPORT)
    context.materialize(report_material, _REPORT, role='report', product_key='selection_report')
    if show_catalog:
        _publish_catalog(context, recognized, selected)

    metrics = {'phase': cleanup_status if cleanup_status in {'blocked', 'awaiting_confirmation'} else 'archived',
               'maintenance_status': cleanup_status, 'confirmation': digest,
               'validation_scope': validation, 'rejected_reports': rejected_reports,
               'families': len(selected), 'expected_families': len(families), 'planned_actions': len(actions)}
    if context.capture is not None:
        metrics.update(inventory_complete=True,
                       reused_families=sum(asset.locator in registered for asset in selected.values()))
        metrics['phase'] = 'selected' if selected and (complete or allow_partial) else 'blocked'
        return metrics
    if not selected or (not complete and not allow_partial):
        metrics['phase'] = 'blocked'
        context.fail_product('archive', diagnostic={'code': 'frank_rg.archive_members_unavailable'})
        return metrics

    references = _retain_files(context, selected.values(), observe, max_member_bytes)
    members = {asset.metadata['canonical_filename']: references[observe(asset).identity]
               for asset in selected.values()}
    if include_report_in_zip:
        members[_REPORT] = report_material
    reference, _, _ = archive(context, members, scope='frank_rg.latest', expected_names=member_names,
                              compression=zip_compression, max_bytes=max_bytes,
                              max_member_bytes=max_member_bytes, max_unpacked_bytes=max_unpacked_bytes)
    context.materialize(reference, _ARCHIVE, product_key='archive', members=member_names)
    metrics['archive_sha256'] = reference.identity.sha256

    if cleanup_status == 'ready':
        try:
            outcome, outcomes, diagnostics, backups = _maintain(context, location=location,
                max_files=max_files, inventory=inventory, families=families, scoped=scoped, actions=actions,
                versions=versions, references=references, max_member_bytes=max_member_bytes,
                observe=observe, confirmation=digest)
        except (StratboxError, OSError) as exc:
            if isinstance(exc, StratboxError) and exc.outcome == 'cancelled':
                raise
            outcome, outcomes, diagnostics, backups = (getattr(exc, 'outcome', 'failed'), (),
                ({'code': getattr(exc, 'code', 'frank_rg.maintenance_failed')},), {})
        metrics['maintenance_status'] = outcome
        report_name = 'FRG_maintenance_report.json'
        context.materialize(json_material({'archive': _ARCHIVE, 'archive_sha256': reference.identity.sha256,
                                           'outcome': outcome, 'actions': outcomes, 'diagnostics': diagnostics,
                                           'retained_originals': {path: value['location'] for path, value in backups.items()}},
                                          report_name), report_name, role='report')
    return metrics
