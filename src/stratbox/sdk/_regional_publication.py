"""One verifiable commit for the regional workbooks and their private evidence."""

from hashlib import sha256
import json

from stratbox.actions.products.regional_mart.profile import BOOK_NAMES, INDEX_NAME


def identities(members, scope, info):
    """The store verifies each declared digest while retaining the complete set."""
    expected = {*BOOK_NAMES.values(), 'observations.jsonl.gz', 'coverage.json'}
    if set(members) != {*expected, INDEX_NAME, 'COMMITTED.json'}:
        raise ValueError('Incomplete regional edition.')
    index = json.loads(members[INDEX_NAME])
    digest = sha256(members[INDEX_NAME]).hexdigest()
    marker = json.loads(members['COMMITTED.json'])
    partial = scope.endswith('-partial')
    outcome = dict(execution='partial' if partial else 'succeeded', coverage='partial' if partial else 'complete')
    if (marker != {'index': INDEX_NAME, 'sha256': digest}
            or set(index['sha256']) != expected or index['workbooks'] != BOOK_NAMES
            or index['input_snapshot'] != info['input_snapshot'] or index['profile'] != scope.removesuffix('-partial')
            or index['outcome'] != outcome or info['status'] != outcome['execution']):
        raise ValueError('Unconfirmed regional edition.')
    return {**index['sha256'], INDEX_NAME: digest, 'COMMITTED.json': sha256(members['COMMITTED.json']).hexdigest()}


def check_edition(store, refs):
    first = refs[0]
    members = {r.member: store.read(r, fallback=True) if r.member in {INDEX_NAME, 'COMMITTED.json'} else None
               for r in refs}
    expected = identities(members, first.prefix.split('/')[-1], first.metadata)
    if {r.member: r.sha256 for r in refs} != expected:
        raise ValueError('Regional edition differs from its manifest.')
