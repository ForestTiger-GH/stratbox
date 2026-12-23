"""Reversible statistical CSV. Structural admission and scientific replay are separate."""
from collections.abc import Mapping
import csv
from dataclasses import fields, replace
from datetime import datetime
from hashlib import sha256
from io import StringIO
import json

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalCoverage, StatisticalTable
from stratbox.shared.data.space.observation_csv import (
    MAX_COLUMNS, MAX_FIELD, MAX_ROWS, _decode, _tags, decoded_csv, encode_cell,
)


WRITER = 'statistical_csv'
VERSION = 1
MAX_BYTES = 128 * 1024**2
MAX_DESCRIPTOR = 8 * 1024**2


def _portable(value):
    return json.dumps(canonical_tree(value, max_nodes=500_000), separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False)


def _restore(token):
    result = restore_tree(json.loads(token), max_nodes=500_000)
    if _portable(result) != token:
        raise ValueError('records.noncanonical_basis')
    return result


def _cell(value):
    if isinstance(value, (tuple, Mapping, bytes, datetime)):
        return 'portable', _portable(value)
    return encode_cell(value)


def validate_table(dataset):
    """Repeat the structural and statistical checks even for a caller-supplied value."""
    if type(dataset) is not StatisticalTable:
        raise ValueError('records.table_required')
    table = replace(dataset)
    coverage = table.coverage
    observed, seen = set(), set()
    for row in table.rows:
        coordinate = (str(row[table.key[0]]) if len(table.key) == 1
                      else fingerprint(tuple(row[key] for key in table.key)))
        if row.get('coordinate', coordinate) != coordinate or coordinate in seen:
            raise ValueError('records.coordinate_mismatch')
        seen.add(coordinate)
        status = row['value_status']
        if status in ('reported', 'derived'):
            observed.add(coordinate)
        elif status in ('withheld', 'missing', 'disputed', 'unavailable'):
            if coordinate not in getattr(coverage, status):
                raise ValueError('records.status_scope_mismatch')
        else:
            raise ValueError('records.unknown_status')
    if observed != set(coverage.observed):
        raise ValueError('records.observed_scope_mismatch')
    if table.kind == 'derived' and (not table.parents or not table.method or not table.definition):
        raise ValueError('records.operand_basis_required')
    return Assessment('complete' if coverage.complete else 'partial' if coverage.expected is not None
                      else 'unknown', expected=coverage.expected or (), observed=coverage.observed)


def supports_profile(profile):
    """The inverse must be able to recover the required row fields even for an empty table."""
    if type(profile) is not RecordProfile:
        return False
    required = {'period', 'unit', 'scale', 'value_status', 'value', 'evidence_ref'}
    if profile.kind != 'derived':
        required.add('raw_token')
    return (profile.writer == profile.inverse == WRITER and profile.status_encoding == 'value_status'
            and required <= set(profile.order) and len(profile.order) <= MAX_COLUMNS
            and all(len(name) <= MAX_FIELD for name in profile.order))


_FORMULA_CHECKS = {}


def register_formula_verifier(profile, verifier):
    """Only locally declared profiles supply code. A descriptor can never supply an import path."""
    if not supports_profile(profile) or profile.kind != 'derived' or not profile.formulas:
        raise ValueError('records.profile_mismatch')
    if _FORMULA_CHECKS.setdefault(profile.identity, verifier) is not verifier:
        raise ValueError('records.duplicate_verifier')


def verify_sum(table, profile):
    """Check declared disjoint operands, row origins and arithmetic before any derived replay."""
    meta = table.semantics
    formula, member, roles = (meta.get(k) for k in ('formula', 'member', 'operand_roles'))
    if (table.kind != 'derived' or (table.series, formula, member, roles) not in profile.formulas
            or table.method != fingerprint((formula, member, roles))):
        raise ValueError('records.operand_basis_required')
    parents = []
    for row in table.rows:
        operands = row['operands']
        key = tuple(row[name] for name in ('period', 'level', 'region_code', 'region_name', 'perimeter'))
        if (row['period'] != table.issue or row['member'] != member or row['value_status'] != 'derived'
                or tuple(item[0] for item in operands) != roles
                or row['evidence_ref'] != fingerprint((table.method, operands))
                or row['value'] != sum(item[1] for item in operands)):
            raise ValueError('records.operand_basis_required')
        for role, value, evidence, identity in operands:
            if (not evidence or type(value) is not int or value < 0
                    or identity != fingerprint((table.edition, key, role, value, evidence))):
                raise ValueError('records.operand_basis_required')
            parents.append(identity)
    if tuple(parents) != table.parents:
        raise ValueError('records.operand_basis_required')


