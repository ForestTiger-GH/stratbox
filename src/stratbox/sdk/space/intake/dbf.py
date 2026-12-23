"""Explicit offline admission of complete, independently checked DBF export groups."""
from __future__ import annotations

import csv
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFEncodingOverride, DBFPreservationPolicy
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.intake.tree import _tree
from stratbox.sdk.space.intake.recognition import _stamp
from stratbox.sdk.space.layout.naming import readable_names
from stratbox.sdk.space.results.receipts import receipt
from stratbox.sdk.space.acquisition.dbf import _validate_pair, dbf_inventory, verified_technical


_FEED = 'cbr.reporting_forms.publications'
_REPORT = 'dbf_collection_report.json'
_EVIDENCE = '.preservation.json'


def _check_rows(item, evidence):
    """Stream potentially large tables and preserve lexical strings, including leading zeroes."""
    if item.path.resolve(strict=True) != item.path:
        raise ValueError('import.unsafe_member')
    columns = [field['name'] for field in evidence['fields']]
    with item.path.open(encoding='utf-8', newline='') as stream:
        if _stamp(os.fstat(stream.fileno())) != item.stamp:
            raise ValueError('import.inventory_changed')
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != columns:
            raise ValueError('dbf.import_columns')
        count = 0
        for count, values in enumerate(rows, 1):
            if len(values) != len(columns) or count > evidence['csv']['records']:
                raise ValueError('dbf.import_geometry')
        if count != evidence['csv']['records'] or _stamp(os.fstat(stream.fileno())) != item.stamp:
            raise ValueError('dbf.import_row_count')


def _source_items(folder, display):
    items = {}
    for key, name in display.items():
        matches = [item for path in (name, Path(name).name) if (item := folder.get(path))]
        if len(matches) != 1:
            raise ValueError(f'dbf.import_missing_or_ambiguous: {name}')
        items[key] = matches[0]
    return items


