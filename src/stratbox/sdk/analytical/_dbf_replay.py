"""Reopen an exact verified inventory and every accepted DBF member."""
from dataclasses import asdict
from collections.abc import Mapping

from stratbox.shared.data.archives import ArchiveInventory
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxError

from ._retained import _available
from ._run_state import read_json, write_json


_MAX_INDEX_BYTES = 2 * 1024**2
_MAX_INVENTORY_BYTES = 16 * 1024**2


def inventory_path(context, source_key, identity, archive_format, selection):
    basis = fingerprint((context.box.build_identity, source_key, identity, archive_format, selection))
    return context.workspace / 'retained' / 'dbf' / 'member_inventories' / (basis + '.json')


def reopen_members(context, path, identity, archive_format, max_bytes):
    if context.mode not in {'offline', 'update'} or identity.size > max_bytes:
        return None
    try:
        if path.stat().st_size > _MAX_INDEX_BYTES:
            return None
        index = read_json(path)
        inventory = context.box.evidence.value(AcceptedUseRef(**index['inventory']),
            max_bytes=_MAX_INVENTORY_BYTES)
        if (not isinstance(inventory, ArchiveInventory) or inventory.parent_identity != identity
                or inventory.format != archive_format
                or inventory.coverage not in {'selected_members_verified', 'all_members_verified'}):
            return None
        selected = {item.name: item.identity for item in inventory.members if item.disposition == 'verified'}
        if (not selected or len(selected) != len(index['members'])
                or sum(item.size for item in selected.values()) > max_bytes):
            return None
        members = {}
        for stored in index['members']:
            value = context.box.evidence.value(AcceptedUseRef(**stored))
            if not isinstance(value, ImmutableMaterialRef):
                return None
            name = value.metadata.get('member')
            if (name not in selected or name in members or selected[name] != value.identity
                    or value.metadata.get('parent') != identity.sha256
                    or not _available(context.box, context.store, value)):
                return None
            members[name] = value
        return inventory, tuple(members[name] for name in selected)
    except (OSError, ValueError, TypeError, KeyError, StratboxError):
        return None


def remember_members(path, result, count):
    inventory = result.accepted_uses.get('inventory', ())
    members = result.accepted_uses.get('members', ())
    if result.outcome != 'succeeded' or len(inventory) != 1 or len(members) != count:
        return
    try:
        write_json(path, {'inventory': asdict(inventory[0]), 'members': [asdict(member) for member in members]})
    except OSError:
        # A cache write cannot invalidate the already accepted inventory.
        return


_EXPORT_PORTS = ('csv_reference', 'evidence_reference', 'summary')


def export_path(context, source_key, member, identity, policy):
    basis = fingerprint((context.box.build_identity, source_key, member, identity, policy))
    return context.workspace / 'retained' / 'dbf' / 'export_pairs' / (basis + '.json')


def reopen_export(context, path, source_key, member, identity, policy):
    if context.mode not in {'offline', 'update'}:
        return None
    try:
        if path.stat().st_size > _MAX_INDEX_BYTES:
            return None
        index = read_json(path)
        refs = tuple(AcceptedUseRef(**index[port]) for port in _EXPORT_PORTS)
        records = tuple(context.box.evidence.accepted(ref) for ref in refs)
        runs = {value.get('run_id') for value in records}
        if runs != {index['run_id']} or not index['run_id'] or records[-1].get('output_name') != 'summary':
            return None
        csv, evidence, summary = (context.box.evidence.value(ref) for ref in refs)
        if not (isinstance(csv, ImmutableMaterialRef) and isinstance(evidence, ImmutableMaterialRef)
                and isinstance(summary, Mapping)):
            return None
        if (csv.metadata.get('representation') != 'dbf_csv'
                or evidence.metadata.get('representation') != 'dbf_preservation'
                or evidence.metadata.get('csv_identity') != csv.identity):
            return None
        policy_id = fingerprint(policy)
        for value in (csv, evidence):
            metadata = value.metadata
            if (metadata.get('source_dbf') != identity or metadata.get('preservation_policy') != policy_id
                    or metadata.get('source_id') != source_key.source_id
                    or metadata.get('issue_id') != source_key.issue_id
                    or metadata.get('container_asset_id', metadata.get('asset_id')) != source_key.asset_id
                    or (metadata.get('member') or metadata.get('filename')) != member
                    or not _available(context.box, context.store, value)):
                return None
        return csv, evidence, dict(summary)
    except (OSError, ValueError, TypeError, KeyError, StratboxError):
        return None


def remember_export(path, result):
    uses = {port: result.accepted_uses.get(port, ()) for port in _EXPORT_PORTS}
    if result.outcome != 'succeeded' or any(len(refs) != 1 for refs in uses.values()):
        return
    try:
        write_json(path, {'run_id': result.run_id, **{port: asdict(refs[0]) for port, refs in uses.items()}})
    except OSError:
        return