def _admit(table, profile, selection, purpose):
    if (not supports_profile(profile) or profile.kind != table.kind or profile.key != table.key
            or len(table.rows) > MAX_ROWS):
        raise ValueError('records.profile_mismatch')
    if not selection or selection != table.coverage.scope:
        raise ValueError('records.selection_mismatch')
    if purpose not in profile.eligible_uses or purpose not in table.coverage.eligible_uses:
        raise ValueError('records.ineligible_use')
    for requirement in profile.evidence_requirements:
        if requirement.startswith('control:'):
            if requirement[8:] not in table.coverage.controls:
                raise ValueError('records.missing_control')
        elif requirement in {'origin', 'method', 'definition', 'parents', 'receipts', 'native_identity'}:
            if not getattr(table, requirement):
                raise ValueError('records.basis_required')
        elif requirement not in profile.order or any(row.get(requirement) in (None, '') for row in table.rows):
            raise ValueError('records.missing_evidence')
    if not set(profile.projected_roles) <= set(profile.order) | set(table.additions):
        raise ValueError('records.role_mismatch')
    if profile.formulas:
        _FORMULA_CHECKS.get(profile.identity, verify_sum)(table, profile)
    if profile.wide:
        from stratbox.shared.data.space.wide import admit
        admit(table, profile)
    return validate_table(table)


def encode_group(dataset, profile, selection, *, purpose='source'):
    """Seal one visible table and its inseparable descriptor. No storage or network calls."""
    _admit(dataset, profile, selection, purpose)
    columns = profile.order
    source_columns = tuple(sorted({key for row in dataset.rows for key in row}))
    losses = tuple(name for name in source_columns if name not in columns)
    if losses and (profile.loss_policy == 'exact' or dataset.receipts):
        raise ValueError('records.lossless_projection_required')
    projected = replace(dataset, rows=tuple({name: row[name] for name in columns if name in row}
                                            for row in dataset.rows))
    validate_table(projected)
    extra = {}
    if profile.wide:
        from stratbox.shared.data.space.wide import pivot
        data, extra['wide'] = pivot(projected, profile, MAX_BYTES)
        runs = {}
    else:
        runs = {name: [] for name in columns}
        run_count = 0
        stream = StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\r\n')
        writer.writerow(columns)
        for row in projected.rows:
            cells = []
            for name in columns:
                tag, value = _cell(row[name]) if name in row else ('missing', '')
                if len(value) > MAX_FIELD:
                    raise ValueError('records.field_limit')
                run = runs[name]
                if run and run[-1][0] == tag:
                    run[-1][1] += 1
                else:
                    run_count += 1
                    if run_count > 250_000:
                        raise ValueError('records.type_run_limit')
                    run.append([tag, 1])
                cells.append(value)
            writer.writerow(cells)
            if stream.tell() > MAX_BYTES:
                raise ValueError('records.size_limit')
        data = stream.getvalue().encode('utf-8')
    if len(data) > MAX_BYTES:
        raise ValueError('records.size_limit')
    basis = {field.name: getattr(dataset, field.name) for field in fields(dataset) if field.name != 'rows'}
    descriptor = dict(writer=WRITER, version=VERSION, target=dataset.series, issue=dataset.issue,
                      edition=dataset.edition, table=dataset.table, schema=profile.schema,
                      profile_id=profile.id, profile_identity=profile.identity, selection_id=selection,
                      source_columns=source_columns, kind=dataset.kind, row_count=len(projected.rows), columns=columns, types=runs,
                      coverage_identity=dataset.coverage.identity, basis=_portable(basis),
                      sha256=sha256(data).hexdigest(), source_identity=dataset.identity,
                      projected_identity=projected.identity, loss_policy=profile.loss_policy, losses=losses, **extra)
    if len(json.dumps(descriptor, ensure_ascii=False).encode()) > MAX_DESCRIPTOR:
        raise ValueError('records.descriptor_limit')
    return {'data': data, 'descriptor': descriptor, 'identity': fingerprint(descriptor)}


