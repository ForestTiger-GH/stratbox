"""The analytical notebook ZIP is a stable, executable client of the installed SDK."""

from contextlib import closing
import csv
from hashlib import sha256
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


@pytest.fixture(autouse=True)
def source_checkout(monkeypatch):
    monkeypatch.setenv("STRATBOX_DEVELOPMENT", "1")


def test_build_produces_seven_task_clients_and_regional_client(tmp_path):
    first, second = tmp_path / 'first.zip', tmp_path / 'second.zip'
    build(tmp_path / 'first', revision=REVISION, archive=first)
    build(tmp_path / 'second', revision=REVISION, archive=second)
    assert sha256(first.read_bytes()).digest() == sha256(second.read_bytes()).digest()
    assert {task: values[0] for task, values in TASKS.items()} == CLIENTS
    names = {*CLIENTS.values(), REGIONAL_FILENAME}
    with ZipFile(first) as bundle:
        assert bundle.testzip() is None
        assert bundle.namelist() == sorted('notebooks/' + name for name in names)
        assert all(entry.date_time == (1980, 1, 1, 0, 0, 0) and entry.external_attr >> 16 == 0o644
                   for entry in bundle.infolist())
        readme = (tmp_path / 'first/README.md').read_text(encoding='utf-8')
        assert all(name in readme for name in names)
        assert all(mode in readme for mode in ('update', 'rebuild', 'refresh', 'offline'))
        for task, (name, _, _, rar, _, _) in TASKS.items():
            value = nbformat.reads(bundle.read('notebooks/' + name).decode(), as_version=4)
            nbformat.validate(value)
            assert (value.nbformat, value.nbformat_minor) == (4, 5)
            expected_parallelism = 12 if task == 'cbr_originals' else 4
            assert DEFAULT_PARALLELISM == 4
            assert value.metadata.stratbox == {
                'task': task, 'revision': REVISION, 'default_parallelism': expected_parallelism,
            }
            cells = [cell for cell in value.cells if cell.cell_type == 'code']
            assert [cell.id for cell in cells] == [f'{task}-{index:02}' for index in (3, 5, 7, 9, 11, 13)]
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
            assert settings['MANUAL_INPUTS'] == {} and settings['RESUME_PUBLICATION'] is False
            assert not {'DATA_ROOT_RESOLVER', 'DATA_ROOT_OPTIONS'} & settings.keys()
            assert settings['REUSE'] == 'validate' and settings['NETWORK'] == 'cbr'
            assert 0 < settings['FILE_PREVIEW_LIMIT'] < 20
            assert all(token not in cell.source for cell in cells
                       for token in ("LOCAL_WHEEL", "release.json", "apt-get", "STRICT_INSTALL"))
            assert REVISION in cells[1].source
            assert cells[0].source.startswith("from os import environ")
            assert 'spec_from_file_location' in cells[1].source
            assert not any(token in cells[1].source for token in ('"pip"', '.whl', '.sbx'))
            assert '_git_sources' in cells[1].source and 'ls-remote' in cells[1].source
            assert not {'zip_output', 'max_archive_gib'} & settings['OPTIONS'].keys()
            assert 'DATA_ROOT' in settings and not {'WORK_DIR', 'OUTPUT_DIR'} & settings.keys()
            assert not {'input_dir', 'source', 'index', 'original_inputs', 'originals_dir'} & settings['OPTIONS'].keys()
            assert settings['DOWNLOAD_ZIP'] is False
            if task == 'dbf_csv':
                assert settings['OPTIONS']['strict'] is True
                assert settings['OPTIONS']['allow_partial'] is True
            assert settings['ORIGINAL_NAMING'] == 'original'
            assert settings['ORIGINAL_PREFIX'] is None
            assert "client.review" in cells[2].source
            assert "client.run_or_reopen" in cells[3].source
            assert "client.present" in cells[4].source
            assert "show_diagnostics()" in cells[5].source
            from scripts.build_analytical_notebooks import _READER
            assert _READER in cells[1].source
            exec(cells[5].source, {})


