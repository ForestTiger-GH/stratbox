"""P19.V/P23.X catalog coverage, including neutral consumers and immutable exclusions.

Run pytest on this file for the declaration audit. STRATBOX_RELEASE_MATRIX writes an
optional JSON report to a new file. STRATBOX_RELEASE_EVIDENCE points to a reviewed
evidence manifest. STRATBOX_RELEASE_STRICT=1 requires every applicable cell to close.
A successful catalog-only test never certifies a publisher edition.
"""
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from importlib import import_module
import json
import os
from pathlib import Path

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.catalog.selection import source_records
from stratbox.sdk.analytical.cbr_workbooks import catalog as workbooks
from stratbox.sdk.analytical.cbr_surveys import catalog as surveys
from stratbox.shared.data.space.source_profiles import source_profile
from tests.actions_target import test_catalog_census as census
from tests.actions_target.release_expectations import (
    BANK, BASELINE, BEFORE, BOOKS, BULLETIN, DELIVERED, DENSITY, DOCUMENTS, ESCROW, EXCLUDED, FORMS,
    OBS20, OPERATIONAL, PUBLICATION_FEEDS, QUOTAS, SUPPORT, TERRITORIAL, VARIANTS, expected_roles, review_group,
)


@dataclass(frozen=True)
class Cell:
    kind: str
    target: str
    asset: str
    role: str
    entrance: str
    use: str
    codec: str
    producer: str
    retention: tuple
    parser: str
    support: tuple
    reader: str
    indicators: tuple
    consumer: str
    test: str
    disposition: str = 'needs_edition'
    result: str = 'not_run'
    edition_fixture: str = ''
    failure_fixture: str = ''

    @property
    def key(self):
        return '|'.join((self.kind, self.target, self.asset, self.role, self.entrance, self.use))


def _population():
    from stratbox.domains.russia.rosstat.common.population.editions import LAYOUTS
    from stratbox.domains.russia.rosstat.common.population.records import selection

    assert set(LAYOUTS) == ({(BULLETIN, str(year)) for year in range(2012, 2025)}
                            | {(OPERATIONAL, str(year)) for year in range(2020, 2026)})
    assert sum(edition.annual for edition in LAYOUTS.values()) == 7
    for target, year in LAYOUTS:
        assert set(selection(target, year)) == expected_roles(target) - (
            {'averages'} if int(year) < 2018 else set())


def _scope(snapshot):
    records = source_records(snapshot.domains)
    groups = {kind: {k for k, (tag, _) in records.items() if tag == kind} for kind in ('series', 'feed')}
    domains = tuple(snapshot.domains.domains.values())
    groups.update(calculation={k for domain in domains for k in domain.calculations},
                  product={k for domain in domains for k in domain.products},
                  scenario={a.id for a in snapshot.actions.list(kind='scenario')},
                  cascade={a.id for a in snapshot.actions.list(kind='cascade')})
    for kind, keys in groups.items():
        expected = getattr(census, 'EXPECTED_' + kind.upper() + ('' if kind == 'series' else 'S'))
        assert keys == expected | {name for name in census.MARTS if name.startswith(kind + '.')}
        assert EXCLUDED[kind] <= keys
        keys.difference_update(EXCLUDED[kind])
    assert tuple(len(groups[k]) for k in EXCLUDED) == (96, 8, 20, 11, 8, 3)
    assert Counter(map(review_group, groups['series'])) == QUOTAS
    assert set(snapshot.domains.neutral_products) == {'regional_mart', DENSITY + '.table'}
    assert set(snapshot.domains.neutral_calculations) == {DENSITY}
    groups['calculation'].add(DENSITY)
    groups['product'].update(snapshot.domains.neutral_products)
    return groups


def _roles(series, record, profile, books, survey):
    if series in BOOKS:
        spec = books[series]
        assert spec['code'] == BOOKS[series][0]
        assert record.record_profile_ids and record.statistical_service
        return spec['tables']
    if series in VARIANTS:
        spec = survey[series]
        assert spec['profile'] in record.record_profile_ids
        assert set(spec['support']) == set(SUPPORT.get(series, ()))
        assert {item.part for item in record.extractions} == set(spec['tables'])
        return spec['tables']
    if series in DOCUMENTS:
        return (record.commands['command.table.extract'].settings.scope,)
    if series.startswith('fns.'):
        return import_module(record.statistical_service).profiles(series)
    if series in DELIVERED or series.startswith(('rosstat.', 'minfin.')):
        return import_module(record.statistical_service).table_roles(series)
    return () if series == OBS20 else (profile.table,)


