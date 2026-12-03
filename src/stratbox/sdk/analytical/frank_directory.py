"""Select, archive, and conditionally organize one Frank RG directory."""
from __future__ import annotations

from collections import defaultdict
from csv import DictWriter
from io import StringIO
from pathlib import Path

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material

from ._archive import archive, json_material
from ._measurements import phase
from ._parallel import completed, parallelism
from ._file_originals import RETAIN_BYTES


_FEED = FeedTarget('frank_rg.delivered_reports')
_REPORT = 'selection_report.json'
_MODES = {'archive_only', 'copy_latest', 'rename_remove_old'}


def _catalog(box, location, max_files):
    with box.invoke('command.material.list', inputs={'location': location},
                    parameters={'max_items': max_files}) as listed:
        inventory = listed.require().output('inventory')
    with box.invoke('command.publication.scan', target=_FEED, inputs={'index': inventory},
                    parameters={'max_items': max_files}) as scanned:
        recognized = scanned.require().output('listing').entries
    return inventory, recognized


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
        if len(candidates) > 1:
            identities = {observe(asset).identity for asset in candidates}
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
        actions.append({'action_id': 'latest:' + source_id, 'source': asset.locator,
                        'operation': 'move' if mode == 'rename_remove_old' else 'copy',
                        'destination': str(destination), 'expected_identity': observe(asset).identity})
    if mode == 'rename_remove_old' and not conflicts:
        dependencies = {action['action_id'] for action in actions}
        selected_paths = {asset.locator for asset in selected.values()}
        for index, asset in enumerate(assets, 1):
            if asset.locator in selected_paths:
                continue
            latest_action = 'latest:' + asset.source_id
            actions.append({'action_id': f'old:{index}', 'source': asset.locator,
                            'operation': 'delete', 'expected_identity': observe(asset).identity,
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
    with phase(context, 'acquisition'), completed(context.box, jobs, window=parallelism(context)) as results:
        for identity, result in results:
            references[identity] = result.require().output('reference')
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
    with context.box.invoke('command.material.maintenance_plan', inputs={'inventory': inventory},
                            parameters={**parameters, 'actions': tuple(plan_actions)}) as prepared:
        plan = prepared.require().output('plan')
    with context.box.invoke('command.material.maintenance_apply', inputs={'plan': plan}, parameters={
        **parameters, 'require_preservation': True, 'preserve_sources': True,
    }) as applied:
        outcomes = tuple(dict(value) for value in applied.outputs.get('outcomes', ()))
        diagnostic_ids = [item.diagnostic_id for item in applied.diagnostics]
        return applied.outcome, outcomes, diagnostic_ids


def run(context, *, input_dir='/content', cleanup_mode='archive_only', confirmation=None,
        zip_compression='stored', include_report_in_zip=True, show_catalog=True,
        max_files=1000, max_archive_gib=16):
    """Run one reviewed selection and optionally apply exact file mutations.

    Rename-and-remove requires a preview before any mutations. Its
    confirmation binds the source versions, paths and requested actions.
    """
    if cleanup_mode not in _MODES or zip_compression not in {'stored', 'deflated'}:
        raise ValueError('Select a supported cleanup mode and ZIP compression.')
    if type(max_files) is not int or not 1 <= max_files <= 10000:
        raise ValueError('Choose an integer file limit from 1 to 10000.')
    if type(max_archive_gib) is not int or max_archive_gib <= 0:
        raise ValueError('Choose a positive integer ZIP limit in GiB.')
    max_bytes = max_archive_gib * 1024**3
    folder = Path(input_dir).expanduser().resolve(strict=True)
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    location = context.relative(folder)
    with phase(context, 'discovery'):
        inventory, recognized = _catalog(context.box, location, max_files)
    recognized_by_path = {asset.locator: asset for asset in recognized}
    versions = {}

    def observe(asset):
        location = asset.locator
        if location not in versions:
            versions[location] = context.store.inspect_file(location)
        return versions[location]

    selected, conflicts, duplicates = _latest_candidates(recognized, observe)
    if not recognized:
        raise ValueError('The selected directory contains no recognized Frank RG reports.')
    actions = _planned_actions(recognized, selected, conflicts, cleanup_mode, observe)
    selection = []
    for asset in selected.values():
        version = observe(asset)
        selection.append({'source_id': asset.source_id, 'issue_id': asset.issue_id, 'path': asset.locator,
                          'canonical_filename': asset.metadata['canonical_filename'],
                          'sha256': version.identity.sha256, 'bytes': version.identity.size})
    names = [item['canonical_filename'] for item in selection]
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError('The selected report families have conflicting archive names.')
    planned = [{**{key: value for key, value in action.items() if key != 'expected_identity'},
                'source_sha256': action['expected_identity'].sha256} for action in actions]
    digest = fingerprint((location, cleanup_mode, zip_compression, include_report_in_zip,
                          tuple(sorted((path, item.identity, item.revision) for path, item in versions.items())),
                          tuple(actions), tuple(selection), conflicts))
    report = {'confirmation': digest, 'input_directory': location, 'cleanup_mode': cleanup_mode,
              'zip_compression': zip_compression, 'selected': selection, 'duplicate_resolutions': duplicates,
              'unknown_files': [row['path'] for row in inventory if row['path'] not in recognized_by_path],
              'conflicts': conflicts, 'inventory_count': len(inventory), 'recognized_count': len(recognized),
              'planned_actions': planned}
    context.materialize(json_material(report, _REPORT), _REPORT, role='report')
    if show_catalog:
        _publish_catalog(context, recognized, selected)

    preview = cleanup_mode == 'rename_remove_old' and bool(conflicts or actions and confirmation != digest)
    if preview or not selected:
        for source_id in {*selected, *conflicts}:
            if source_id in conflicts:
                context.record(source_id, status='failed', detail=conflicts[source_id])
            else:
                context.record(source_id, detail='previewed')
        return {'phase': 'blocked' if conflicts else 'awaiting_confirmation',
                'confirmation': digest, 'planned_actions': len(actions)}

    references = _retain_files(context, selected.values(), observe, max_bytes)
    members = {}
    for asset in selected.values():
        identity = observe(asset).identity
        members[asset.metadata['canonical_filename']] = references[identity]
    if include_report_in_zip:
        members[_REPORT] = json_material(report, _REPORT)
    reference, _, _ = archive(context, members, scope='frank_rg.latest', expected_names=members,
                              compression=zip_compression, max_bytes=max_bytes)
    archive_name = f'FRG_latest_{len(selected)}_families_{reference.identity.sha256[:16]}.zip'
    context.materialize(reference, archive_name)

    errors = dict(conflicts)
    if actions:
        remaining = tuple(recognized_by_path[action['source']] for action in actions
                          if action['expected_identity'] not in references)
        if remaining:
            references.update(_retain_files(context, remaining, observe, max_bytes))
        outcome, outcomes, diagnostic_ids = _apply(context, location, inventory, actions, references)
        backup_paths = {action['source']: references[action['expected_identity']].location for action in actions
                        if action['operation'] in {'move', 'delete'}}
        report_name = 'FRG_maintenance_report.json'
        context.materialize(json_material({'archive': archive_name, 'archive_sha256': reference.identity.sha256,
                                           'outcome': outcome, 'actions': outcomes, 'diagnostic_ids': diagnostic_ids,
                                           'retained_originals': backup_paths},
                                          report_name), report_name, role='report')
        completed = {item['action_id']: item for item in outcomes}
        for action in actions:
            result = completed.get(action['action_id'])
            if result is None or result['outcome'] != 'succeeded':
                errors[recognized_by_path[action['source']].source_id] = result or {'outcome': outcome}
    for source_id in sorted({*selected, *errors}):
        if source_id in errors:
            context.record(source_id, status='failed', detail=errors[source_id])
        else:
            context.record(source_id, detail={'issue_id': selected[source_id].issue_id})
    return {'phase': 'archived', 'families': len(selected), 'planned_actions': len(actions)}