def test_trial_presets_are_bounded_and_reversible(tmp_path, monkeypatch):
    import sys

    from stratbox.sdk.analytical.catalog import normalize_task

    monkeypatch.delenv('STRATBOX_PREVIEW_ONLY', raising=False)
    monkeypatch.delenv('STRATBOX_HOST_POLICY', raising=False)
    expected = dict(CLIENTS, regional_mart=REGIONAL_FILENAME)
    trial = build(tmp_path / 'trial', revision=REVISION, trial=True)
    regular = build(tmp_path / 'regular', revision=REVISION)
    assert sorted(p.name for p in trial) == sorted(expected.values())
    normal = {p.name: nbformat.read(p, as_version=4).cells[2].source for p in regular}

    def settings(code, hosted):
        with monkeypatch.context() as environment:
            for name in ('google.colab', 'google.colab._kernel'):
                if hosted:
                    environment.setitem(sys.modules, name, SimpleNamespace())
                else:
                    environment.delitem(sys.modules, name, raising=False)
            state = {}
            exec(code, state)
            return state

    for path in trial:
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        task = notebook.metadata.stratbox.task
        assert path.name == expected[task]
        code = notebook.cells[2].source
        local = settings(code, False)
        assert local['PREFLIGHT_ONLY'] and not local['IN_COLAB']
        hosted = settings(code, True)
        assert hosted['IN_COLAB'] and not hosted['PREFLIGHT_ONLY']
        restore = settings(code.replace('QUICK_TEST = IN_COLAB', 'QUICK_TEST = False'), True)
        original = settings(normal[path.name], True)
        for key in ('OPTIONS', 'NETWORK_TARGETS', 'PROFILE'):
            assert restore.get(key) == local.get(key) == original.get(key)
        if task in ('frank_rg', 'kep2'):
            assert 'QUICK_TEST' not in hosted
            continue
        assert hosted['QUICK_TEST']
        if task == 'regional_mart':
            assert hosted['PROFILE'] == 'ru-core-escrow'
            assert hosted['NETWORK_TARGETS'] == ('cbr.funding.funds_org',)
            continue
        options = hosted['OPTIONS']
        normalize_task(task, dict(options))
        if task == 'cbr_originals':
            assert options['source_ids'] == ('cbr.funding.dep_corp',)
        elif task == 'escrow_history':
            assert len(options['issues']) == 1 and options['save_records']
        elif task == 'industry_apk':
            assert set(options['issues']) == set(options['series'])
            assert all(len(days) == 1 for days in options['issues'].values())
        elif task == 'banking_forms':
            assert options['form_codes'] == ('101',) and len(options['banks']) == 1
            assert options['date_from'] == options['date_to']
        elif task == 'dbf_csv':
            assert options['form_codes'] == ('101',) and len(options['dates_override']) == 1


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
    settings, install, ingest, run, replay, diagnostics = [cell.source for cell in code]
    assert REVISION in install
    assert "binding = _notebook_settings(environ, STARTUP)" in install
    env = {}
    exec(settings, env)
    assert env['NETWORK'] == 'cbr' and env['ARCHIVE_FOLDER'] is None
    assert env['MANUAL_INPUTS'] == {} and env['RESUME_PUBLICATION'] is False
    assert not {'DATA_ROOT_RESOLVER', 'DATA_ROOT_OPTIONS'} & env.keys()
    root = tmp_path / 'data'
    env.update(IN_COLAB=False, DATA_ROOT=root)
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
    assert any(item.target == 'fns.sme' and item.issue == '2024-03-10'
               and item.action == 'admit' for item in env['preflight'].items)
    assert not (root / 'records').exists()
    env['PREFLIGHT_ONLY'] = False
    env['REPLAY'] = True
    exec(ingest, env)
    exec(run, env)
    exec(replay, env)
    assert env['books'] == ('M.xlsx', 'Q.xlsx', 'Y.xlsx')
    assert events[:1] == [('regional_mart', 'update', 'cbr',
                       {'profile': 'ru-macro', 'prepare': 'missing', 'allow_partial': True,
                        'archive_folder': str(env['ARCHIVE_FOLDER'])})]
    exec(replay, env)
    assert len(events) == 2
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
        from tests.integration.notebook_tasks.test_analytical_archives import _PublicationHTTP
        from tests.integration.notebook_tasks.test_originals import workbook_bytes

        source_id = 'cbr.funding.dep_corp'
        with StrategyBox() as box:
            url = box.sources.source(source_id).publication.locator
        from stratbox.core.runtime import CapabilityRequirement, ProviderBinding

        http = _PublicationHTTP()
        providers['http'] = ProviderBinding('fixture', CapabilityRequirement('http'), 'ready', http,
                                            scope_id='workbook-publisher')
        http.resources[url] = (workbook_bytes('Original publisher workbook'),
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        options = {'source_ids': (source_id,)}
    elif task == 'escrow_history':
        from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication

        issues = ('2026-05-01', '2026-06-01')
        files = dict(zip(issues, (inputs / '01052026.xlsx', inputs / '01062026.xlsx')))
        for original in files.values():
            original.write_bytes(_ten_measure_publication())
        options = {'issues': issues, 'original_inputs': files}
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

        with ZipFile(inputs / '101-20260401.zip', 'w') as archive:
            archive.writestr('form.dbf', dbf_bytes(b'0001.20'))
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


def _client_cells(tmp_path, task, client):
    if client:
        raw = Path(client['path']).read_bytes()
        assert sha256(raw).hexdigest() == client['sha256']
    else:
        path = REGIONAL_FILENAME if task == 'regional_mart' else CLIENTS[task]
        build(tmp_path / 'notebooks', revision=REVISION)
        raw = (tmp_path / 'notebooks' / path).read_bytes()
    notebook = json.loads(raw)
    assert notebook['metadata']['stratbox']['task'] == task
    nbformat.validate(notebook)
    return tuple(''.join(cell['source']) for cell in notebook['cells'] if cell['cell_type'] == 'code')


def _open_notebook(tmp_path, task, options, providers, installed_dist, client=None):
    settings, install, workspace, execute, results, diagnostics = _client_cells(tmp_path, task, client)
    namespace = {}
    exec(settings, namespace)
    namespace.update(DATA_ROOT=tmp_path / 'data',
        MAX_PARALLEL=1 if task == 'industry_apk' else 2,
        RUN_MODE='update' if providers else 'offline', IN_COLAB=False, AUTO_DOWNLOAD=False,
        PROVIDERS=providers, KEEP_OPEN=True)
    # Local fixture locations are only used by this test to simulate manual
    # delivery. Neither runtime entrance receives a path option.
    namespace['OPTIONS'].update({key: value for key, value in options.items()
        if key not in ('input_dir', 'source', 'original_inputs', 'originals_dir', 'index')})
    exec(install, namespace)
    exec(workspace, namespace)
    assert namespace["INSTALL_VERIFIED"] and namespace["INSTALLATION"]["build_identity"]
    return namespace, workspace, execute, results


def _notebook(tmp_path, task, options, providers, installed_dist=None, client=None):
    namespace, workspace, execute, results = _open_notebook(
        tmp_path, task, options, providers, installed_dist, client)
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
        exec(workspace, namespace)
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
                         ZIP_MEMBER_IDS=[member], OPEN_RUN_ID=result.run_id)
        exec(workspace, namespace)
        exec(execute, namespace)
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
        exec(workspace, namespace)
        exec(execute, namespace)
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
    assert all('technical' in path.parts for path in paths)
    csv_path, = (path for path in paths if path.suffix == '.csv')
    evidence, = (path for path in paths if path.suffix == '.json')
    assert evidence.name == csv_path.name + '.preservation.json'
    rows = list(csv.reader(csv_path.read_text('utf-8-sig').splitlines()))
    assert rows == [['CODE', 'VALUE'], ['001', '0001.20'], ['002', '0002.30']]
    preservation = json.loads(evidence.read_text('utf-8'))
    assert [field['name'] for field in preservation['fields']] == ['CODE', 'VALUE']
    from io import BytesIO
    with ZipFile(BytesIO(originals['101-20260401.zip'])) as archive:
        assert preservation['source']['sha256'] == sha256(archive.read('form.dbf')).hexdigest()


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
        _inspect_dbf(result, result.files(role='technical'), originals)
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
        assert _group_evidence(result, 'publications')['coverage']['counts']['satisfied'] == 2
    elif task == 'cbr_originals':
        body = originals['workbook']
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