def _admit(space, inventory, files, doc, day, form):
    code = form['form_code']
    if (date.fromisoformat(day).isoformat() != day or form['report_date'] != day
            or not re.fullmatch('0409[0-9]{3}', code) or form['status'] != 'processed'
            or form['failures'] or not form['files'] or doc['include_deleted'] is not True):
        raise ValueError('dbf.import_incomplete_issue')
    asset, source = 'form-' + code, form['source']
    route = space.routes.resolve(_FEED, asset)
    if (source['format'] not in route.formats or source.get('issue_id', day) != day
            or source.get('asset_id', asset) != asset or source.get('source_id', _FEED) != _FEED
            or not re.fullmatch('[a-f0-9]{64}', source['sha256'])):
        raise ValueError('dbf.import_source')
    prior = inventory.get((code[-3:], day), ())
    if prior and prior[-1].metadata.get('source_sha256', prior[-1].sha256) != source['sha256']:
        raise ValueError('dbf.import_different_revision')
    expected, hashes = {}, {}
    for row in form['files']:
        name = relative_path(row['csv_file'])
        member = 'tables/' + name.removeprefix('tables/')
        companion = member + _EVIDENCE
        if not member.endswith('.csv') or member in expected or row['preservation_evidence'] != name + _EVIDENCE:
            raise ValueError('dbf.import_pair')
        expected[member] = row
        hashes[member] = row['csv_sha256']
        hashes[companion] = row['evidence_sha256']
    identity = fingerprint(hashes)
    if form.get('dbf_inventory', identity) != identity:
        raise ValueError('dbf.import_inventory')
    items = _source_items(files, readable_names(route, day, hashes, technical=True))
    metadata = {'source_sha256': source['sha256'], 'issue': day, 'asset_id': asset}
    # Keep the exact issue policy, including scopes absent from this revision.
    # Older exchange reports only carry effective choices on each sidecar.
    declared = doc.get('encoding_overrides')
    overrides = [] if declared is None else [
        DBFEncodingOverride(_FEED, day, member, encoding, 'caller', asset)
        for member, encoding in declared.get(f'{day}/{asset}', {}).items()]
    policy = DBFPreservationPolicy(encoding=doc['encoding'], overrides=tuple(overrides))
    for name, row in expected.items():
        companion = name + _EVIDENCE
        raw = items[companion].bytes(limit=64 * 1024**2)
        if sha256(raw).hexdigest() != hashes[companion] or row['csv_bytes'] != items[name].size:
            raise ValueError('dbf.import_identity')
        evidence = json.loads(raw)
        scope = evidence['encoding']['scope']
        if scope['member'] != row['source_dbf']:
            raise ValueError('dbf.import_source_member')
        encoding, basis = evidence['encoding']['effective'], evidence['encoding']['basis']
        if declared is None and (encoding != policy.encoding or basis != policy.encoding_basis):
            overrides.append(DBFEncodingOverride(**scope, encoding=encoding, basis=basis))
            policy = DBFPreservationPolicy(encoding=doc['encoding'], overrides=tuple(overrides))
        _validate_pair(name, metadata, hashes[name], items[name].size, evidence, policy)
        _check_rows(items[name], evidence)
    published = verified_technical(space, code, day, policy, inventory=inventory)
    if published:
        if {ref.member: ref.sha256 for ref in published} != hashes:
            raise ValueError('dbf.import_conflicting_build')
        for key in expected:
            item = items[key]
            if item.path.resolve(strict=True) != item.path:
                raise ValueError('import.unsafe_member')
            with item.path.open('rb') as stream:
                checksum = sha256()
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    checksum.update(block)
            if checksum.hexdigest() != hashes[key]:
                raise ValueError('dbf.import_identity')
    else:
        filename = source.get('filename') or f"{code[-3:]}-{day.replace('-', '')}.{source['format']}"
        if '/' in relative_path(filename):
            raise ValueError('dbf.import_source_filename')
        metadata.update(schema='dbf-csv.v1', policy=fingerprint(policy), dbf_inventory=identity,
                        member_sha256=hashes, encoding=policy.encoding, include_deleted=True,
                        format=source['format'], filename=filename, channel='import')
        published = space.capture(_FEED, day, role='technical', asset_id=asset,
            members={name: item.path for name, item in items.items()}, metadata=metadata,
            basis=fingerprint(('dbf-csv.v1', source['sha256'], policy)))
    return published, {item.path for item in items.values()}


def _source_coverage(doc, entries):
    """Reconcile the publisher selection, including gaps that produced no file rows."""
    counts = ('selected_publications', 'processed_publications', 'missing_publications',
              'failed_publications', 'not_attempted_publications', 'invalid_publications')
    coverage = {key: doc[key] for key in (*counts, 'selection_scope', 'inventory_closed', 'complete',
        'missing_pairs', 'missing_dates', 'unobserved_forms', 'ambiguous_publications', 'invalid_pairs',
        'source_failures', 'index_error')}
    if (any(type(doc[key]) is not int or doc[key] < 0 for key in counts)
            or type(doc['complete']) is not bool or type(doc['inventory_closed']) is not bool
            or any(not isinstance(doc[key], list) for key in (
                'missing_pairs', 'missing_dates', 'unobserved_forms', 'ambiguous_publications'))
            or not isinstance(doc['invalid_pairs'], dict)):
        raise ValueError('dbf.import_inventory')
    by_status = {'processed': {}, 'failed': {}, 'missing': {}, 'not_attempted': {}}
    for day, form in entries:
        status = form['status']
        if status not in by_status or status != 'processed' and form['files']:
            raise ValueError('dbf.import_inventory')
        key = f"{day}/form-{form['form_code']}"
        by_status[status][key] = [failure['code'] for failure in form['failures']]
    missing, ambiguous = set(doc['missing_pairs']), set(doc['ambiguous_publications'])
    failed = by_status['failed'].keys() | doc['invalid_pairs'].keys()
    skipped = by_status['not_attempted']
    groups = (missing, ambiguous, failed, skipped.keys(), by_status['processed'].keys())
    all_pairs = set().union(*groups)
    complete = (doc['inventory_closed'] and doc['selected_publications'] == doc['processed_publications']
                and not doc['missing_dates'] and not doc['unobserved_forms'])
    if (len(missing) != len(doc['missing_pairs']) or len(ambiguous) != len(doc['ambiguous_publications'])
            or not by_status['missing'].keys() <= missing or len(missing) != doc['missing_publications']
            or len(failed) != doc['failed_publications'] or len(skipped) != doc['not_attempted_publications']
            or by_status['failed'].keys() & doc['invalid_pairs'].keys()
            or not len(doc['invalid_pairs']) <= doc['invalid_publications'] - len(ambiguous) <= len(failed)
            or len(all_pairs) != doc['selected_publications'] or doc['complete'] != complete
            or len(all_pairs) != sum(map(len, groups))):
        raise ValueError('dbf.import_inventory')
    coverage.update(failed_pairs=by_status['failed'], not_attempted_pairs=skipped)
    return coverage