_TESTS = {
    'R01': 'integration/space/test_population_corpus.py',
    'R02': 'domains_target/minfin/test_real_matrices.py',
    'R03': 'domains_target/frank_rg/test_captioned_matrices.py',
    'R04': 'integration/standard_routes/test_selected_cbr_forms.py',
    'R05': 'unit/cbr_offices/test_snapshot_replay.py',
    'R06': 'integration/standard_routes/test_cbr_worksheet_editions.py',
    'R07': 'integration/standard_routes/test_product_domains.py',
    'R08': 'integration/standard_routes/test_cbr_survey_goals.py',
    'R09': 'integration/space/fns/test_goal_matrix.py',
}


def _consumers(series, role):
    if series == TERRITORIAL or series in {BULLETIN, OPERATIONAL} and role == 'regions':
        return DENSITY
    if series == BANK:
        return 'cbr.offices.table'
    if series in FORMS:
        return 'cbr.forms.' + series.rsplit('.', 1)[1] + '.model'
    if series == ESCROW:
        return 'cbr.escrow.history'
    if series.startswith('fns.'):
        return series + '.regional'
    if series.startswith('minfin.'):
        return 'minfin.nwf.overview' if '.nwf.' in series else 'minfin.budget.overview'
    return 'operation.delivery.files'


def _publication_cells(snapshot, groups):
    for feed, purpose in PUBLICATION_FEEDS.items():
        assert feed in groups['feed'] and snapshot.domains.get(feed).purpose == purpose
        operations = {v.operation for v in snapshot.transitions.find(target=feed)}
        release = purpose == 'readable_release'
        expected = ({'operation.publication.collect', 'operation.publication.render_readable'}
                    if release else {'operation.publication.watch'})
        assert operations == {'operation.source.check'} | expected
        fixture = 'actions_target/test_publication_policy.py'
        yield Cell('feed', feed, 'index', 'listing', 'external', 'collect' if release else 'watch',
                   'index', 'operation.publication.collect' if release else 'operation.publication.watch',
                   (), 'command.publication.scan', (), '', (), 'command.publication.record', fixture)
        if release:
            assert snapshot.routes.resolve(feed).entry_role == 'readables'
            yield Cell('feed', feed, 'main', 'document', 'external', 'render',
                       'html', 'operation.publication.render_readable', ('readables',),
                       'command.publication.render_readable', (), '', (), 'readables', fixture)
        else:
            assert not any(route.target == feed for route in snapshot.routes.entries)


