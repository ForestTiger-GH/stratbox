"""Small stable public paths, verified migration and one regional release per export."""

from functools import lru_cache
from hashlib import sha256
import json
from zipfile import ZipFile

import pytest

from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES, INDEX_NAME
from stratbox.sdk import DataSpace
from stratbox.sdk.space.results.receipts import receipt
from tests.integration.space.test_banking_forms_reuse import DAY, NAME, TARGET, _dbf


BASE = 'wiki/regional-mart'
PRODUCT = 'cbr.forms.workbook'
SLUG = 'banking-forms'
BOOK = 'Report.xlsx'
SCOPE = '135-2026-04-01-0123456789ab'


@lru_cache(maxsize=64)
def _book(version, profile, role):
    from datetime import datetime
    from io import BytesIO
    import xlsxwriter
    from stratbox.actions.products.excel_layout import navigation, styles, write
    from stratbox.actions.products.regional_mart.contracts import TOC
    from stratbox.actions.products.regional_mart.periods.catalog import sheets_for

    stream = BytesIO()
    with xlsxwriter.Workbook(stream, {'constant_memory': True}) as workbook:
        workbook.set_properties({'created': datetime(2000, 1, 1)})
        home = workbook.add_worksheet(TOC)
        home.write(0, 0, version.decode())
        formats = styles(workbook)
        for i, sheet in enumerate(sheets_for(profile, role), 1):
            home.write_url(i, 3, sheet.report, string='Открыть источник')
            write(workbook.add_worksheet(sheet.name), (navigation(),), formats, (), False, lambda: None)
    return stream.getvalue()


def _regional_files(version, profile, partial):
    from stratbox.actions.products.regional_mart.periods.catalog import sheets_for
    from stratbox.actions.products.regional_mart.periods.qualification import assess_coverage, decide_publication
    from stratbox.shared.reference.geography import registry_digest

    files = {name: _book(version, profile, role) for role, name in BOOK_NAMES.items()}
    plans = {role: [vars(s) for s in sheets_for(profile, role)] for role in BOOK_NAMES}
    coverage = {role: {item['metric_id']: dict(required=0, satisfied=0, missing=0,
                                                observed=0, calculated=0, supplementary=0)
                       for item in plan} for role, plan in plans.items()}
    selected = plans['monthly'][0]
    target = selected['targets'][0]
    need = 2 if partial else 1
    coverage['monthly'][selected['metric_id']].update(required=need, satisfied=1, observed=1, missing=need - 1)
    totals = dict(required=need, satisfied=1, values=1, rejected=0)
    assessment = assess_coverage(profile, 'inputs', coverage, totals, {target}, [], {})
    decision = decide_publication(assessment, True)
    evidence = dict(coverage=coverage, totals=totals, rejected=[], assessment=assessment.document())
    files.update({'observations.jsonl.gz': b'facts', 'coverage.json': json.dumps(evidence).encode()})
    index = dict(schema='regional-period-edition', sha256={k: sha256(v).hexdigest() for k, v in files.items()},
                 input_snapshot='inputs', profile=profile, workbooks=BOOK_NAMES, outcome=decision.outcome,
                 measures=plans, scope=decision.scope, rejected=[], sources=[dict(target=target)],
                 registry_sha256=registry_digest())
    files[INDEX_NAME] = json.dumps(index).encode()
    files['COMMITTED.json'] = json.dumps(dict(index=INDEX_NAME, sha256=sha256(files[INDEX_NAME]).hexdigest())).encode()
    return files, {'input_snapshot': 'inputs', 'status': decision.execution, 'registry_sha256': registry_digest()}


def _publish(space, version, *, profile='ru-macro', partial=False):
    files, meta = _regional_files(version, profile, partial)
    refs = space.publish_product('regional_mart', profile, files, metadata=meta)
    return receipt(space, 'regional_mart', refs, outcome=meta['status'],
                   roles={ref.relative_path: 'workbook' if ref.member in BOOK_NAMES.values() else 'metadata'
                          for ref in refs})