def smoke_generated_notebook(tmp_path, task, *, installed_dist=None, client=None):
    """Run installed clients by default and allow checkout fixtures for focused regressions."""
    if task == 'regional_mart':
        return _regional_smoke(tmp_path, client)
    inputs = tmp_path / 'inputs'
    inputs.mkdir()
    options, providers = _scenario(task, inputs)
    originals = {path.name: path.read_bytes() for path in inputs.iterdir()}
    if task == 'cbr_originals':
        http = providers['http'].provider
        url, = http.resources
        originals['workbook'], media = http.resources[url]
    namespace, workspace, execute, results = _notebook(tmp_path, task, options, providers, installed_dist, client)

    outputs = []
    for run_index, show_progress in enumerate((True, False)):
        if run_index and task == 'cbr_originals':
            first = result.original_refs
            http.statuses[url] = 304
            http.resources[url] = b'', media
            namespace.update(REUSE='validate')
            exec(workspace, namespace)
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
        if task == 'cbr_originals' and run_index:
            row = result.manifest['coverage']['units'][options['source_ids'][0]]['detail']
            assert row['http_status'] == 304 and row['action'] == 'revalidate'
            assert result.original_refs == first and http.requests == [url, url]
            assert http.request_headers[-1][1]['if-none-match'] == '"workbook-v1"'
        if task == 'escrow_history':
            source, = namespace['workspace'].inventory('cbr.project_finance.escrow', issue='2026-06-01')
            assert namespace['workspace'].read(source) == originals['01062026.xlsx']
            base = 'russia/authorities/cbr/project-finance'
            assert source.relative_path == f'originals/{base}/01062026.xlsx'
            assert {ref.relative_path for ref in result.records_refs} == {
                f'records/{base}/2026/{day}.csv' for day in options['issues']}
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
    namespace.update(OPEN_RUN_ID=run_id, OPTIONS={'not_a_task_parameter': object()}, DOWNLOAD_ZIP=True)
    exec(workspace, namespace)
    assert namespace['workspace'] is not initial_workspace
    new_workspace = namespace['workspace']
    with (patch.object(new_workspace, 'run', side_effect=AssertionError('Reopen started a run.')),
          patch.object(new_workspace, 'submit', side_effect=AssertionError('Reopen submitted a run.'))):
        exec(execute, namespace)
        exec(results, namespace)
        reopened = namespace['result']
        assert reopened.manifest['task']['run_id'] == run_id
        download = namespace['download']
        with ZipFile(download.path) as archive:
            assert archive.testzip() is None
            assert len(archive.namelist()) == download.descriptor.count
            assert sum(item.file_size for item in archive.infolist()) == download.descriptor.input_bytes
            if task == 'dbf_csv':
                assert 'dbf_collection_report.json' in archive.namelist()
                archive.extractall(tmp_path / 'exchange')
            elif task == 'cbr_originals':
                assert 'collection_report.json' in archive.namelist()
            else:
                assert set(download.sources) == set(reopened.primary())
        namespace['download_session'].close()
        assert not download.path.exists()
        available, downloads = reopened.presentation()
        assert set(available) == set(available_before)
        assert set(downloads) == set(downloads_before)
        assert {path: sha256(path.read_bytes()).digest() for path in available} == digests
        if task == 'escrow_history':
            assert _group_evidence(reopened, 'publications') == _group_evidence(result, 'publications')
        evidence = _evidence(namespace, result, originals, downloads)
        assert new_workspace.store.list() == published
        if task == 'kep2':
            for invalid, error in (('../invalid', ValueError), ('20000101T000000Z-000000000000', FileNotFoundError)):
                namespace.update(OPEN_RUN_ID=invalid)
                exec(workspace, namespace)
                with pytest.raises(error):
                    exec(execute, namespace)
                assert namespace['result'] is None
    assert set(runs.iterdir()) == run_directories
    new_workspace.close()
    if task == 'escrow_history':
        _check_escrow_gap(tmp_path / 'gap', client)
    if task == 'dbf_csv':
        from stratbox.sdk import DataSpace
        with DataSpace.open(tmp_path / 'receiver', mode='offline') as receiver:
            moved = receiver.import_dbf_technical(tmp_path / 'exchange')
            assert moved.outcome == 'succeeded' and len(moved.technical_refs) == 2
            _inspect_dbf(result, moved.files(role='technical'), originals)
    return evidence