def _sources(snapshot, groups):
    yield from _publication_cells(snapshot, groups)
    books = {book['series']: book for book in workbooks()}
    survey = {item['series']: item for item in surveys()}
    assert set(survey) == set(VARIANTS)
    assert sum(len(s['tables']) for s in survey.values()) == 40
    assert set(books) == set(BOOKS)
    assert sum(len(s['tables']) for s in books.values()) == 162
    by_series = defaultdict(list)
    for domain in snapshot.domains.domains.values():
        for binding in domain.field_bindings:
            assert binding.indicator_id in snapshot.statistics.indicators
            by_series[binding.series].append(binding)
    for route in (*snapshot.routes.entries, *snapshot.routes.numbered):
        series = route.target
        kind = 'series' if series in groups['series'] else 'feed'
        if series not in groups[kind] or series in PUBLICATION_FEEDS:
            continue
        profile = source_profile(route)
        assert profile.family != 'unbound'
        delivered = profile.local_only
        if kind == 'series':
            assert delivered == (series in DELIVERED)
        asset = route.asset_id + ('*' if route.digits else '')
        fixture = _TESTS[review_group(series)] if kind == 'series' else 'actions_target/test_data_space_routes.py'
        if series in DOCUMENTS:
            fixture = 'domains_target/minfin/test_fund_documents.py'
        if series == OBS20:
            fixture = 'integration/standard_routes/test_domain_lifecycle_qualification.py'
        original = Cell(kind, series, asset, 'source', 'delivery' if delivered else 'external', 'acquire',
                        route.partition, 'operation.series.acquire', ('originals',), '', (), 'bytes', (),
                        'operation.delivery.files', fixture)
        yield original
        yield replace(original, entrance='originals', use='reopen', producer='operation.originals.open')
        if kind == 'feed':
            continue
        record = snapshot.domains.get(series, kind='series')
        roles = _roles(series, record, profile, books, survey)
        assert len(roles) == len(set(roles)) and set(roles) == expected_roles(series), (series, roles)
        if series == OBS20:
            yield replace(original, entrance='originals', use='reject_expansion', retention=())
            continue
        if series in FORMS:
            assert route.for_purpose('dbf-to-csv').entry_role == 'technical'
            yield replace(original, role='dbf-pair', entrance='originals', use='convert',
                          producer='operation.dbf.convert', retention=('technical',),
                          reader='operation.technical.restore_dbf', support=('preservation',))
        parser = 'command.records.extract_group' if series in {BULLETIN, OPERATIONAL} else 'command.table.extract'
        assert parser in record.commands and callable(record.commands[parser].method.resolve())
        assert profile.reader
        if series.startswith(('fns.', 'rosstat.')) or series.startswith('minfin.') and series not in DOCUMENTS:
            assert by_series[series], series
        for role in roles:
            fields = tuple(sorted({binding.indicator_id for binding in by_series[series]
                                   if binding.qualifiers.get('table_id', role) == role}))
            supporting = survey[series]['support'] if series in survey else ()
            support = tuple(sorted({*profile.requires, *supporting, *(key for extraction in record.extractions
                                  if extraction.part == role or series.startswith('fns.') for key in extraction.controls)}))
            action = ('operation.records.extract_group' if series in {BULLETIN, OPERATIONAL}
                      else 'operation.series.extract_workbook' if series in BOOKS or series in survey
                      else 'operation.series.extract_any')
            state = 'needs_provider' if series == 'minfin.nwf.veb_deposits' else 'needs_edition'
            reader = (survey[series]['profile'] if series in survey else
                      books[series]['profiles'][0] if series in books else
                      'rosstat.population.' + role + '.compact' if series in {BULLETIN, OPERATIONAL} else
                      role if series.startswith('fns.') else
                      'statistical.matrix' if series.startswith('minfin.') and series not in DOCUMENTS else
                      profile.reader)
            cell = replace(original, role=role, use='extract', producer=action, retention=('originals', 'records'),
                           parser=parser, support=support, reader=reader, indicators=fields,
                           consumer=_consumers(series, role), disposition=state)
            yield cell
            yield replace(cell, entrance='originals', retention=('records',))
            yield replace(cell, entrance='records', use='replay', producer='operation.records.open', retention=(),
                          disposition='needs_edition')
            if series in FORMS:
                yield replace(cell, entrance='technical', use='restore', producer='operation.technical.restore_dbf')


def _applications(snapshot, groups):
    for kind in ('calculation', 'product', 'scenario', 'cascade'):
        for target in sorted(groups[kind]):
            if kind in ('scenario', 'cascade'):
                action = snapshot.actions.get(target)
                calls = tuple(sorted(action.possible_calls))
                assert action.kind == kind
            else:
                record = snapshot.domains.get(target, kind=kind)
                calls = tuple(sorted(record.commands))
                if kind == 'product':
                    assert record.product_contract and bool(record.placement) == (target in snapshot.routes.products)
                else:
                    assert calls, target
            test = ('integration/space/test_universe_transitions.py' if target.startswith(DENSITY)
                    else 'unit/macrobanks/cbr_forms/test_reviewed_measurements.py' if target.startswith('cbr.forms.f')
                    else 'integration/cbr_sors_restoration/test_worksheet_parity.py' if target.startswith('cbr.sors')
                    else 'actions_target/test_catalog_census.py')
            retention = (('wiki',) if kind == 'product' and target in snapshot.routes.products
                         else ('records',) if kind == 'calculation' else ())
            condition = 'needs_edition'
            if target in ('cbr.forms.f134.model', 'cbr.forms.f803.model'):
                series = 'cbr.reporting_forms.' + target.split('.')[2]
                if not source_profile(snapshot.routes.resolve(series)).calculable:
                    condition = 'failed'
            for use in ('standalone', 'combined', 'restart'):
                yield Cell(kind, target, '', kind, 'bound_inputs', use, '', target, retention,
                           '', calls, '', (), target, test, condition,
                           'formula_unqualified' if condition == 'failed' else 'not_run')
    for operation in ('operation.publication.transcribe', 'operation.readables.open', 'operation.readables.retain'):
        assert snapshot.transitions.find(operation=operation)
        yield Cell('transcription', operation, '', 'rendition', 'originals' if operation.endswith('transcribe')
                   else 'readables', 'review', '', operation, ('readables',) if operation.endswith('retain') else (),
                   '', ('source_anchor', 'confidence', 'review'), 'anchored-transcription', (), operation,
                   'integration/space/test_anchored_readables.py', 'needs_provider')