def test_default_partial_profile_and_zip_are_disjoint_and_history_is_private(tmp_path):
    with DataSpace.open(tmp_path) as space:
        old = _publish(space, b'first')
        full = _publish(space, b'full')
        partial = _publish(space, b'partial', partial=True)
        other = _publish(space, b'core', profile='ru-core')
        assert len(space.folder(BASE).members) == len(space.folder(BASE + '/partial').members) == 3
        assert {file.relative_to(tmp_path / BASE).as_posix() for file in (tmp_path / BASE).rglob('*')
                if file.is_file()} == {prefix + book for prefix in ('', 'partial/', 'ru-core/')
                                        for book in BOOK_NAMES.values()}
        for run in (old, full, partial, other):
            assert all(p.is_relative_to(tmp_path / '.stratbox/editions') for p in run.files(role='metadata'))
        for choice, version in ((old, b'first'), (BASE, b'full'), (partial, b'partial'),
                                (BASE + '/ru-core', b'core'), (BASE + '/partial', b'partial')):
            with space.export_zip(choice) as archive, ZipFile(archive.path) as files:
                assert set(files.namelist()) == set(BOOK_NAMES.values())
                assert all(files.read(name) == _book(version, 'ru-core' if version == b'core' else 'ru-macro', role)
                           for role, name in BOOK_NAMES.items())
        with space.export_zip(old, include_coverage=True) as archive, ZipFile(archive.path) as files:
            assert set(files.namelist()) == {*BOOK_NAMES.values(), 'coverage.json'}
        assert not space.migrate_layout()
        assert {item.state for item in space.audit_layout()} == {'ready'}


def test_regional_integrity_and_locked_workbook_rollback(tmp_path, monkeypatch):
    from stratbox.core.storage.filestore.local import _LocalStage

    with DataSpace.open(tmp_path) as space:
        before = _publish(space, b'old')
        files, meta = _regional_files(b'bad', 'ru-macro', False)
        files[BOOK_NAMES['monthly']] = b'changed'
        with pytest.raises(ValueError, match='Unexpected member content'):
            space.publish_product('regional_mart', 'ru-macro', files, metadata=meta)
        del files[BOOK_NAMES['monthly']]
        with pytest.raises(ValueError, match='Incomplete regional'):
            space.publish_product('regional_mart', 'ru-macro', files, metadata=meta)
        original = _LocalStage.commit
        attempted = []

        def locked(stage, mode, expected_revision):
            if stage.destination.parent == tmp_path / BASE:
                attempted.append(stage.destination.name)
                if len(attempted) == 2:
                    raise PermissionError('occupied in Excel')
            return original(stage, mode, expected_revision)

        with monkeypatch.context() as patch:
            patch.setattr(_LocalStage, 'commit', locked)
            with pytest.raises(PermissionError, match='occupied in Excel'):
                _publish(space, b'changed')
        assert len(attempted) >= 3
        assert space.open_edition('regional_mart', 'ru-macro') == before.product_refs
        assert all(space.read(ref) == _book(b'old', 'ru-macro', role)
                   for role, name in BOOK_NAMES.items() for ref in before.product_refs if ref.member == name)
    with DataSpace.open(tmp_path, create=False) as space:
        assert space.open_edition('regional_mart', 'ru-macro') == before.product_refs
        assert len(_publish(space, b'retry').downloads()) == 3


