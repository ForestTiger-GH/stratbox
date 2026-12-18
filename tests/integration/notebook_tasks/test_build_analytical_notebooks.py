"""The analytical notebook ZIP is a stable, executable client of the installed SDK."""

from contextlib import closing
import csv
from hashlib import sha256
from importlib.metadata import distribution
import json
from pathlib import Path
from shutil import copytree
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import nbformat
import pytest
from openpyxl import load_workbook

from scripts.build_analytical_notebooks import DEFAULT_PARALLELISM, REGIONAL_FILENAME, TASKS, build


REVISION = 'a' * 40
CLIENTS = {
    'frank_rg': 'Stratbox_Frank_RG_Colab.ipynb',
    'cbr_originals': 'Stratbox_CBR_File_Archiver_Colab.ipynb',
    'escrow_history': 'Stratbox_CBR_Escrow_Colab.ipynb',
    'industry_apk': 'Stratbox_CBR_Industries_APK_Regions_Colab.ipynb',
    'kep2': 'Stratbox_Rosstat_KEP_Indices_Colab.ipynb',
    'dbf_csv': 'Stratbox_CBR_DBF_to_CSV_Colab.ipynb',
    'banking_forms': 'Stratbox_CBR_Forms_Semantics_Colab.ipynb',
}
_FRANK_SELECTED = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-06-01.xlsx'
_FRANK_OLDER = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-05-01.xlsx'
_RECORD_KEY = ('run_id', 'scope_id', 'rule_id', 'phase', 'basis_identity', 'expectation_identity')


def test_build_produces_seven_task_clients_and_regional_client(tmp_path):
    first, second = tmp_path / 'first.zip', tmp_path / 'second.zip'
    build(tmp_path / 'first', revision=REVISION, archive=first)
    build(tmp_path / 'second', revision=REVISION, archive=second)
    assert sha256(first.read_bytes()).digest() == sha256(second.read_bytes()).digest()
    assert {task: values[0] for task, values in TASKS.items()} == CLIENTS
    names = {*CLIENTS.values(), REGIONAL_FILENAME}
    with ZipFile(first) as bundle:
        assert bundle.testzip() is None
        assert bundle.namelist() == sorted({'README.md', *names})
        assert all(entry.date_time == (1980, 1, 1, 0, 0, 0) and entry.external_attr >> 16 == 0o644
                   for entry in bundle.infolist())
        readme = bundle.read('README.md').decode('utf-8')
        assert all(name in readme for name in names)
        assert all(mode in readme for mode in ('update', 'rebuild', 'refresh', 'offline'))
        for task, (name, _, _, rar, _, _) in TASKS.items():
            value = nbformat.reads(bundle.read(name).decode(), as_version=4)
            nbformat.validate(value)
            assert (value.nbformat, value.nbformat_minor) == (4, 5)
            expected_parallelism = 12 if task == 'cbr_originals' else 4
            assert DEFAULT_PARALLELISM == 4
            assert value.metadata.stratbox == {
                'task': task, 'revision': REVISION, 'default_parallelism': expected_parallelism,
            }
            cells = [cell for cell in value.cells if cell.cell_type == 'code']
            assert [cell.id for cell in cells] == [f'{task}-{index:02}' for index in (3, 5, 7, 9, 11)]
            assert value.cells[7].source.strip() == '## 4. Run or reopen'
            assert all(cell.execution_count is None and not cell.outputs for cell in cells)
            for cell in cells:
                assert str(tmp_path) not in cell.source
                compile(cell.source, cell.id, 'exec')
            settings = {}
            exec(cells[0].source, settings)
            assert (settings['TASK'], settings['REVISION'], settings['MAX_PARALLEL']) == (
                task, REVISION, expected_parallelism)
            assert settings['PREFLIGHT_ONLY'] is settings['DISCOVER'] is False
            assert settings['REUSE'] == 'missing' and settings['NETWORK'] == 'cbr'
            assert 0 < settings['FILE_PREVIEW_LIMIT'] < 20
            assert ('verify_compressed_support' in cells[1].source) == rar
            assert REVISION in cells[1].source
            assert not {'zip_output', 'max_archive_gib'} & settings['OPTIONS'].keys()
            assert 'DATA_ROOT' in settings and not {'WORK_DIR', 'OUTPUT_DIR'} & settings.keys()
            assert not {'input_dir', 'source', 'index', 'original_inputs', 'originals_dir'} & settings['OPTIONS'].keys()
            assert settings['DOWNLOAD_ZIP'] is False
            if task == 'dbf_csv':
                assert settings['OPTIONS']['strict'] is True
                assert settings['OPTIONS']['allow_partial'] is True
            assert settings['ORIGINAL_NAMING'] == 'original'
            assert settings['ORIGINAL_PREFIX'] is None
            assert 'original_naming=ORIGINAL_NAMING' in cells[2].source
            assert 'original_prefix=ORIGINAL_PREFIX' in cells[2].source
            assert 'DataSpace.open(DATA_ROOT' in cells[2].source
            assert 'workspace.export_zip' in cells[4].source
            assert 'display_analytical_progress' in cells[2].source
            assert all(f'workspace.{method}' in cells[3].source for method in ('submit', 'run', 'open_result'))