def matrix(snapshot):
    groups = _scope(snapshot)
    rows = [*_sources(snapshot, groups), *_applications(snapshot, groups)]
    assert len({c.key for c in rows}) == len(rows)
    excluded = frozenset().union(*EXCLUDED.values())
    for cell in rows:
        assert not {cell.target, cell.consumer, cell.producer} & excluded
        assert (Path(__file__).parents[1] / cell.test).is_file()
    for kind, names in groups.items():
        assert {c.target for c in rows if c.kind == kind} == names
    return {c.key: c for c in sorted(rows, key=lambda c: c.key)}


def _bytes(root, spec, *, limit):
    """Require local material under the manifest directory, never a URL or arbitrary path."""
    assert set(spec) == {'file', 'sha256'} and type(spec['file']) is str
    file = (root / spec['file']).resolve(strict=True)
    assert file.is_relative_to(root) and file.is_file() and 0 < file.stat().st_size <= limit
    digest = sha256()
    with file.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    assert digest.hexdigest() == spec['sha256']
    return file


def _attest(rows, identity, manifest):
    """Consume only independently reviewed, catalog-bound, per-cell host results."""
    if not manifest:
        return rows
    path = Path(manifest).resolve(strict=True)
    assert path.stat().st_size <= 16 * 1024**2
    doc = json.loads(path.read_text(encoding='utf-8'))
    assert doc['catalog'] == identity and doc['baseline'] == BASELINE
    assert isinstance(doc['cases'], list)
    checked = dict(rows)
    seen, verified = set(), set()
    for entry in doc['cases']:
        key = entry['key']
        assert key in rows and key not in seen
        seen.add(key)
        cell = rows[key]
        if entry['result'] in ('failed', 'skipped', 'synthetic_only'):
            assert entry['reason'].strip()
            condition = {'failed': 'failed', 'synthetic_only': 'synthetic_only'}.get(entry['result'], cell.disposition)
            checked[key] = replace(cell, result=entry['result'] + ': ' + entry['reason'], disposition=condition)
            continue
        assert cell.disposition != 'failed' and entry['result'] == 'passed'
        assert entry['reviewer'].strip() and entry['edition'].strip() and entry['real_edition'] is True
        for field in ('native', 'negative', 'oracle'):
            item = entry[field]
            link = item['file'], item['sha256']
            if link not in verified:
                _bytes(path.parent, item, limit=2 * 1024**3)
                verified.add(link)
        assert len({entry[f]['sha256'] for f in ('native', 'negative', 'oracle')}) == 3
        trace = json.loads(_bytes(path.parent, entry['trace'], limit=2 * 1024**2).read_text(encoding='utf-8'))
        assert trace['key'] == key and trace['catalog'] == identity and trace['test_id'].strip()
        assert trace['native'] == entry['native']['sha256'] and trace['negative'] == entry['negative']['sha256']
        assert trace['rejection'].strip() and trace['consumed'] is True
        assert trace['restart_process'] != trace['original_process'] and trace['restart_downloads'] == 0
        assert not set(trace['executed_targets']) & frozenset().union(*EXCLUDED.values())
        assert all(trace[phase] == entry['oracle']['sha256'] for phase in ('standalone', 'combined', 'restart'))
        if cell.disposition == 'needs_provider':
            assert trace['provider'].strip()
        checked[key] = replace(cell, disposition='supported', result='reviewed_pass',
                               edition_fixture=entry['native']['sha256'], failure_fixture=entry['negative']['sha256'])
    return checked


