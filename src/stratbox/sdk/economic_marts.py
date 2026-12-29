"""Pin portable CSV records, run the two projection scenarios, publish a complete edition atomically."""
from __future__ import annotations

from datetime import date, datetime
from hashlib import sha256
import json
import zlib
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from stratbox.actions.products.economic_marts.catalogue import layout_digest
from stratbox.actions.products.economic_marts.country import ledger_digests
from stratbox.actions.products.economic_marts.national import BOOK
from stratbox.actions.products.economic_marts.snapshot import GROUP, NATIVE, pack, validate
from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES
from stratbox.sdk.client import StrategyBox
from stratbox.sdk.space.acquisition.sources import invoke

ACTIONS = {'both': 'cascade.marts.build', 'macro': 'scenario.macro_mart.build',
           'regional': 'scenario.regional_mart.build'}


def pin_records(records_root, entries, *, through, as_of, compress=False):
    """Seal only explicitly selected CSVs. The same mapping can be replayed offline."""
    root = Path(records_root).absolute()
    if root.name != 'records' or root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError('Use a direct records directory.')
    tables = []
    for entry in entries:
        name = entry['path']
        relative = PurePosixPath(name)
        path = root / relative
        if (relative.is_absolute() or name != relative.as_posix() or '..' in relative.parts
                or path.resolve(strict=True) != path or not path.is_relative_to(root)
                or path.suffix.casefold() != '.csv' or not path.is_file() or path.stat().st_size > 256 * 1024**2):
            raise ValueError(f'Unsupported records path: {name}')
        data = path.read_bytes()
        digest = sha256(data).hexdigest()
        if entry.get('sha256', digest) != digest:
            raise ValueError(f'Records digest mismatch: {name}')
        extra = {}
        if compress and len(data) > 256 * 1024:
            encoded = zlib.compress(data, level=4)
            if len(encoded) < len(data):
                extra['zlib_size'] = len(data)
                data = encoded
        tables.append(dict(path=name, target=entry['target'], issue=entry['issue'],
                           schema=entry.get('schema', NATIVE), available_on=str(entry['available_on']),
                           source_sha256=entry.get('source_sha256', ''), sha256=digest, data=data, **extra))
    return _seal(tables, through, as_of)


def pin_space_records(space, selections, *, through, as_of):
    """Select (records FileRef, availability date) pairs without acquiring or rebuilding any tables."""
    from stratbox.domains.russia.rosstat.common.national_display import TARGET
    from stratbox.sdk.analytical.regional.inputs import _description, _compatible_escrow
    from stratbox.sdk.space.acquisition.groups import qualify

    tables = []
    for ref, available_on in selections:
        if ref.role != 'records' or not ref.member.endswith('.csv') or not _compatible_escrow(ref):
            raise ValueError('Expected confirmed records under the current interpretation.')
        meta = ref.metadata
        if meta.get('known_at'):
            known_at = datetime.fromisoformat(meta['known_at'])
            if known_at.date() > date.fromisoformat(str(available_on)):
                raise ValueError('The declared availability precedes the retained publication.')
        if meta.get('period_selection'):
            raise ValueError('Select the full retained release.')
        if meta.get('target') == TARGET:
            target, schema, issue = TARGET, meta.get('schema_id') or meta.get('schema'), meta['issue']
            name = Path(ref.member).name
        else:
            target, schema, _, name, issue, _, _ = _description(ref)
        extra = {}
        digest = meta.get('source_sha256') or ''
        if meta.get('group_identity'):
            qualify(space, ref, meta['profile_id'], 'full', 'regional')
            schema = GROUP
            digest = meta['descriptor']['edition']
            extra = dict(descriptor=meta['descriptor'], group_identity=meta['group_identity'])
        if not name.lower().endswith('.csv'):
            name = ref.member
        tables.append(dict(path=f'{target}/{issue}/{PurePosixPath(name).name}', target=target,
                           issue=issue, schema=schema, available_on=str(available_on),
                           source_sha256=digest, sha256=ref.sha256, data=space.read(ref), **extra))
    return _seal(tables, through, as_of)


def _seal(tables, through, as_of):
    records = dict(as_of=str(as_of), through=date.fromisoformat(through + '-01').isoformat(),
                   tables=tuple(sorted(tables, key=lambda x: x['path'])))
    validate(records)
    return records


def build_marts(records, *, scenario='both', settings=None):
    """Build in memory. Partial results remain inspectable and require an explicit publication override."""
    identity = validate(records)
    with StrategyBox(settings=settings, providers={'http': None}, provider_discovery=False) as box:
        result = invoke(box, ACTIONS[scenario], {'records': pack(records)})
    if set(result) != ({'macro', 'regional'} if scenario == 'both' else {scenario}):
        raise ValueError('Unexpected economic projection outputs.')
    if any(item['snapshot'] != identity for item in result.values()):
        raise ValueError('Mismatched economic snapshot.')
    return result


def publish_marts(edition, destination, *, allow_partial=False):
    """Publish four verified books under a new wiki edition. Never replace an accepted edition."""
    dest = Path(destination).absolute()
    if (dest.exists() or dest.is_symlink() or dest.resolve() != dest or 'wiki' not in dest.parts[:-1]
            or {'originals', 'readables', 'records', 'universe', '_registry'}.intersection(dest.parts)
            or set(edition) != {'macro', 'regional'} or type(allow_partial) is not bool):
        raise ValueError('Use a new edition under wiki and both cascade outputs.')
    merged = {}
    identity = edition['macro']['snapshot']
    evidence = ledger_digests(edition['regional']['evidence'])
    for role, expected in (('macro', {BOOK}), ('regional', set(BOOK_NAMES.values()))):
        item = edition[role]
        audit = json.loads(item['audit'])
        if (item['snapshot'] != identity or audit['snapshot'] != identity or set(item['workbooks']) != expected
                or set(audit['workbooks']) != expected):
            raise ValueError('Inconsistent outputs or records snapshot.')
        trace = audit.get('country', {}) if role == 'macro' else audit
        if trace.get('evidence_sha256') != evidence:
            raise ValueError('Changed or mismatched regional evidence.')
        if role == 'macro' and audit['layout_sha256'] != layout_digest(audit['layout']):
            raise ValueError('Changed national layout.')
        if not allow_partial and (not item['complete'] or audit['missing'] or audit.get('rejected')
                                  or audit.get('unresolved')):
            raise ValueError(f'Incomplete {role} edition. Inspect the returned audit before publication.')
        for name, data in item['workbooks'].items():
            if sha256(data).hexdigest() != audit['workbooks'][name]:
                raise ValueError('Changed workbook.')
            merged[name] = data
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / 'edition'
        stage.mkdir()
        for name, data in merged.items():
            output = stage / name
            output.write_bytes(data)
            if output.read_bytes() != data:
                raise OSError('Incomplete workbook write.')
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(dest)
        stage.rename(dest)
    return tuple(dest / name for name in merged)
