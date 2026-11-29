"""Publish a readable qualification summary with complete reproducible evidence."""
from __future__ import annotations

import gzip
from hashlib import sha256
import json
from pathlib import Path


def canonical_json(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n').encode('utf-8')


def write_evidence(output, report, summary, *, omissions):
    """Keep the entire report losslessly; summaries never decide qualification."""
    output = Path(output)
    full_path = output.with_name(output.stem + '.full.json.gz')
    payload = canonical_json(report)
    compressed = gzip.compress(payload, compresslevel=9, mtime=0)
    output.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_bytes(compressed)
    summary = {**summary, 'report_role': 'summary', 'full_evidence': {
        'path': full_path.name, 'sha256': sha256(compressed).hexdigest(),
        'compressed_size': len(compressed), 'uncompressed_size': len(payload),
        'uncompressed_sha256': sha256(payload).hexdigest(),
        'encoding': 'utf-8', 'compression': 'gzip', 'media_type': 'application/json',
        'preserves': 'The entire unabridged report object, with canonical JSON ordering.'},
        'omissions': list(omissions)}
    output.write_text(json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=True) + '\n', encoding='utf-8')
    return summary


def inventory_summary(report):
    native = {}
    for site in report['error_sites']:
        if site['site_kind'] != 'raise' or site['classification'] not in {'builtin_or_external', 'propagated_exception'}:
            continue
        disposition = site['disposition']
        group = native.setdefault(disposition['kind'], {**disposition, 'sites': []})
        group['sites'].append({key: site[key] for key in ('path', 'line', 'scope', 'factory')})
    return {key: report[key] for key in ('schema', 'source', 'counts', 'files_scanned', 'violations', 'limits')} | {
        'actions': [{key: item[key] for key in ('id', 'kind')} for item in report['actions']],
        'domains': sorted(report['domains']),
        'portable_type_ids': [item['type_id'] for item in report['portable_types']],
        'locator_qualification': report['locator_qualification'],
        'dynamic_adapters': [{key: site[key] for key in (
            'path', 'line', 'scope', 'site_kind', 'factory', 'code_expression', 'disposition')}
            for site in report['error_sites'] if site['classification'] == 'dynamic_adapter'],
        'native_boundaries': list(native.values()),
    }


def plan_summary(report):
    summary = {key: value for key, value in report.items() if key not in {'baseline', 'current', 'comparison'}}
    for name in ('baseline', 'current'):
        capture = report[name]
        summary[name] = {key: value for key, value in capture.items() if key != 'fixtures'}
        summary[name]['fixtures'] = [{key: value for key, value in row.items()
            if key not in {'plan', 'comparable_plan'}} for row in capture['fixtures']]
    summary['comparison'] = []
    for index, row in enumerate(report['comparison']):
        result = {key: value for key, value in row.items() if key != 'differences'}
        result['differences'] = []
        for position, difference in enumerate(row['differences']):
            item = dict(difference)
            for side in ('before', 'after'):
                payload = canonical_json(item[side])
                if len(payload) > 4096:
                    item[side] = {'full_evidence_pointer': f'/comparison/{index}/differences/{position}/{side}',
                        'sha256': sha256(payload).hexdigest(), 'uncompressed_size': len(payload),
                        'value_type': type(difference[side]).__name__}
            result['differences'].append(item)
        summary['comparison'].append(result)
    return summary


INVENTORY_OMISSIONS = (
    'Complete action contracts, domain records and CommandSpec binding records are in the full evidence.',
    'Complete ErrorDefinitions, context schemas, emitter/consumer mappings and test references are in the full evidence.',
    'Every AST raise and factory candidate, guard expression, native exception and source usage is in the full evidence.',
    'Non-error assessments, imports, method-locator expressions and complete portable type schemas are in the full evidence.',
    'The summary retains every dynamic adapter and native raise boundary with its explicit disposition; these are not claims of typed semantic coverage.',
)

PLAN_OMISSIONS = (
    'Full and normalized concrete plans for every baseline/current fixture are in the full evidence.',
    'Individual before/after difference values exceeding 4096 canonical JSON bytes are replaced by an exact JSON Pointer, size and SHA-256 into the full evidence.',
    'All comparison records, paths, dispositions, fixture statuses, binding admissions, composite coverage, provenance and counts remain in this summary.',
)