def _evidence(namespace, result, originals, downloads):
    installation = namespace['INSTALLATION']
    return {'outcome': result.outcome, 'run_id': result.run_id, 'reopened': True,
            'inputs': sorted(originals), 'outputs': sorted(path.name for path in downloads),
            'verified': namespace['INSTALL_VERIFIED'],
            'build_identity': installation['build_identity'],
            'zip_members': namespace['download'].descriptor.count, 'runs': 2}


def _check_escrow_gap(tmp_path, client):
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
    namespace, workspace, execute, results = _notebook(tmp_path, 'escrow_history', options, {}, client=client)
    namespace['SHOW_PROGRESS'] = False
    namespace['OPTIONS']['allow_partial'] = False
    exec(workspace, namespace)
    exec(execute, namespace)
    strict = namespace['result']
    assert strict.manifest['outcome'] == {'execution': 'failed', 'coverage': 'partial'}
    assert not strict.presentation()[1]
    namespace['OPTIONS']['allow_partial'] = True
    exec(workspace, namespace)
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
    exec(workspace, namespace)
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


def _regional_smoke(tmp_path, client):
    from datetime import date
    from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES
    from stratbox.sdk import DataSpace
    from tests.integration.space.test_regional_archive import _SME, _write
    from tests.integration.space.test_regional_manual import _cell

    task = 'regional_mart'
    settings, install, ingest, run, replay, diagnostics = _client_cells(tmp_path, task, client)
    source = _write(tmp_path / 'history/2025-12-10_SME-REG.csv', _SME)
    env = {}
    exec(settings, env)
    env.update(DATA_ROOT=tmp_path / 'data', NETWORK='offline', IN_COLAB=False,
               ARCHIVE_FOLDER=source.parent, AS_OF='2026-01-10', DATE_TO='2025-12-31',
               COVERAGE_ZIP=True, REPLAY=True, PROFILE='ru-core')
    exec(install, env)
    exec(ingest, env)
    exec(run, env)
    result = env['result']
    assert result.outcome == 'partial'
    assert result.manifest['metrics']['values'] > 0
    assert {path.name for path in env['books']} == set(BOOK_NAMES.values())
    with env['download_session']:
        with ZipFile(env['coverage_zip']) as archive:
            assert set(archive.namelist()) == {*BOOK_NAMES.values(), 'coverage.json'}
            coverage = json.loads(archive.read('coverage.json'))['coverage']
            for role, name in BOOK_NAMES.items():
                assert coverage[role]['fns.sme.cnt_total']['latest'] == env['DATE_TO']
                book_path = next(path for path in env['books'] if path.name == name)
                assert archive.read(name) == book_path.read_bytes()
                with closing(load_workbook(book_path, read_only=True, data_only=True)) as book:
                    assert _cell(book, 'МСП_Всего', 'sb-ru:belgorod@subject', date(2025, 12, 31)) == 6
        assert env['download'].state == 'offered'
        assert sha256(b''.join(env['download'].chunks())).hexdigest() == env['download'].sha256
        assert env['download'].state == 'consumed'
    assert not env['coverage_zip'].exists()
    exec(replay, env)
    assert env['replay_books'] == env['books']
    with DataSpace.open(env['DATA_ROOT'], create=False, mode='offline') as space:
        reopened = space.open_result(task, result.run_id)
        assert reopened.downloads() == env['books'] and reopened.snapshot_id == result.snapshot_id
    return _evidence(env, result, [source.name], env['books'])