def test_build_rejects_mutable_revision(tmp_path):
    with pytest.raises(ValueError, match='40-character'):
        build(tmp_path, revision='main')
    assert not list(tmp_path.iterdir())


def test_regional_client_import_build_and_replay(tmp_path, monkeypatch):
    from stratbox.sdk import DataSpace

    paths = build(tmp_path, revision=REVISION)
    notebook = nbformat.read(next(p for p in paths if p.name == REGIONAL_FILENAME), as_version=4)
    nbformat.validate(notebook)
    assert notebook.metadata.stratbox.task == 'regional_mart'
    assert notebook.metadata.stratbox.revision == REVISION
    code = [cell for cell in notebook.cells if cell.cell_type == 'code']
    assert all(not cell.outputs and cell.execution_count is None for cell in code)
    settings, install, ingest, run, replay = [cell.source for cell in code]
    assert REVISION in install
    env = {}
    exec(settings, env)
    assert env['NETWORK'] == 'cbr' and env['ARCHIVE_FOLDER'] is None
    root = tmp_path / 'data'
    env.update(INSTALL_FROM_GIT=False, IN_COLAB=False, DATA_ROOT=root)
    exec(install, env)
    events = []

    def capture(space, task, **options):
        if not isinstance(task, str):
            assert not options
            task, options = task.task, task.arguments
        events.append((task, space.mode, space.network, options))
        return SimpleNamespace(outcome='partial', run_id='fixture', manifest_path=root / 'manifest.json',
                               manifest={'warnings': ['partial']},
                               snapshot_id='snapshot', downloads=lambda: ('M.xlsx', 'Q.xlsx', 'Y.xlsx'))

    monkeypatch.setattr(DataSpace, 'run', capture)
    exec(ingest, env)
    assert not events and not (root / 'originals').exists()
    env['ARCHIVE_FOLDER'] = tmp_path / 'history'
    env['ARCHIVE_FOLDER'].mkdir()
    (env['ARCHIVE_FOLDER'] / '2024-03-10_SME-REG.csv').write_text(
        'region_code,region_name,total\n77,Moscow,250\n', encoding='utf-8')
    env['PREFLIGHT_ONLY'] = True
    exec(ingest, env)
    exec(run, env)
    exec(replay, env)
    assert not events and 'imported' not in env and env['result'] is None
    env['PREFLIGHT_ONLY'] = False
    exec(ingest, env)
    assert 'imported' not in env
    assert any(item.target == 'fns.sme' and item.issue == '2024-03-10'
               and item.action == 'admit' for item in env['preflight'].items)
    assert not (root / 'records').exists()
    exec(run, env)
    exec(replay, env)
    assert env['books'] == ('M.xlsx', 'Q.xlsx', 'Y.xlsx')
    assert events == [('regional_mart', 'update', 'cbr',
                       {'profile': 'ru-macro', 'prepare': 'missing', 'allow_partial': True,
                        'archive_folder': str(env['ARCHIVE_FOLDER'])})]
    env['REPLAY'] = True
    exec(replay, env)
    assert events[-1] == ('regional_mart', 'offline', 'offline',
                          {'profile': 'ru-macro', 'snapshot_id': 'snapshot', 'allow_partial': True})


def test_compressed_rar_probe_reports_absent_extractor(monkeypatch):
    import rarfile

    from stratbox.core.formats.archives.members import ArchiveError, RarArchiveReader

    def no_extractor(*args, **kwargs):
        raise rarfile.RarCannotExec('controlled absence')

    monkeypatch.setattr(rarfile, 'tool_setup', no_extractor)
    with pytest.raises(ArchiveError) as error:
        RarArchiveReader().verify_compressed_support()
    assert error.value.code == 'archive.rar_extractor_unavailable'