def verify_rows(data, descriptor):
    """Drain the entire table before returning even one requested observation."""
    if (type(data) is not bytes or len(data) > MAX_BYTES or descriptor['writer'] != WRITER
            or descriptor['version'] != VERSION or descriptor['sha256'] != sha256(data).hexdigest()
            or type(descriptor['row_count']) is not int or not 0 <= descriptor['row_count'] <= MAX_ROWS):
        raise ValueError('records.pin_mismatch')
    if 'wide' in descriptor:
        from stratbox.shared.data.space.wide import unpivot
        return unpivot(data, descriptor)
    parsed = decoded_csv(data, max_rows=MAX_ROWS)
    names = next(parsed)
    if tuple(descriptor['columns']) != names or set(names) != set(descriptor['types']):
        raise ValueError('records.header_mismatch')
    tags = {name: _tags(descriptor['types'][name], descriptor['row_count']) for name in names}
    rows = []
    for record in parsed:
        row = {}
        for name, token in zip(names, record):
            tag = next(tags[name], None)
            if tag == 'portable':
                row[name] = _restore(token)
            elif tag != 'missing' or token:
                row[name] = _decode(tag, token)
        rows.append(row)
    if len(rows) != descriptor['row_count'] or any(next(it, None) is not None for it in tags.values()):
        raise ValueError('records.row_count_mismatch')
    return tuple(rows)


def coverage_proof(descriptor):
    """Use a stable denominator even when the observed coordinates change."""
    basis = _restore(descriptor['basis'])
    coverage = basis['coverage']
    if (type(coverage) is not StatisticalCoverage or coverage.identity != descriptor['coverage_identity']
            or coverage.scope != descriptor['selection_id']):
        raise ValueError('records.coverage_conflict')
    return coverage


def reconstruct(rows, descriptor, profile, selection, *, purpose='source'):
    if not descriptor.get('basis'):
        raise ValueError('records.basis_required')
    if (descriptor['profile_identity'] != profile.identity or descriptor['profile_id'] != profile.id
            or descriptor['schema'] != profile.schema or tuple(descriptor['columns']) != profile.order
            or descriptor['loss_policy'] != profile.loss_policy or descriptor['selection_id'] != selection):
        raise ValueError('records.profile_mismatch')
    if bool(profile.wide) != ('wide' in descriptor) or (profile.wide and
            tuple(descriptor['wide']['index']) != profile.wide[1]):
        raise ValueError('records.profile_mismatch')
    basis = _restore(descriptor['basis'])
    if not isinstance(basis, Mapping) or 'rows' in basis:
        raise ValueError('records.basis_invalid')
    table = StatisticalTable(rows=rows, **basis)
    assessment = _admit(table, profile, selection, purpose)
    if ((table.series, table.issue, table.edition, table.table, table.kind) != tuple(
            descriptor[name] for name in ('target', 'issue', 'edition', 'table', 'kind'))
            or table.coverage.identity != descriptor['coverage_identity']
            or len(rows) != descriptor['row_count'] or table.identity != descriptor['projected_identity']):
        raise ValueError('records.dataset_identity_mismatch')
    losses = tuple(descriptor['losses'])
    present = {key for row in rows for key in row}
    if (set(losses) & present or tuple(sorted(present | set(losses))) != tuple(descriptor['source_columns'])):
        raise ValueError('records.loss_claim_invalid')
    if profile.loss_policy == 'exact':
        if losses or table.identity != descriptor['source_identity']:
            raise ValueError('records.exact_identity_required')
    elif (any(type(name) is not str or not name.strip() for name in losses)
          or losses != tuple(sorted(set(losses))) or set(losses) & set(profile.order)
          or bool(losses) != (table.identity != descriptor['source_identity'])
          or losses and table.receipts):
        raise ValueError('records.loss_claim_invalid')
    return {'dataset': table, 'assessment': assessment, 'losses': losses}


def verify_group(group, profile, selection, *, purpose='source'):
    if set(group) != {'identity', 'descriptor', 'data'} or fingerprint(group['descriptor']) != group['identity']:
        raise ValueError('records.group_identity_mismatch')
    descriptor = group['descriptor']
    rows = verify_rows(group['data'], descriptor)
    return reconstruct(rows, descriptor, profile, selection, purpose=purpose)
