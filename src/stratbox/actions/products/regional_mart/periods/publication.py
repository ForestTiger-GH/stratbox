"""One seven-member edition, verified before commitment and against the stored receipt."""
from hashlib import sha256
from io import BytesIO
import json
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from ..contracts import BOOK_NAMES, INDEX_NAME, PERIOD_PROFILES, ROLES, TOC
from .catalog import sheets_for
from .qualification import assess_coverage, decide_publication
from stratbox.actions.products.excel_checks import inspect_layout

_MARKER = 'COMMITTED.json'
_CONTENT = frozenset((*BOOK_NAMES.values(), 'observations.jsonl.gz', 'coverage.json'))
_MEMBERS = _CONTENT | {INDEX_NAME, _MARKER}


def member_digest(data):
    if isinstance(data, bytes):
        return sha256(data).hexdigest()
    digest = sha256()
    with data.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def _bytes(value):
    return value if isinstance(value, bytes) else value.read_bytes()


def _document(value):
    return json.loads(_bytes(value))


def _verify(documents, hashes, scope, info):
    if set(hashes) != _MEMBERS:
        raise ValueError('Incomplete regional edition.')
    try:
        index = _document(documents[INDEX_NAME])
        marker = _document(documents[_MARKER])
        evidence = _document(documents['coverage.json'])
        profile = index['profile']
        snapshot = index['input_snapshot']
        measures = {role: [vars(sheet) for sheet in sheets_for(profile, role)] for role in ROLES}
        if (profile not in PERIOD_PROFILES or index['schema'] != 'regional-period-edition'
                or marker != {'index': INDEX_NAME, 'sha256': hashes[INDEX_NAME]}
                or index['workbooks'] != BOOK_NAMES or index['measures'] != json.loads(json.dumps(measures))
                or index['rejected'] != evidence['rejected'] or snapshot != info['input_snapshot']
                or index['registry_sha256'] != info['registry_sha256']):
            raise ValueError('Unconfirmed regional edition.')
        if {name: hashes[name] for name in _CONTENT} != index['sha256']:
            raise ValueError('Unexpected member content in regional edition.')
        totals = evidence['totals']
        assessment = assess_coverage(profile, snapshot, evidence['coverage'], totals,
                                     {source['target'] for source in index['sources']},
                                     evidence['rejected'], totals.get('acquisition', {}))
        decision = decide_publication(assessment, allow_partial=True)
        if (not decision.scope or scope != decision.scope or index['scope'] != scope
                or info.get('scope', scope) != scope or info.get('profile', profile) != profile
                or info.get('coverage', assessment.coverage) != assessment.coverage
                or evidence['assessment'] != json.loads(json.dumps(assessment.document()))
                or index['outcome'] != decision.outcome or info['status'] != decision.execution):
            raise ValueError('Regional status or scope differs from its coverage.')
        return index
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError('Invalid regional edition evidence.') from error


def identities(members, scope, info):
    """Bind the staged bytes to their claims. Storage rechecks hashes during the write."""
    if set(members) != _MEMBERS:
        raise ValueError('Incomplete regional edition.')
    hashes = {name: member_digest(value) for name, value in members.items()}
    index = _verify(members, hashes, scope, info)
    for role, name in BOOK_NAMES.items():
        sheets = [TOC, *(sheet.name for sheet in sheets_for(index['profile'], role))]
        try:
            carrier = members[name]
            with ZipFile(BytesIO(carrier) if isinstance(carrier, bytes) else carrier) as archive:
                inspect_layout(archive, sheets, reports=[s.report for s in sheets_for(index['profile'], role)])
        except (BadZipFile, ElementTree.ParseError, KeyError) as error:
            raise ValueError('Invalid regional workbook layout.') from error
    return hashes


def check_edition(store, refs):
    """Check all actual bytes, including historical members, without repairing a visible path."""
    refs = tuple(refs)
    if (len(refs) != len(_MEMBERS) or {r.member for r in refs} != _MEMBERS
            or len({(r.prefix, r.build) for r in refs}) != 1
            or not store.check_members(refs)):
        raise ValueError('Unverified regional edition receipt.')
    documents = {}
    for ref in refs:
        if ref.member in (INDEX_NAME, _MARKER, 'coverage.json'):
            documents[ref.member] = store.read(ref, fallback=True)
        elif store.probe(ref) not in {'ready', 'restorable'}:
            raise ValueError(f'Unverified regional edition member: {ref.member}')
    return _verify(documents, {r.member: r.sha256 for r in refs},
                   refs[0].prefix.split('/')[-1], refs[0].metadata)