def test_preflight_sees_year_and_reports_actual_path_without_touching_disk(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        assert not space.audit_layout()
        assert not space.incoming(TARGET, '2026', create=False).exists()
        manual = space.incoming(TARGET, DAY) / NAME
        assert manual.parent == space.incoming(TARGET, '2026', create=False)
        manual.write_bytes(_dbf())
        plan = space.prepare('dbf_csv', form_codes=('135',), dates_override=(DAY,), save_originals=False)
        before = set(tmp_path.rglob('*'))
        item, = space.preflight(plan).items
        assert item.action == 'admit' and item.path == manual.relative_to(tmp_path).as_posix()
        assert space.audit_layout()[0].state == 'manual'
        assert set(tmp_path.rglob('*')) == before
        run = space.run(plan)
        assert run.outcome == 'succeeded'
        assert {len(ref.relative_path.split('/')) for ref in run.technical_refs} == {7}
        assert not any(path.name in {'incoming', 'rolling', DAY} for path in tmp_path.rglob('*')
                       if path.is_dir() and '.stratbox' not in path.parts)


def test_wrong_year_does_not_silently_change_issue(tmp_path):
    with DataSpace.open(tmp_path) as space:
        source = space.incoming(TARGET, '2025') / NAME
        source.write_bytes(_dbf())
        item, = space.preflight('dbf_csv', form_codes=('135',), dates_override=(DAY,)).items
        assert item.action == 'conflict' and item.path == source.relative_to(tmp_path).as_posix()
        with pytest.raises(ValueError, match='issue_conflict'):
            space.admit(TARGET)
        assert space.audit_layout()[0].state == 'review'
        assert not space.inventory(TARGET)


def test_stable_selection_labels_and_no_nested_product_members(tmp_path):
    with DataSpace.open(tmp_path) as space:
        with pytest.raises(ValueError, match='single filename'):
            space.publish_product(PRODUCT, 'default', {'a/b/c/Book.xlsx': b'x'})
        assert not (tmp_path / 'wiki').exists()
        one, = space.publish_product(PRODUCT, SCOPE, {BOOK: b'first'})
        two, = space.publish_product(PRODUCT, SCOPE[:-12] + 'f' * 12, {BOOK: b'other'})
        assert one.relative_path == f'wiki/{SLUG}/135-2026-04-01/{BOOK}'
        assert two.relative_path == f'wiki/{SLUG}/135-2026-04-01-selection-2/{BOOK}'
    with DataSpace.open(tmp_path) as space:
        again, = space.publish_product(PRODUCT, SCOPE, {BOOK: b'new'})
        assert again.relative_path == one.relative_path
        assert space.read(two) == b'other' and space.read(one) == b'first'
        assert not space.migrate_layout()


def test_migration_tracks_old_alias_receipts_and_unrelated_paths(tmp_path):
    with DataSpace.open(tmp_path) as space:
        before, = space.store.publish('wiki', SLUG + '/' + SCOPE, {BOOK: b'original'},
                                      metadata={'target': PRODUCT}, basis='legacy', display={BOOK: SCOPE + '/' + BOOK})
        run = receipt(space, 'banking_forms', (before,), roles={before.relative_path: 'workbook'})
        manual = tmp_path / 'records/russia/authorities/cbr/reporting-forms/2023/rolling/unknown.csv'
        manual.parent.mkdir(parents=True)
        manual.write_bytes(b'unknown')
        preview = space.audit_layout()
        assert {item.state for item in preview} == {'project', 'review'}
        assert space.migrate_layout() == space.migrate_layout(apply=True)
        assert not (tmp_path / before.relative_path).parent.exists()
        assert manual.read_bytes() == b'unknown'
        assert space.read(before) == b'original'
    with DataSpace.open(tmp_path) as space:
        result = space.open_result('banking_forms', run.run_id)
        assert result.files(role='workbook') == (tmp_path / f'wiki/{SLUG}/135-2026-04-01/{BOOK}',)
        assert space.store.check_members(result.product_refs)
        assert not space.migrate_layout()


def test_migrate_versioned_source_records_and_regional_edition(tmp_path):
    with DataSpace.open(tmp_path) as space:
        prefix = 'russia/authorities/cbr/project-finance/2022/2022-01-01/escrow'
        meta = {'target': 'cbr.project_finance.escrow', 'issue': '2022-01-01', 'filename': '01012022.xlsx'}
        old, = space.store.publish('originals', prefix, {'source.xlsx': b'old'}, metadata=meta, basis='old')
        new, = space.store.publish('originals', prefix, {'source.xlsx': b'new'}, metadata=meta, basis='new')
        records, = space.store.publish('records', prefix, {'observations/part-0001.csv': b'csv'},
                                       metadata=meta, basis='initial', parent=new)
        files, info = _regional_files(b'books', 'ru-macro', True)
        wiki = space.store.publish('wiki', 'regional-mart/ru-macro-partial', files,
                                   metadata={'target': 'regional_mart', **info}, basis='old')
        public = tmp_path / 'originals/russia/authorities/cbr/project-finance/01012022.xlsx'
        public.write_bytes(b'user')
        with pytest.raises(FileExistsError):
            space.migrate_layout(apply=True)
        assert all((tmp_path / r.key).is_file() for r in (old, new, records, *wiki))
        public.write_bytes(b'new')
        assert len(space.migrate_layout(apply=True)) == 10
        assert not any((tmp_path / r.key).exists() for r in (old, new, records, *wiki))
        assert public.read_bytes() == b'new' and space.read(old) == b'old'
        assert space.store.path(records) == tmp_path / 'records/russia/authorities/cbr/project-finance/2022/2022-01-01.csv'
        assert {path.name for path in (tmp_path / BASE / 'partial').iterdir()} == set(BOOK_NAMES.values())
        assert not space.migrate_layout()
        assert all(item.state == 'ready' for item in space.audit_layout())


def test_reopen_pinned_old_and_new_sets_and_reject_mixed_archives(tmp_path):
    with DataSpace.open(tmp_path) as space:
        old = _publish(space, b'first')
        selection = space.folder(BASE)
        new = _publish(space, b'new')
        _publish(space, b'partial', partial=True)
    with DataSpace.open(tmp_path, create=False, mode='offline') as space:
        first = space.open_result('regional_mart', old.run_id)
        second = space.open_result('regional_mart', new.run_id)
        for choice, expected in ((selection, b'first'), (first, b'first'), (first.product_refs, b'first'),
                                 (second, b'new'), (space.folder(BASE), b'new'), (BASE, b'new')):
            with space.export_zip(choice, include_coverage=True) as archive, ZipFile(archive.path) as files:
                assert set(files.namelist()) == {*BOOK_NAMES.values(), 'coverage.json'}
                assert all(files.read(name) == _book(expected, 'ru-macro', role)
                           for role, name in BOOK_NAMES.items())
        with pytest.raises(ValueError, match='complete set'):
            with space.export_zip(first.product_refs + second.product_refs):
                pytest.fail('A mixed edition must not produce an archive.')
        assert {file.read_bytes() for file in second.downloads()} == {_book(b'new', 'ru-macro', role) for role in BOOK_NAMES}


def test_migrate_distinct_selections_and_keep_full_and_partial_aliases_on_reopen(tmp_path):
    scopes = ('custom-' + '0' * 12, 'custom-' + '1' * 12)
    with DataSpace.open(tmp_path) as space:
        for index, scope in enumerate(scopes, start=1):
            space.store.publish('wiki', SLUG + '/' + scope, {BOOK: str(index).encode()},
                                metadata={'target': PRODUCT}, basis='old', display={BOOK: scope + '/' + BOOK})
        assert len(space.migrate_layout(apply=True)) == 2
    with DataSpace.open(tmp_path, create=False) as space:
        for index, scope in reversed(list(enumerate(scopes, start=1))):
            label = 'selection' if index == 1 else 'selection-2'
            full, = space.publish_product(PRODUCT, scope, {BOOK: b'new' + str(index).encode()})
            partial, = space.publish_product(PRODUCT, scope, {BOOK: b'limited'}, metadata={'status': 'partial'})
            assert full.relative_path == f'wiki/{SLUG}/{label}/{BOOK}'
            assert partial.relative_path == f'wiki/{SLUG}/partial/{label}/{BOOK}'
            with space.export_zip(f'wiki/{SLUG}/{label}') as archive, ZipFile(archive.path) as files:
                assert files.namelist() == [BOOK] and files.read(BOOK) == b'new' + str(index).encode()
        with pytest.raises(ValueError, match='reserved'):
            space.publish_product(PRODUCT, 'selection', {BOOK: b'taken'})
        assert not space.migrate_layout()
