"""Record exact available publisher material and explicit missing route scope.

Optional bounded probes use the ordinary HTTPS provider and existing declared
source locators. A refused or inaccessible source remains missing; generated
test fixtures never become publisher material by relabelling their origin.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

if __package__:
    from .qualification_inventory import source_digest, structural
else:
    from qualification_inventory import source_digest, structural


MATERIAL_REQUIREMENTS = (
    ('CORP-ARCHIVE', ('ROUTE-01', 'ROUTE-04'),
        'Public reporting-form archive containing the selected 35 forms and 197 DBF members.',
        'Exact publisher issue, complete selected member inventory, original bytes and historical layouts.'),
    ('CORP-CBR-SERIES', ('ROUTE-02', 'ROUTE-03', 'ROUTE-05'),
        'Corporate lending workbook plus earlier editions and exact issue coordinates.',
        'Published metrics, periods, units, zero/withheld status and classifier editions.'),
    ('CORP-SORS', ('ROUTE-06',),
        'Complete six-measure SORS coupled basis for all seven required full managed cases.',
        'Source identities, exact cells, input coverage, bounds, certificates and product acceptance.'),
    ('CORP-MANAGED', ('ROUTE-07', 'ROUTE-08', 'ROUTE-09', 'ROUTE-10'),
        'Qualified publisher input closures for real managed editions and mixed cascades.',
        'Independent member requirements, exact edition, publication token and delivery readback.'),
    ('CORP-OTHER-DOMAINS', ('ROUTE-02', 'ROUTE-03', 'ROUTE-10'),
        'Reviewed current and historical Rosstat, FNS, Minfin and lawfully delivered Frank RG materials.',
        'Layout-family-specific economic assertions and independent completeness knowledge.'),
)


def probe(repository, destination):
    from stratbox.actions.catalog.domains import load_domains
    from stratbox.core.network import HttpsEndpoint, HttpFailure, HttpRequest, RequestsTransport, exchange

    catalog = load_domains()
    rows = []
    source_id = 'cbr.corporate_lending.corp_debt_a'
    publication = catalog.get(source_id).publication
    locator = publication.locator
    parts = urlsplit(locator)
    request = HttpRequest('GET', locator, (HttpsEndpoint(parts.hostname, parts.path),),
        deadline_seconds=15, max_response_bytes=32 * 1024 * 1024, max_redirects=0)
    observed = datetime.now(timezone.utc).isoformat()
    with RequestsTransport() as transport:
        result = exchange(request, transport=transport)
    row = {'source_id': source_id, 'public_locator': locator, 'observed_at': observed,
        'provider': 'stratbox.core.network.RequestsTransport', 'request_limits': {
            'deadline_seconds': 15, 'max_response_bytes': 32 * 1024 * 1024, 'max_redirects': 0}}
    if isinstance(result, HttpFailure):
        row.update(outcome='unavailable', failure=structural(result),
            limitation='This environment did not acquire the declared publisher original.')
    elif result.status_code != 200 or not result.body.startswith(b'PK'):
        row.update(outcome='unavailable', http_status=result.status_code,
            received_bytes=len(result.body), received_sha256=sha256(result.body).hexdigest(),
            limitation='The response is not a successful XLSX publisher original.')
    else:
        identity = sha256(result.body).hexdigest()
        directory = destination / 'materials'
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / (identity + '.xlsx')
        path.write_bytes(result.body)
        row.update(outcome='acquired_unqualified', http_status=200,
            material={'path': path.relative_to(destination).as_posix(), 'sha256': identity,
                'bytes': len(result.body), 'origin': 'publisher', 'format': 'xlsx'},
            limitation='Byte acquisition does not establish historical layout, issue attribution or scientific correctness.')
    rows.append(row)
    return rows


def _supplied_inventory(path):
    value = json.loads(path.read_text(encoding='utf-8'))
    # This route accepts reviewed public metadata, never notebook source or
    # access-bearing Library identities and private local carriers.
    serialized = json.dumps(value, ensure_ascii=True)
    if any(token in serialized for token in ('libfile_', 'library-file:', 'oai-library://',
            'library_file_id', 'workspace_path', 'local_path', '/workspace/', '/tmp/')):
        raise ValueError('The supplied public corpus inventory contains private carrier information.')
    originals = tuple(value.get('source_originals', ()))
    notebooks = tuple(value.get('notebook_originals', ()))
    for row in originals:
        if (not isinstance(row.get('basename'), str) or Path(row['basename']).name != row['basename']
                or '/' in row['basename'] or '\\' in row['basename']
                or re.fullmatch('[a-f0-9]{64}', row.get('sha256', '')) is None
                or type(row.get('bytes')) is not int or row['bytes'] < 1
                or not row.get('source_id') or not row.get('actual_validation_status')):
            raise ValueError('A supplied original requires a neutral basename, exact bytes and explicit validation scope.')
    for row in notebooks:
        if (not row.get('role_id') or not row.get('neutral_goals')
                or re.fullmatch('[a-f0-9]{64}', row.get('sha256', '')) is None
                or any(name in row for name in ('basename', 'filename', 'cells', 'code', 'content'))):
            raise ValueError('Notebook provenance requires neutral roles/goals/digests without original code or private names.')
    if len({row['sha256'] for row in originals}) != len(originals) or len({row['role_id'] for row in notebooks}) != len(notebooks):
        raise ValueError('The supplied corpus inventory repeats an original or notebook role.')
    return originals, notebooks


def build(repository, destination, *, probe_publisher=False, supplied_inventory=None):
    before = source_digest(repository)
    destination.mkdir(parents=True, exist_ok=True)
    previous_path = destination / 'manifest.json'
    previous = json.loads(previous_path.read_text()) if previous_path.exists() else {}
    probes = [{**row, 'producer_source_sha256': row.get('producer_source_sha256', previous.get('source_sha256'))}
        for row in previous.get('publisher_probes', ())]
    if probe_publisher:
        probes.extend({**row, 'producer_source_sha256': before} for row in probe(repository, destination))
    originals, notebooks = _supplied_inventory(supplied_inventory) if supplied_inventory else ((), ())
    generators = []
    for domain_id in ('cbr', 'fns', 'minfin', 'rosstat', 'frank_rg', 'sors'):
        for path in sorted((repository / 'tests/domains_target' / domain_id).glob('*fixtures*.py')):
            generators.append({'path': path.relative_to(repository).as_posix(),
                'sha256': sha256(path.read_bytes()).hexdigest(), 'origin': 'controlled_fixture_generator',
                'publisher_material': False, 'limitation': 'The digest identifies generator code, not publisher input bytes.'})
    required = [{'id': identifier, 'routes': routes, 'material_scope': material,
        'semantic_assertions': assertions, 'outcome': 'missing_material',
        'coverage_knowledge': 'unknown', 'historical_scope': 'unverified',
        'access_and_publication': 'Use public or lawfully provided inputs; restricted source bytes stay outside public fixtures.'}
        for identifier, routes, material, assertions in MATERIAL_REQUIREMENTS]
    if originals:
        lookup = {row['id']: row for row in required}
        corporate = [row['sha256'] for row in originals if row['source_id'].startswith('cbr.corporate_lending.')]
        archives = [row['sha256'] for row in originals
            if (row.get('format') or (row.get('layout_scope') or {}).get('format')) == 'rar']
        if corporate:
            lookup['CORP-CBR-SERIES'].update(outcome='scoped_supplied_material_available',
                material_identities=corporate, coverage_knowledge='selected_supplied_originals',
                historical_scope='Only individually recorded dates, headers and executed validation scopes.')
            lookup['CORP-SORS'].update(outcome='complete_coupled_basis_unestablished',
                available_related_material_identities=corporate,
                limitation='These supplied workbooks do not establish the required July ten-source coupled corpus.')
        if archives:
            lookup['CORP-ARCHIVE'].update(outcome='one_archive_available_full_envelope_unestablished',
                material_identities=archives, coverage_knowledge='selected_supplied_archive_headers',
                limitation='One three-DBF archive does not establish the exact 35-form, 197-DBF input corpus.')
        others = [row['sha256'] for row in originals
            if row['source_id'].split('.', 1)[0] in {'rosstat', 'fns', 'minfin', 'frg', 'frank_rg'}]
        if others:
            lookup['CORP-OTHER-DOMAINS'].update(outcome='selected_originals_available_full_envelope_unestablished',
                material_identities=others, coverage_knowledge='individually_recorded_originals',
                limitation='Selected originals and executed finite sections do not establish all domain materials, historical layouts or independent expected coverage.')
    after = source_digest(repository)
    report = {'schema': 'stratbox.wave-vi-corpus/1', 'status': 'incomplete',
        'source_sha256': before, 'source_after_sha256': after, 'source_unchanged': before == after,
        'publisher_probes': probes, 'controlled_fixture_generators': generators,
        'supplied_source_originals': originals, 'notebook_originals': notebooks,
        'required_materials': required,
        'available_publisher_originals': len({row['sha256'] for row in originals}
            | {row['material']['sha256'] for row in probes if row['outcome'] == 'acquired_unqualified'}),
        'available_supplied_originals': len(originals), 'materialized_notebook_originals': len(notebooks),
        'inventory_input_sha256': sha256(supplied_inventory.read_bytes()).hexdigest() if supplied_inventory else None,
        'corpus_accounting_status': 'passed' if before == after else 'source_changed',
        'limitations': ['Controlled routes are verified independently through exact executed test nodes.',
            'A current rolling workbook alone cannot qualify older editions or a complete archive.',
            'Availability and publisher attribution by names/headers do not establish HTTPS origin or scientific acceptance.',
            'Each exact original and full task goal requires its own executed semantic validation.',
            'Unestablished full input scopes keep their publisher and corresponding real-workload gates open.']}
    (destination / 'manifest.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--probe-publisher', action='store_true')
    parser.add_argument('--supplied-inventory', type=Path)
    args = parser.parse_args(argv)
    sys.path.insert(0, str(args.repository.resolve() / 'src'))
    report = build(args.repository.resolve(), args.output_dir.resolve(), probe_publisher=args.probe_publisher,
        supplied_inventory=args.supplied_inventory.resolve() if args.supplied_inventory else None)
    print(json.dumps({key: report[key] for key in ('status', 'available_publisher_originals', 'source_unchanged')}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