def import_technical(space, folder):
    space._check()
    folder = Path(folder).absolute()
    if (folder.resolve(strict=True) != folder or folder.is_relative_to(space.root)
            or space.root.is_relative_to(folder) or not folder.is_dir()):
        raise ValueError('import.separate_directory_required')
    files = dict(_tree(folder))
    if _REPORT not in files:
        raise ValueError('dbf.import_required: dbf_collection_report.json')
    report = files.pop(_REPORT).bytes(limit=64 * 1024**2)
    doc = json.loads(report)
    try:
        entries = [(day, form) for day, forms in doc['forms'].items() for form in forms]
        # A corrupt issue can contribute inspected DBFs but no committed pair.
        # Only exported members belong in the exchange directory.
        selected = doc['selected_dbf_members']
        exported = doc.get('exported_dbf_members', selected)
        if (not entries or sum(form['status'] == 'processed' for day, form in entries) != doc['processed_publications']
                or type(selected) is not int or type(exported) is not int or not 0 <= exported <= selected
                or sum(len(form['files']) for day, form in entries) != exported
                or (exported < selected and not any(form['status'] == 'failed' for day, form in entries))
                or len({(day, form['form_code']) for day, form in entries}) != len(entries)):
            raise ValueError('dbf.import_inventory')
        coverage = _source_coverage(doc, entries)
    except (AttributeError, KeyError, TypeError) as error:
        raise ValueError('dbf.import_invalid_report') from error
    inventory = dbf_inventory(space)
    accepted, used, findings = [], set(), []
    admitted = 0
    for day, form in entries:
        if form['status'] != 'processed':
            continue
        try:
            refs, matched = _admit(space, inventory, files, doc, day, form)
        except (ValueError, KeyError, TypeError, AttributeError, OSError, csv.Error, StratboxError) as error:
            findings.append({'day': day, 'form': form['form_code'], 'reason': str(error)[:512]})
            continue
        accepted.extend(refs)
        admitted += 1
        used.update(matched)
    findings.extend({'file': name, 'reason': 'dbf.import_unclaimed'} for name, item in files.items()
                    if item.path not in used)
    transfer = {'expected_publications': doc['processed_publications'], 'accepted_publications': admitted,
                'expected_dbf_members': exported, 'accepted_dbf_members': len(accepted) // 2,
                'complete': not findings and admitted == doc['processed_publications']}
    outcome = 'failed' if not accepted else 'partial' if findings or not coverage['complete'] else 'succeeded'
    return receipt(space, 'import.dbf_technical', accepted, outcome=outcome,
                   manifest={'findings': findings, 'report_sha256': sha256(report).hexdigest(),
                             'source_coverage': coverage, 'transfer': transfer})