def test_managed_regional_notebook_reopens_real_books(tmp_path):
    _regional_smoke(tmp_path, None)


def test_default_close_then_reoffer_without_rebuilding(tmp_path, checkout_dist):
    from stratbox.sdk import DataSpace
    from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
    from tests.integration.notebook_tasks.test_originals import workbook_bytes

    url = 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_02_Mortgage.xlsx'
    body = workbook_bytes("One publication")
    http = ResourceHTTP({url: (body, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})
    ns, review, run, present = _open_notebook(tmp_path, 'cbr_originals',
        {'source_ids': ('cbr.household_lending.mortgage_full',)}, {'http': http}, checkout_dist)
    ns.update(KEEP_OPEN=False, SHOW_PROGRESS=False)
    exec(run, ns)
    exec(present, ns)
    first_id = ns['run_id']
    assert not ns['WORKSPACE_READY']
    with DataSpace.open(ns['DATA_ROOT'], mode='offline', create=False):
        pass
    ns.update(DOWNLOAD_ZIP=True, OPEN_RUN_ID=first_id)
    with patch.object(DataSpace, 'submit', side_effect=AssertionError('unexpected submission')):
        exec(review, ns)
        exec(run, ns)
        exec(present, ns)
    assert ns['run_id'] == first_id and http.requests == [url]
    with ns['download_session']:
        with ZipFile(ns['download'].path) as archive:
            assert any(archive.read(path) == body for path in archive.namelist())
    assert not ns['download'].path.exists()