def test_before_after_scope_and_public_bindings():
    snapshot = catalog_snapshot()
    _population()
    after = Counter(a.kind for a in snapshot.actions.definitions.values())
    extensions = Counter(name.partition('.')[0] for name in census.MARTS | census.PUBLICATIONS)
    assert after == Counter(BEFORE) + Counter(command=1, operation=4) + extensions
    indexed = defaultdict(set)
    for variant in snapshot.transitions.entries:
        address = variant.operation, variant.case, variant.target, variant.asset_id
        indexed[address].add(variant.digest)
    assert all(len(digests) == 1 for digests in indexed.values())
    assert {item.operation for item in snapshot.transitions.entries} == {
        a.id for a in snapshot.actions.list(kind='operation')}
    base = matrix(snapshot)
    for target in FORMS:
        assert snapshot.transitions.find(operation='operation.dbf.convert', target=target)
        assert snapshot.transitions.find(operation='operation.technical.restore_dbf', target=target)
    assert not any(c.target == OBS20 and c.use in {'extract', 'replay'} for c in base.values())
    assert not any(c.target in DELIVERED and c.entrance == 'external' for c in base.values())
    assert {c.target for c in base.values() if c.consumer == DENSITY and c.kind == 'series'} == {
        TERRITORIAL, BULLETIN, OPERATIONAL}
    assert not any(c.disposition == 'supported' for c in base.values())
    checked = _attest(base, snapshot.identity, os.environ.get('STRATBOX_RELEASE_EVIDENCE'))
    pending = {key: c.disposition for key, c in checked.items() if c.disposition != 'supported'}
    if output := os.environ.get('STRATBOX_RELEASE_MATRIX'):
        report = dict(baseline=BASELINE, before=dict(BEFORE), after=dict(after), catalog=snapshot.identity,
                      exclusions={k: sorted(v) for k, v in EXCLUDED.items()},
                      findings=dict(Counter(pending.values())), ready=not pending,
                      rows=[dict(key=key, **asdict(cell)) for key, cell in checked.items()])
        with Path(output).open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
    if os.environ.get('STRATBOX_RELEASE_STRICT') == '1':
        assert not pending, (Counter(pending.values()), tuple(pending)[:12])


def test_missing_skipped_and_stale_evidence_never_pass(tmp_path):
    cell = Cell('series', BANK, 'main', 'offices', 'records', 'replay', 'capture',
                'operation.records.open', (), '', (), 'csv', (), 'cbr.offices.table', '')
    base = {cell.key: cell}
    evidence = tmp_path / 'case.json'
    doc = dict(baseline=BASELINE, catalog='one',
               cases=[dict(key=cell.key, result='skipped', reason='missing edition')])
    evidence.write_text(json.dumps(doc), encoding='utf-8')
    assert _attest(base, 'one', evidence)[cell.key].disposition == 'needs_edition'
    with pytest.raises(AssertionError):
        _attest(base, 'another', evidence)
    doc['cases'] *= 2
    evidence.write_text(json.dumps(doc), encoding='utf-8')
    with pytest.raises(AssertionError):
        _attest(base, 'one', evidence)


def test_reviewed_evidence_requires_a_matching_negative_and_cross_process_result(tmp_path):
    cell = Cell('series', BANK, 'main', 'offices', 'records', 'replay', 'capture',
                'operation.records.open', (), '', (), 'csv', (), 'cbr.offices.table', '')
    base = {cell.key: cell}

    def fixture(name, data):
        (tmp_path / name).write_bytes(data)
        return {'file': name, 'sha256': sha256(data).hexdigest()}

    case = dict(key=cell.key, result='passed', real_edition=True, reviewer='test', edition='test',
                native=fixture('native', b'source'), negative=fixture('negative', b'damaged'),
                oracle=fixture('expected', b'rows'))
    expected = case['oracle']['sha256']
    trace = dict(key=cell.key, catalog='one', test_id='test', native=case['native']['sha256'],
                 negative=case['negative']['sha256'], rejection='bad schema', consumed=True,
                 original_process='a', restart_process='b', restart_downloads=0,
                 executed_targets=[BANK], standalone=expected, combined=expected, restart=expected)
    case['trace'] = fixture('trace', json.dumps(trace).encode())
    evidence = tmp_path / 'case.json'
    evidence.write_text(json.dumps(dict(baseline=BASELINE, catalog='one', cases=[case])), encoding='utf-8')
    assert _attest(base, 'one', evidence)[cell.key].result == 'reviewed_pass'
    (tmp_path / 'negative').write_bytes(b'changed')
    with pytest.raises(AssertionError):
        _attest(base, 'one', evidence)
