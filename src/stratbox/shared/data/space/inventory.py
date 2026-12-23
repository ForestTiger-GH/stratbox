"""Source-independent local evidence. A presence claim says nothing about currency."""
from dataclasses import dataclass
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.positions import Position

# Technical artifacts are inspectable independently, without granting them a statistical position.
_ROLES = frozenset(role.value for role in Position if role != Position.EXTERNAL) | {'technical'}


@dataclass(frozen=True, slots=True)
class InventoryCandidate:
    __semantic_type_id__ = 'space.inventory_candidate'
    target: str
    asset: str
    issue: str
    role: str
    key: str
    sha256: str
    size: int
    state: str
    profile: str = ''
    selection: str = ''
    table: str = ''
    edition: str = ''

    def __post_init__(self):
        if (not all(isinstance(x, str) for x in (self.target, self.asset, self.issue,
                self.role, self.key, self.sha256, self.profile, self.selection, self.table, self.edition))
                or not self.target or not self.asset or not self.key
                or self.role not in _ROLES
                or not re.fullmatch('[a-f0-9]{64}', self.sha256)
                or type(self.size) is not int or self.size < 0
                or self.state not in ('indexed', 'ready', 'restorable', 'conflict', 'missing', 'inaccessible')):
            raise ValueError('inventory.invalid_candidate')


def inspect_page(candidates, query):
    """Page a bounded, already authorised cut. Never open a path from a claim."""
    if (type(candidates) is not tuple or len(candidates) > 100_000
            or set(query) - {'target', 'asset', 'roles', 'issues', 'profile', 'selection',
                             'purpose', 'limit', 'cursor', 'closed', 'table', 'edition'}):
        raise ValueError('inventory.invalid_cut')
    target, asset = query['target'], query['asset']
    issues, roles = query['issues'], query['roles']
    limit, closed = query.get('limit', 256), query.get('closed', False)
    if (type(limit) is not int or not 1 <= limit <= 4096 or type(closed) is not bool
            or not isinstance(target, str) or not target or not isinstance(asset, str) or not asset
            or not isinstance(issues, tuple) or not isinstance(roles, tuple)
            or not roles or len(roles) > len(_ROLES) or len(issues) > 4096
            or any(not isinstance(i, str) or not i for i in issues)
            or len(set(issues)) != len(issues) or len(set(roles)) != len(roles)
            or any(role not in _ROLES for role in roles)):
        raise ValueError('inventory.invalid_query')
    keys, selected = set(), []
    for item in candidates:
        if (type(item) is not InventoryCandidate or item.key in keys
                or (item.target, item.asset) != (target, asset) or item.role not in roles
                or issues and item.issue not in issues):
            raise ValueError('inventory.scope_conflict')
        keys.add(item.key)
        if query.get('edition') and query['edition'] != item.edition:
            continue
        if any(query.get(k) and query[k] != getattr(item, k) for k in ('profile', 'selection', 'table')):
            continue
        selected.append(item)
    selected.sort(key=lambda c: (c.issue, c.role, c.key))
    cut = fingerprint((tuple(selected), {k: v for k, v in query.items() if k != 'cursor'}))
    offset, cursor = 0, query.get('cursor')
    if cursor:
        digest, _, start = cursor.partition('.')
        if digest != cut or not start.isdecimal() or not 0 < int(start) < len(selected):
            raise ValueError('inventory.invalid_cursor')
        offset = int(start)
    page = selected[offset:offset + limit]
    end = offset + len(page)
    observed = {(c.issue, c.role) for c in selected if c.state != 'missing'}
    absent = tuple((i, r) for i in issues for r in roles if (i, r) not in observed)
    return dict(inventory=tuple(page), gaps=absent if closed else (),
                verification_needed=tuple((c.key, c.state if c.state != 'ready' else 'semantic')
                                          for c in page),
                coverage=dict(cut=cut, closed=closed, total=len(selected), unknown=() if closed else absent,
                              ready=sum(c.state == 'ready' for c in selected),
                              inaccessible=sum(c.state == 'inaccessible' for c in selected),
                              purpose=query.get('purpose', 'source'), publisher='unobserved'),
                cursor=f'{cut}.{end}' if end < len(selected) else '')
