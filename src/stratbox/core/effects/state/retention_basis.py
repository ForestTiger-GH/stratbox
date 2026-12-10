"""Independent, immutable logical evidence for compact retention receipts."""
from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
import json

from stratbox.core.effects.contracts import RetentionBasisRef
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


BASIS_LIMIT = 64 * 1024**2
BASIS_STORE_LIMIT = 64 * 1024**3
CHUNK_SIZE = 256 * 1024
_SCHEMA = 'stratbox.retention-basis/1'
_FIELDS = frozenset({'lineage', 'source_uses', 'metadata', 'assessment'})


def capacity_error(code, *, current, required, limit):
    return StratboxRuntimeError(code, context={
        'current': current, 'required': required, 'projected': current + required, 'limit': limit})


@dataclass(frozen=True, slots=True)
class PreparedRetentionBasis:
    reference: RetentionBasisRef
    body: bytes


def prepare_basis(reference, *, max_bytes=BASIS_LIMIT):
    logical = {field: getattr(reference, field) for field in _FIELDS}
    assessment = reference.assessment
    tree = {'schema': _SCHEMA, 'basis': canonical_tree(logical)}
    body = json.dumps(tree, sort_keys=True, separators=(',', ':')).encode()
    if len(body) > max_bytes:
        raise capacity_error('effect.retention_basis_size_limit', current=0, required=len(body), limit=max_bytes)
    return PreparedRetentionBasis(RetentionBasisRef(1, sha256(body).hexdigest(), len(body),
        assessment.status if assessment is not None else None,
        assessment.complete if assessment is not None else False), body)


def decode_basis(body, reference, *, admitted_types=None):
    if len(body) != reference.size or sha256(body).hexdigest() != reference.sha256:
        raise StratboxValueError('effect.retention_basis_invalid')
    try:
        envelope = json.loads(body)
        if not isinstance(envelope, dict) or set(envelope) != {'schema', 'basis'} or envelope['schema'] != _SCHEMA:
            raise StratboxValueError('effect.retention_basis_invalid')
        logical = restore_tree(envelope['basis'], admitted_types=admitted_types)
    except (ValueError, TypeError, RecursionError, OverflowError) as error:
        raise StratboxValueError('effect.retention_basis_invalid') from error
    if (not isinstance(logical, Mapping) or set(logical) != _FIELDS
            or not isinstance(logical['lineage'], tuple) or not isinstance(logical['source_uses'], tuple)
            or not isinstance(logical['metadata'], Mapping)):
        raise StratboxValueError('effect.retention_basis_invalid')
    assessment = logical['assessment']
    if assessment is None:
        coordinates = (None, False)
    elif isinstance(assessment, Assessment):
        coordinates = (assessment.status, assessment.complete)
    else:
        raise StratboxValueError('effect.retention_basis_invalid')
    if coordinates != (reference.assessment_status, reference.assessment_complete):
        raise StratboxValueError('effect.retention_basis_invalid')
    return immutable(logical)


def initialize(db):
    db.execute('''CREATE TABLE IF NOT EXISTS retention_bases (
        sha256 TEXT PRIMARY KEY, version INTEGER NOT NULL, size INTEGER NOT NULL,
        assessment_status TEXT, assessment_complete INTEGER NOT NULL, chunks INTEGER NOT NULL)''')
    db.execute('''CREATE TABLE IF NOT EXISTS retention_basis_chunks (
        sha256 TEXT NOT NULL REFERENCES retention_bases(sha256), ordinal INTEGER NOT NULL, data BLOB NOT NULL,
        PRIMARY KEY (sha256, ordinal)) WITHOUT ROWID''')
    db.execute('''CREATE TABLE IF NOT EXISTS retention_basis_usage (
        id INTEGER PRIMARY KEY CHECK(id=1), bytes INTEGER NOT NULL)''')
    db.execute('INSERT OR IGNORE INTO retention_basis_usage VALUES (1, 0)')


def basis_usage(db):
    return db.execute('SELECT bytes FROM retention_basis_usage WHERE id=1').fetchone()[0]


def validate_header(db, reference, max_bytes):
    if type(max_bytes) is not int or max_bytes <= 0:
        raise StratboxValueError('effect.retention_basis_invalid')
    if reference.size > max_bytes:
        raise capacity_error('effect.retention_basis_size_limit', current=0, required=reference.size, limit=max_bytes)
    row = db.execute('''SELECT version,size,assessment_status,assessment_complete,chunks
        FROM retention_bases WHERE sha256=?''', (reference.sha256,)).fetchone()
    chunks = (reference.size + CHUNK_SIZE - 1) // CHUNK_SIZE
    if row is None or tuple(row) != (reference.version, reference.size, reference.assessment_status,
                                   reference.assessment_complete, chunks):
        raise StratboxValueError('effect.retention_basis_invalid')
    return chunks


def read_basis(db, reference, *, max_bytes, admitted_types):
    count = validate_header(db, reference, max_bytes)
    body = bytearray()
    rows = db.execute('''SELECT ordinal,substr(data,1,?) FROM retention_basis_chunks
        WHERE sha256=? ORDER BY ordinal''', (CHUNK_SIZE + 1, reference.sha256))
    for ordinal, (actual, chunk) in enumerate(rows):
        if (ordinal >= count or ordinal != actual or not isinstance(chunk, bytes)
                or len(chunk) != min(CHUNK_SIZE, reference.size - ordinal * CHUNK_SIZE)):
            raise StratboxValueError('effect.retention_basis_invalid')
        body.extend(chunk)
    return decode_basis(body, reference, admitted_types=admitted_types)


def record_basis(db, prepared, *, max_bytes, max_total_bytes, available_disk, admitted_types):
    reference = prepared.reference
    if reference.size > max_bytes:
        raise capacity_error('effect.retention_basis_size_limit', current=0, required=reference.size, limit=max_bytes)
    if db.execute('SELECT 1 FROM retention_bases WHERE sha256=?', (reference.sha256,)).fetchone():
        read_basis(db, reference, max_bytes=max_bytes, admitted_types=admitted_types)
        return
    required = reference.size
    current = basis_usage(db)
    if current + required > max_total_bytes:
        raise capacity_error('effect.retention_basis_capacity_exhausted',
            current=current, required=required, limit=max_total_bytes)
    if required > available_disk:
        raise capacity_error('effect.retention_basis_disk_exhausted', current=0, required=required, limit=available_disk)
    decode_basis(prepared.body, reference, admitted_types=admitted_types)
    count = (required + CHUNK_SIZE - 1) // CHUNK_SIZE
    db.execute('INSERT INTO retention_bases VALUES (?,?,?,?,?,?)', (reference.sha256, reference.version,
        required, reference.assessment_status, reference.assessment_complete, count))
    db.executemany('INSERT INTO retention_basis_chunks VALUES (?,?,?)', (
        (reference.sha256, ordinal, prepared.body[start:start + CHUNK_SIZE])
        for ordinal, start in enumerate(range(0, required, CHUNK_SIZE))))
    db.execute('UPDATE retention_basis_usage SET bytes=bytes+? WHERE id=1', (required,))
