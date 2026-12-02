"""Reviewable delivered-report organization through ordinary SDK Actions.

Filename competence determines report identity and issue order only. Conflicting
same-issue bytes require an explicit preferred path. Every mutable transition
uses exact observed identities and confirmed preservation prerequisites.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey


def _checked(result, action):
    if result.outcome != 'succeeded':
        raise RuntimeError(f'{action}: {result.outcome}: {result.diagnostics}')
    return result


@dataclass(frozen=True)
class FrankDirectoryPlan:
    location: str
    inventory: tuple
    actions: tuple
    recognized: tuple
    selected_latest: tuple[str, ...]
    preserve_paths: tuple[str, ...]
    materials: tuple
    conflicts: tuple
    unclassified: tuple[str, ...]
    archive_latest: bool

    @property
    def digest(self):
        return fingerprint((self.location, self.inventory, self.actions,
            self.recognized, self.selected_latest, self.preserve_paths,
            tuple((path, material.identity) for path, material in self.materials),
            self.conflicts, self.unclassified, self.archive_latest))


def preview_frank_directory(box, *, location='.', delete_others=False,
        replace_existing=False, archive_latest=False, preferred_paths=None,
        max_files=200):
    """Classify delivered names and prepare exact conditional file actions.

    Unknown files remain visible and untouched. ``delete_others`` selects only
    recognized older issues and equal-byte duplicates. An explicit preferred
    path resolves conflicting bytes for one ``(source_id, issue_id)`` pair.
    Preview performs reads and creates no files.
    """
    if type(max_files) is not int or not 1 <= max_files <= 1000:
        raise ValueError('Choose a finite delivered directory of at most 1000 files.')
    preferred_paths = dict(preferred_paths or {})
    with box.invoke('command.material.list', inputs={'location': location},
            parameters={'max_items': max_files}) as listed:
        inventory = _checked(listed, 'command.material.list').output('inventory')
    with box.invoke('command.publication.scan', target=FeedTarget('frank_rg.delivered_reports'),
            inputs={'index': inventory}, parameters={'max_items': max_files}) as scanned:
        listing = _checked(scanned, 'command.publication.scan').output('listing')
    materials = {}
    for asset in listing.entries:
        with box.invoke('command.material.read', inputs={'location': asset.locator}) as read:
            materials[asset.locator] = _checked(read, 'command.material.read').output('material')
    grouped = {}
    for asset in listing.entries:
        grouped.setdefault((asset.source_id, asset.issue_id), []).append(asset)
    selected, duplicates, conflicts = [], [], []
    for key, candidates in grouped.items():
        requested = preferred_paths.get(key)
        if requested is not None:
            matches = [asset for asset in candidates if asset.locator == requested]
            if len(matches) != 1:
                raise ValueError('A preferred version must identify an observed path in its exact issue group.')
            winner = matches[0]
        elif len({materials[asset.locator].identity for asset in candidates}) == 1:
            winner = min(candidates, key=lambda asset: (
                PurePosixPath(asset.locator).name != asset.metadata['canonical_filename'], asset.locator))
        else:
            conflicts.append({'source_id': key[0], 'issue_id': key[1],
                'paths': tuple(asset.locator for asset in candidates), 'reason': 'same_issue_bytes_conflict'})
            continue
        selected.append(winner)
        duplicates.extend(asset for asset in candidates if asset != winner)
    latest = {}
    for asset in selected:
        previous = latest.get(asset.source_id)
        if previous is None or asset.metadata['issue_order'] > previous.metadata['issue_order']:
            latest[asset.source_id] = asset
    unresolved_sources = {item['source_id'] for item in conflicts}
    actions, preserve = [], set()
    paths = {str(item['path']) for item in inventory}
    def action(source, operation, **values):
        result = {'action_id': 'delivered-' + str(len(actions) + 1), 'source': source,
            'operation': operation, 'expected_identity': materials[source].identity, **values}
        actions.append(result)
        preserve.add(source)
        return result['action_id']
    for source_id, asset in sorted(latest.items()):
        if source_id in unresolved_sources:
            continue
        source = asset.locator
        destination = str(PurePosixPath(source).with_name(asset.metadata['canonical_filename']))
        if archive_latest:
            preserve.add(source)
        if source == destination:
            continue
        if destination not in paths:
            action(source, 'move', destination=destination)
        elif materials.get(destination) is not None and materials[destination].identity == materials[source].identity:
            if delete_others:
                action(source, 'delete')
        elif replace_existing:
            if destination not in materials:
                with box.invoke('command.material.read', inputs={'location': destination}) as read:
                    materials[destination] = _checked(read, 'command.material.read').output('material')
            preserve.add(destination)
            copied = action(source, 'copy', destination=destination, policy='replace_if_matches',
                expected_destination=materials[destination].identity)
            action(source, 'delete', depends_on=(copied,))
        else:
            conflicts.append({'source_id': source_id, 'issue_id': asset.issue_id,
                'paths': (source, destination), 'reason': 'replacement_requires_explicit_policy'})
    if delete_others:
        used = {item['source'] for item in actions}
        overwritten = {item.get('destination') for item in actions if item['operation'] == 'copy'}
        for asset in (*selected, *duplicates):
            if (asset.source_id in unresolved_sources or asset.locator in used or asset.locator in overwritten
                    or latest.get(asset.source_id) == asset):
                continue
            action(asset.locator, 'delete')
            used.add(asset.locator)
    recognized = tuple({'source_id': asset.source_id, 'issue_id': asset.issue_id,
        'path': asset.locator, 'canonical_filename': asset.metadata['canonical_filename'],
        'identity': materials[asset.locator].identity} for asset in listing.entries)
    recognized_paths = {asset.locator for asset in listing.entries}
    return FrankDirectoryPlan(location, tuple(inventory), tuple(actions), recognized,
        tuple(sorted(asset.locator for asset in latest.values() if asset.source_id not in unresolved_sources)),
        tuple(sorted(preserve)), tuple(sorted(materials.items())), tuple(conflicts),
        tuple(sorted(paths - recognized_paths)), archive_latest)


def apply_frank_directory(box, plan, *, reviewed_digest, archive_destination='archives'):
    """Preserve reviewed bytes, then apply their conditional mutation plan."""
    if not isinstance(plan, FrankDirectoryPlan) or reviewed_digest != plan.digest:
        raise ValueError('The exact reviewed delivered-directory plan is required.')
    if plan.conflicts:
        raise ValueError('Resolve the reviewed report-version conflicts before applying this plan.')
    materials = dict(plan.materials)
    prerequisites, archive = (), None
    if plan.preserve_paths:
        names = tuple(PurePosixPath(path).name for path in plan.preserve_paths)
        if len(set(names)) != len(names):
            raise ValueError('Archive paths must be unique within the selected directory scope.')
        expected = ExpectationSet('delivered-directory:' + plan.digest, plan.digest,
            required=tuple(MemberKey('archive_member', 'delivered-directory:' + plan.digest,
                (('name', name),)) for name in names), closed=True)
        members = tuple({'name': name, 'material': materials[path]}
            for name, path in zip(names, plan.preserve_paths))
        with box.invoke('scenario.archive.originals', inputs={'members': members,
                'expected': expected, 'destination': archive_destination}) as retained:
            _checked(retained, 'scenario.archive.originals')
            if not retained.output('assessment').complete or retained.output('receipt').status != 'confirmed':
                raise RuntimeError('The reviewed originals have no complete confirmed preservation archive.')
            reference = retained.output('reference')
            prerequisites = ({'reference': reference, 'archive_members': tuple(
                {'name': name, 'identity': materials[path].identity}
                for name, path in zip(names, plan.preserve_paths))},)
            archive = {'reference': reference, 'manifest': retained.output('manifest'),
                'receipt': retained.output('receipt')}
    if not plan.actions:
        return {'digest': plan.digest, 'archive': archive, 'receipts': (), 'outcomes': (),
            'recognized': plan.recognized, 'unclassified': plan.unclassified}
    with box.invoke('command.material.maintenance_plan', inputs={
            'inventory': plan.inventory, 'prerequisites': prerequisites},
            parameters={'actions': plan.actions, 'scope': plan.location}) as prepared:
        exact = _checked(prepared, 'command.material.maintenance_plan').output('plan')
    with box.invoke('command.material.maintenance_apply', inputs={
            'plan': exact, 'prerequisites': prerequisites}, parameters={'scope': plan.location,
                'require_preservation': True, 'preserve_sources': True}) as applied:
        _checked(applied, 'command.material.maintenance_apply')
        return {'digest': plan.digest, 'archive': archive, 'receipts': applied.output('receipts'),
            'outcomes': applied.output('outcomes'), 'recognized': plan.recognized,
            'unclassified': plan.unclassified}