def _scenario(task, inputs):
    from stratbox.sdk import StrategyBox

    providers = {}
    if task == 'frank_rg':
        from stratbox.domains.frank_rg.methods.publications.recognition import recognize
        from tests.integration.notebook_tasks.test_frank_directory import book

        (inputs / _FRANK_SELECTED).write_bytes(book('Latest supplied report workbook.'))
        (inputs / _FRANK_OLDER).write_bytes(book('Earlier supplied report workbook.'))
        options = {'input_dir': inputs, 'expected_families': (recognize(_FRANK_SELECTED)[0].source_id,),
                   'cleanup_mode': 'archive_only'}
    elif task == 'cbr_originals':
        from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
        from tests.integration.notebook_tasks.test_originals import workbook_bytes

        source_id = 'cbr.funding.dep_corp'
        with StrategyBox() as box:
            url = box.sources.source(source_id).publication.locator
        providers['http'] = ResourceHTTP({url: (workbook_bytes('Original publisher workbook'),
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})
        options = {'source_ids': (source_id,)}
    elif task == 'escrow_history':
        from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication

        original = inputs / '01062026.xlsx'
        original.write_bytes(_ten_measure_publication())
        options = {'issues': ('2026-06-01',), 'original_inputs': {'2026-06-01': original}}
    elif task == 'industry_apk':
        from tests.integration.notebook_tasks.test_industry import originals

        supplied = originals()
        debt = next(item for item in supplied if item.family == 'debt')
        issuance = next(item for item in supplied if item.family == 'issuance' and item.issue_id != debt.issue_id)
        options = {'issues': {}, 'original_inputs': {}, 'include_metadata': True}
        for item in (debt, issuance):
            path = inputs / item.source_name
            path.write_bytes(item.material.data)
            options['issues'][item.family] = (item.issue_id,)
            options['original_inputs'][item.family] = {item.issue_id: path}
    elif task == 'kep2':
        from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes

        original = inputs / '2025-01.xlsx'
        original.write_bytes(synthetic_kep2_bytes())
        options = {'source': original, 'include_csv': True}
    elif task == 'dbf_csv':
        from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes

        (inputs / '101-20260401.dbf').write_bytes(dbf_bytes(b'0001.20'))
        options = {'originals_dir': inputs, 'dates_override': ('2026-04-01',), 'form_codes': ('101',)}
    elif task == 'banking_forms':
        from tests.unit.macrobanks.cbr_forms.support import character_dbf

        (inputs / '135-20261101.dbf').write_bytes(character_dbf(
            ('REGN', 'C1_3', 'C2_3'), (('1000', 'H1.0', '90'), ('2000', 'H1.0', '10'))))
        options = {'originals_dir': inputs, 'form_codes': ('135',),
                   'subjects_by_form': {'135': (('cbr.bank.registration', '2000', 'Selected bank'),)},
                   'date_from': '2026-11-01', 'date_to': '2026-11-01'}
    else:
        raise AssertionError(f'No qualification scenario for {task}.')
    return options, providers


def _inspect_product(path):
    if path.suffix == '.xlsx':
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            assert workbook.sheetnames
        finally:
            workbook.close()
    else:
        assert path.stat().st_size


def _open_notebook(tmp_path, task, options, providers, installed_dist):
    archive_path = tmp_path / 'notebooks.zip'
    build(tmp_path / 'notebooks', revision=REVISION, archive=archive_path)
    with ZipFile(archive_path) as bundle:
        notebook = json.loads(bundle.read(CLIENTS[task]))
    settings, _, workspace, execute, results = (''.join(cell['source'])
        for cell in notebook['cells'] if cell['cell_type'] == 'code')
    namespace = {}
    exec(settings, namespace)
    namespace.update(DATA_ROOT=tmp_path / 'data',
        MAX_PARALLEL=1 if task == 'industry_apk' else 2,
        RUN_MODE='update' if providers else 'offline', IN_COLAB=False, AUTO_DOWNLOAD=False,
        INSTALL_VERIFIED=True, INSTALLATION={}, installed_dist=installed_dist, release_record=None,
        current_provenance=lambda: {})
    # Local fixture locations are only used by this test to simulate manual
    # delivery. Neither runtime entrance receives a path option.
    namespace['OPTIONS'].update({key: value for key, value in options.items()
        if key not in ('input_dir', 'source', 'original_inputs', 'originals_dir', 'index')})
    exec(workspace, namespace)
    namespace['workspace'].providers.update(providers)
    return namespace, workspace, execute, results


def _notebook(tmp_path, task, options, providers, installed_dist=None):
    namespace, workspace, execute, results = _open_notebook(
        tmp_path, task, options, providers, installed_dist or distribution('stratbox'))
    space = namespace['workspace']
    if task == 'frank_rg':
        inbox = space.incoming(options['expected_families'][0])
        for item in options['input_dir'].iterdir():
            (inbox / item.name).write_bytes(item.read_bytes())
    elif task in ('dbf_csv', 'banking_forms'):
        inbox = space.incoming('cbr.reporting_forms.f101')
        for item in options['originals_dir'].iterdir():
            (inbox / item.name).write_bytes(item.read_bytes())
    elif task == 'kep2':
        original = options['source']
        (space.incoming('rosstat.short_term_indicators') / original.name).write_bytes(original.read_bytes())
        namespace['OPTIONS']['issue'] = original.stem
    elif task in ('escrow_history', 'industry_apk'):
        from stratbox.sdk.analytical.history.naming import SOURCES
        from stratbox.sdk.analytical.history.naming import SOURCE
        families = ({SOURCE: options['original_inputs']} if task == 'escrow_history' else
                    {SOURCES[family]: items for family, items in options['original_inputs'].items()})
        for target, issues in families.items():
            for issue, item in issues.items():
                if isinstance(item, Path):
                    name, data = item.name, item.read_bytes()
                else:
                    name = ''.join(reversed(issue.split('-'))) + '.xlsx'
                    data = item.data
                (space.incoming(target) / name).write_bytes(data)
    return namespace, workspace, execute, results


@pytest.fixture
def checkout_dist():
    """Run generated clients against the checkout without a network or wheel install."""
    import stratbox

    root = Path(stratbox.__file__).resolve().parents[1]
    return SimpleNamespace(version=stratbox.__version__, locate_file=root.joinpath)


@pytest.mark.parametrize('task', sorted(TASKS.keys() - {'kep2'}))
def test_workspace_preview_does_not_create_source_folders(tmp_path, checkout_dist, task):
    namespace, *_ = _open_notebook(tmp_path, task, {}, {}, checkout_dist)
    with closing(namespace['workspace']):
        assert not (namespace['DATA_ROOT'] / 'originals').exists()


def _assert_only_branch(root, leaf):
    ancestors = {path for path in leaf.parents if root in path.parents}
    assert set(root.rglob('*')) == ancestors | {leaf}


def test_workspace_prepares_only_the_selected_frank_collection(tmp_path, checkout_dist):
    target = 'frg.express.passives'
    namespace, *_ = _open_notebook(tmp_path, 'frank_rg', {'expected_families': (target,)}, {}, checkout_dist)
    with closing(namespace['workspace']) as space:
        folder = space.incoming(target, create=False)
        assert folder.is_dir()
        _assert_only_branch(space.root / 'originals', folder)


@pytest.mark.parametrize('naming,expected', [('original', 'KEP2.xlsx'), ('month', '2025-01.xlsx')])
def test_kep_workspace_renaming_is_opt_in(tmp_path, checkout_dist, naming, expected):
    from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes

    namespace, workspace, *_ = _open_notebook(tmp_path, 'kep2', {'issue': '2025-01'}, {}, checkout_dist)
    if naming != 'original':
        namespace['ORIGINAL_NAMING'] = naming
        exec(workspace, namespace)
    with closing(namespace['workspace']) as space:
        target = 'rosstat.short_term_indicators'
        folder = space.incoming(target, create=False)
        _assert_only_branch(space.root / 'originals', folder)
        body = synthetic_kep2_bytes()
        (folder / 'KEP2.xlsx').write_bytes(body)
        ref, = space.admit(target, issue=namespace['OPTIONS']['issue'])
        assert space.store.path(ref) == folder / expected
        assert (folder / expected).read_bytes() == body


def test_escrow_publishes_one_dated_record_per_issue_and_exports_the_year(tmp_path, checkout_dist):
    from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication

    issue = '2022-07-01'
    namespace, workspace, execute, results = _open_notebook(
        tmp_path, 'escrow_history', {'issues': (issue,)}, {}, checkout_dist)
    root = namespace['DATA_ROOT']
    relative = 'russia/authorities/cbr/project-finance'
    year = root / 'records' / relative / '2022'
    target = year / f'{issue}.csv'
    original = root / 'originals' / relative
    upload = original / '01072022.xlsx'
    published = original / 'loans-2022-07.xlsx'
    body = _ten_measure_publication()
    try:
        namespace.update(SHOW_PROGRESS=False, ORIGINAL_NAMING='prefix-month', ORIGINAL_PREFIX='loans')
        exec(workspace, namespace)
        assert not (root / 'records').exists()
        original.mkdir(parents=True)
        upload.write_bytes(body)
        exec(execute, namespace)
        exec(results, namespace)
        result = namespace['result']
        assert result.outcome == 'succeeded', result.manifest.get('failure')
        assert result.files(role='records') == (target,)
        assert target in namespace['files'] and target in namespace['verified_files'].values()
        record = result.table('observations')
        assert target.read_bytes() == namespace['workspace'].read(record)
        assert record.metadata['source_name'] == upload.name
        assert result.original_ref.metadata['filename'] == upload.name
        assert result.files(role='originals') == (published,)
        assert set(original.iterdir()) == {upload, published}
        assert published.read_bytes() == upload.read_bytes() == body
        _assert_only_branch(root / 'records', target)

        # A second offline calculation must recognize both the upload and its dated copy.
        exec(execute, namespace)
        repeated = namespace['result']
        assert repeated.outcome == 'succeeded', repeated.manifest.get('failure')
        assert repeated.original_refs == result.original_refs
        assert repeated.records_refs == result.records_refs
        assert namespace['workspace'].inventory('cbr.project_finance.escrow', role='records') == (record,)

        # Use the visible year directory as a ZIP selection after reopening the exact run.
        namespace.update(OPEN_RUN_ID=result.run_id, DOWNLOAD_ZIP=True,
                         ZIP_FOLDER=year.relative_to(root).as_posix())
        exec(workspace, namespace)
        exec(execute, namespace)
        exec(results, namespace)
        assert namespace['result'].files(role='records') == (target,)
        with ZipFile(namespace['download'].path) as bundle:
            assert bundle.namelist() == [target.name]
            assert bundle.read(target.name) == target.read_bytes()
        _assert_only_branch(root / 'records', target)
    finally:
        if 'download_session' in namespace:
            namespace['download_session'].close()
        namespace['workspace'].close()


def test_archiver_saves_and_exports_one_publisher_file_directly(tmp_path, checkout_dist):
    from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
    from tests.integration.notebook_tasks.test_originals import workbook_bytes

    source_id = 'cbr.household_lending.mortgage_full'
    url = 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_02_Mortgage.xlsx'
    body = workbook_bytes('Original publisher workbook')
    http = ResourceHTTP({url: (body, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})
    namespace, workspace, execute, results = _open_notebook(
        tmp_path, 'cbr_originals', {'source_ids': (source_id,)}, {'http': http}, checkout_dist)
    root = namespace['DATA_ROOT']
    originals = root / 'originals'
    folder = originals / 'russia/authorities/cbr/household-lending'
    target = folder / '02_02_Mortgage.xlsx'
    member = target.relative_to(root).as_posix()
    try:
        assert not originals.exists()
        namespace.update(SHOW_PROGRESS=False)
        exec(execute, namespace)
        exec(results, namespace)
        result = namespace['result']
        assert result.outcome == 'succeeded', result.manifest
        assert namespace['downloads'] == (target,)
        assert namespace['main_products'][0]['path'] == target
        assert target.read_bytes() == body
        _assert_only_branch(originals, target)

        namespace.update(DOWNLOAD_ZIP=True, ZIP_FOLDER=folder.relative_to(root).as_posix(),
                         ZIP_MEMBER_IDS=[member])
        exec(results, namespace)
        with ZipFile(namespace['download'].path) as bundle:
            assert bundle.namelist() == [target.name]
            assert bundle.read(target.name) == body

        namespace.update(OPEN_RUN_ID=result.run_id, DOWNLOAD_ZIP=False)
        exec(workspace, namespace)
        exec(execute, namespace)
        exec(results, namespace)
        assert namespace['downloads'] == (target,)
        assert http.requests == [url]

        # A saved run must keep its own bytes even after another delivery under the same name.
        replacement = workbook_bytes('Updated publisher workbook')
        namespace['workspace'].capture(source_id, '', replacement, filename=target.name)
        exec(results, namespace)
        previous, = namespace['downloads']
        assert previous.name == target.name and previous.read_bytes() == body
        assert namespace['main_products'][0]['path'] == previous
        assert target.read_bytes() == replacement
        _assert_only_branch(originals, target)
    finally:
        if 'download_session' in namespace:
            namespace['download_session'].close()
        namespace['workspace'].close()


def _group_evidence(result, group):
    fulfillment = result.manifest['coverage']['fulfillment']
    identity = tuple(fulfillment['inventory_links'][group])
    record, = (record for record in fulfillment['records']
               if tuple(record[key] for key in _RECORD_KEY) == identity)
    return record


def _inspect_industry(result, paths, issues):
    reports = result.manifest['metrics']['series']
    assert {family: report['requested_issues'] for family, report in reports.items()} == {
        family: list(dates) for family, dates in issues.items()}
    assert all(result.manifest['coverage']['groups'][f'{family}_publications']['processed'] == 1
               for family in issues)
    books = {path.name: path for path in paths if path.suffix == '.xlsx'}
    values = {}
    for family, report in reports.items():
        assert set(report['products']) == {'apk', 'total'}
        assert {metric: product['origin'] for metric, product in report['products'].items()} == {
            'apk': 'derived', 'total': 'published'}
        for metric, product in report['products'].items():
            with closing(load_workbook(books[product['name']], data_only=True)) as book:
                assert book['Metadata']['B1'].value == 'latest'
                value = book['итого']['B4'].value
                assert isinstance(value, (int, float))
                values[family, metric] = value
    assert len(books) == 4
    assert values['issuance', 'apk'] == 174 and values['issuance', 'total'] == 3000
    assert values['debt', 'apk'] != values['debt', 'total']


def _inspect_dbf(result, paths, originals):
    metrics = result.manifest['metrics']
    assert metrics['selection_scope'] == 'requested_pairs'
    assert metrics['inventory_closed'] and metrics['complete']
    assert metrics['selected_publications'] == 1 and not metrics['missing_pairs']
    assert metrics['processed_publications'] == 1
    assert metrics['selected_dbf_members'] == 1
    assert all('readables' in path.parts for path in paths)
    csv_path, = (path for path in paths if path.suffix == '.csv')
    evidence, = (path for path in paths if path.suffix == '.json')
    assert evidence.name == csv_path.name + '.preservation.json'
    rows = list(csv.reader(csv_path.read_text('utf-8-sig').splitlines()))
    assert rows == [['CODE', 'VALUE'], ['001', '0001.20'], ['002', '0002.30']]
    preservation = json.loads(evidence.read_text('utf-8'))
    assert [field['name'] for field in preservation['fields']] == ['CODE', 'VALUE']
    assert preservation['source']['sha256'] == sha256(originals['101-20260401.dbf']).hexdigest()


def _inspect_kep2(result, paths):
    outputs = {path.suffix: path for path in paths}
    assert outputs.keys() == {'.xlsx', '.csv'}
    assert result.manifest['coverage']['groups']['source_indicators']['processed'] == 11
    with closing(load_workbook(outputs['.xlsx'], read_only=True, data_only=True)) as book:
        assert book.sheetnames == ['Росстат', 'Evidence', 'Metadata']
        book_sheet = book['Росстат']
        labels = tuple(row[1] for row in book_sheet.iter_rows(min_row=5, values_only=True) if row[0] is not None)
        assert labels == ('Абсолютные значения',) * 11 + ('% г/г',) * 11 + ('% к предыдущему периоду',) * 11
        assert book_sheet['C4'].value == '2024-02-01' and book_sheet['C5'].value == 110.2
        assert len(list(book['Evidence'].values)) > 1
        assert dict(book['Metadata'].values)['issue_id'] == '2025-01'
    with outputs['.csv'].open(encoding='utf-8-sig', newline='') as stream:
        rows = tuple(csv.DictReader(stream))
    assert {row['frequency'] for row in rows} == {'monthly'}
    assert len({row['indicator_id'] for row in rows}) == 11
    assert next(row['value'] for row in rows if (row['indicator_id'], row['measure'], row['display_date'])
                == ('investment', 'absolute', '2024-02-01')) == '110.2'


def _inspect_route(task, result, paths, originals, options, providers):
    if task == 'kep2':
        _inspect_kep2(result, paths)
        return
    if task == 'industry_apk':
        _inspect_industry(result, paths, options['issues'])
        return
    if task == 'dbf_csv':
        _inspect_dbf(result, result.files(role='readables'), originals)
        return
    path, = (item for item in paths if item.suffix == '.xlsx')
    if task == 'banking_forms':
        report = result.manifest['metrics']['forms']
        assert set(report) == {'135'}
        assert set(report['135']['issues']) == {'2026-11-01'}
        with closing(load_workbook(path, read_only=True, data_only=True)) as book:
            cells = {cell for sheet in book for row in sheet.values for cell in row}
            assert {'Selected bank', 10} <= cells
            assert 90 not in cells
    elif task == 'escrow_history':
        with closing(load_workbook(path, data_only=True)) as book:
            assert len(book.sheetnames) == 10 and book['КДКД']['B5'].value == 12.25
        assert _group_evidence(result, 'publications')['coverage']['counts']['satisfied'] == 1
    elif task == 'cbr_originals':
        (body, _), = providers['http'].resources.values()
        assert path == result.store.root / 'originals/russia/authorities/cbr/funding/02_05_Dep_corp.xlsx'
        assert path.read_bytes() == body
    elif task == 'frank_rg':
        assert 'originals' in path.parts and path.read_bytes() == originals[_FRANK_SELECTED]
        assert result.manifest['metrics']['planned_actions'] == 0
        supplied = options['input_dir']
        assert {file.name: file.read_bytes() for file in supplied.iterdir()} == originals


def _restore_snapshot(tmp_path, roots):
    snapshot = tmp_path / 'snapshot'
    for root in roots:
        copytree(root, snapshot / root.name)
    for root in roots:
        root.rename(tmp_path / (root.name + '-before-restore'))
        copytree(snapshot / root.name, root)


def test_generated_dbf_client_uses_exact_pairs_and_reuses_the_conversion(tmp_path, checkout_dist):
    smoke_generated_notebook(tmp_path, 'dbf_csv', installed_dist=checkout_dist)


def smoke_generated_notebook(tmp_path, task, *, installed_dist=None):
    """Run installed clients by default and allow checkout fixtures for focused regressions."""
    inputs = tmp_path / 'inputs'
    inputs.mkdir()
    options, providers = _scenario(task, inputs)
    originals = {path.name: path.read_bytes() for path in inputs.iterdir()}
    namespace, workspace, execute, results = _notebook(tmp_path, task, options, providers, installed_dist)

    outputs = []
    for run_index, show_progress in enumerate((True, False)):
        namespace['SHOW_PROGRESS'] = show_progress
        exec(execute, namespace)
        exec(results, namespace)
        result = namespace['result']
        outputs.append(result.manifest_path.parent)
        assert result.outcome == 'succeeded', result.manifest
        assert result.manifest['outcome']['coverage'] == 'complete', result.manifest
        assert json.loads(result.manifest_path.read_text('utf-8')) == result.manifest
        paths = result.downloads()
        assert paths and all(path.is_relative_to(namespace['DATA_ROOT']) for path in paths)
        assert not any(path.suffix == '.zip' for path in paths)
        if task == 'escrow_history':
            source, = namespace['workspace'].inventory('cbr.project_finance.escrow', issue='2026-06-01')
            assert namespace['workspace'].read(source) == originals['01062026.xlsx']
            base = 'russia/authorities/cbr/project-finance'
            assert source.relative_path == f'originals/{base}/01062026.xlsx'
            record, = result.records_refs
            assert record.relative_path == f'records/{base}/2026/2026-06-01.csv'
            _assert_only_branch(namespace['DATA_ROOT'] / 'records', namespace['DATA_ROOT'] / record.relative_path)
        if task == 'frank_rg':
            inbox = namespace['workspace'].incoming(options['expected_families'][0])
            assert {file.name: file.read_bytes() for file in inbox.iterdir() if file.is_file()} == originals
        for path in paths:
            _inspect_product(path)
        _inspect_route(task, result, paths, originals, options, providers)
        if task == 'dbf_csv':
            assert result.manifest['metrics']['reused_publications'] == run_index
        if show_progress:
            assert namespace['task_handle'].done()
            assert namespace['task_handle'].result() is result
    assert outputs[0] != outputs[1]

    run_id = result.manifest['task']['run_id']
    runs = result.manifest_path.parent.parent
    run_directories = set(runs.iterdir())
    published = namespace['workspace'].store.list()
    available_before, downloads_before = result.presentation()
    digests = {path: sha256(path.read_bytes()).digest() for path in available_before}
    if task == 'kep2':
        namespace['workspace'].close()
        _restore_snapshot(tmp_path, (namespace['DATA_ROOT'],))
        inputs.rename(tmp_path / 'inputs-away')
    initial_workspace = namespace['workspace']
    namespace.update(OPEN_RUN_ID=run_id, OPTIONS={'not_a_task_parameter': object()})
    exec(workspace, namespace)
    assert namespace['workspace'] is not initial_workspace
    new_workspace = namespace['workspace']
    with (patch.object(new_workspace, 'run', side_effect=AssertionError('Reopen started a run.')),
          patch.object(new_workspace, 'submit', side_effect=AssertionError('Reopen submitted a run.'))):
        exec(execute, namespace)
        exec(results, namespace)
        reopened = namespace['result']
        assert reopened.manifest['task']['run_id'] == run_id
        available, downloads = reopened.presentation()
        assert set(available) == set(available_before)
        assert set(downloads) == set(downloads_before)
        assert {path: sha256(path.read_bytes()).digest() for path in available} == digests
        if task == 'escrow_history':
            assert _group_evidence(reopened, 'publications') == _group_evidence(result, 'publications')
        if task == 'kep2':
            for invalid, error in (('../invalid', ValueError), ('20000101T000000Z-000000000000', FileNotFoundError)):
                namespace.update(OPEN_RUN_ID=invalid, result=reopened)
                with pytest.raises(error):
                    exec(execute, namespace)
                assert namespace['result'] is None
    assert set(runs.iterdir()) == run_directories
    assert new_workspace.store.list() == published
    new_workspace.close()
    if task == 'escrow_history':
        _check_escrow_gap(tmp_path / 'gap')


def _check_escrow_gap(tmp_path):
    from stratbox.sdk.analytical.history.naming import SOURCE
    from stratbox.shared.data.materials.carriers import Material
    from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication

    issues = ('2026-05-01', '2026-06-01', '2026-07-01')
    raw = _ten_measure_publication()
    options = {
        'issues': issues,
        'original_inputs': {issue: Material(raw, source_id=SOURCE, metadata={'issue_id': issue})
                            for issue in (issues[0], issues[-1])},
        'output_format': 'xlsx',
    }
    namespace, workspace, execute, results = _notebook(tmp_path, 'escrow_history', options, {})
    namespace['SHOW_PROGRESS'] = False
    namespace['OPTIONS']['allow_partial'] = False
    exec(execute, namespace)
    strict = namespace['result']
    assert strict.manifest['outcome'] == {'execution': 'failed', 'coverage': 'partial'}
    assert not strict.presentation()[1]
    namespace['OPTIONS']['allow_partial'] = True
    exec(execute, namespace)
    partial = namespace['result']
    assert partial.manifest['outcome'] == {'execution': 'partial', 'coverage': 'partial'}
    partial_presentation = partial.presentation()
    assert len(partial_presentation[1]) == 1
    evidence = _group_evidence(partial, 'publications')['coverage']
    assert evidence == _group_evidence(strict, 'publications')['coverage']
    assert evidence['counts']['satisfied'] == 2 and evidence['counts']['missing'] == 1
    assert evidence['missing_examples'][0]['coordinate'] == [['identity', issues[1]]]
    namespace['OPEN_RUN_ID'] = partial.manifest['task']['run_id']
    exec(workspace, namespace)
    exec(execute, namespace)
    exec(results, namespace)
    reopened = namespace['result']
    assert reopened.manifest['outcome'] == partial.manifest['outcome']
    assert reopened.presentation() == partial_presentation
    assert _group_evidence(reopened, 'publications')['coverage'] == evidence
    namespace['workspace'].close()


def test_preview_releases_shared_root_even_on_failure(tmp_path, checkout_dist):
    from stratbox.sdk import DataSpace
    namespace, workspace, execute, _ = _open_notebook(tmp_path, 'escrow_history', {}, {}, checkout_dist)
    namespace['PREFLIGHT_ONLY'] = True
    with pytest.raises(BlockingIOError, match='workspace.close'):
        DataSpace.open(namespace['DATA_ROOT'], mode='offline')
    with patch.object(namespace['workspace'], 'preflight', side_effect=ValueError('preview failed')):
        with pytest.raises(ValueError, match='preview failed'):
            exec(execute, namespace)
    assert not namespace['WORKSPACE_READY']
    exec(workspace, namespace)
    exec(execute, namespace)
    assert not namespace['WORKSPACE_READY']
    with DataSpace.open(namespace['DATA_ROOT'], mode='offline') as other:
        assert other.root == namespace['DATA_ROOT']


def test_release_packaging_regenerates_every_pin_from_checked_source(tmp_path):
    from scripts.package_analytical_release import package
    wheel = tmp_path / 'fixture.whl'
    wheel.write_bytes(b'checked payload')
    record = dict(filename=wheel.name, build_identity='abc', source_revision=REVISION,
                  sha256=sha256(wheel.read_bytes()).hexdigest())
    report = dict(result='passed', source_unchanged=True, source_commit=REVISION,
                  source_build_identity='abc', release_wheel=record)
    target = tmp_path / 'release.zip'
    assert package(report, wheel, target) == sha256(target.read_bytes()).hexdigest()
    with ZipFile(target) as bundle:
        assert json.loads(bundle.read('local/release.json')) == record
        assert bundle.read('local/fixture.whl') == wheel.read_bytes()
        books = [name for name in bundle.namelist() if name.endswith('.ipynb')]
        assert len(books) == 8
        assert all(json.loads(bundle.read(name))['metadata']['stratbox']['revision'] == REVISION for name in books)
    with pytest.raises(ValueError, match='qualified release report'):
        package(dict(report, source_commit='f' * 40), wheel, target)
    wheel.write_bytes(b'changed')
    with pytest.raises(ValueError, match='Wheel bytes'):
        package(report, wheel, target)
