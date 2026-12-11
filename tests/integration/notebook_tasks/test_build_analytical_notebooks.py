"""The analytical notebook ZIP is a stable, executable client of the installed SDK."""

from contextlib import closing
import csv
from hashlib import sha256
from importlib.metadata import distribution
from io import BytesIO
import json
from shutil import copytree
from unittest.mock import patch
from zipfile import ZipFile

import nbformat
import pytest
from openpyxl import load_workbook

from scripts.build_analytical_notebooks import DEFAULT_PARALLELISM, TASKS, build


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


def test_build_produces_exactly_seven_portable_clients(tmp_path):
    first, second = tmp_path / 'first.zip', tmp_path / 'second.zip'
    build(tmp_path / 'first', revision=REVISION, archive=first)
    build(tmp_path / 'second', revision=REVISION, archive=second)
    assert sha256(first.read_bytes()).digest() == sha256(second.read_bytes()).digest()
    assert {task: values[0] for task, values in TASKS.items()} == CLIENTS
    names = set(CLIENTS.values())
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
            assert value.metadata.stratbox == {
                'task': task, 'revision': REVISION, 'default_parallelism': DEFAULT_PARALLELISM,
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
                task, REVISION, DEFAULT_PARALLELISM)
            assert ('verify_compressed_support' in cells[1].source) == rar
            assert REVISION in cells[1].source
            assert 'display_analytical_progress' in cells[2].source
            assert all(f'workspace.{method}' in cells[3].source for method in ('submit', 'run', 'open_result'))


def test_build_rejects_mutable_revision(tmp_path):
    with pytest.raises(ValueError, match='40-character'):
        build(tmp_path, revision='main')
    assert not list(tmp_path.iterdir())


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
                   'date_from': '2026-11-01', 'date_to': '2026-11-01', 'zip_output': False}
    else:
        raise AssertionError(f'No qualification scenario for {task}.')
    return options, providers


def _inspect_product(path):
    if path.suffix == '.zip':
        with ZipFile(path) as archive:
            assert archive.infolist() and archive.testzip() is None
            for name in archive.namelist():
                if name.endswith('.xlsx'):
                    with BytesIO(archive.read(name)) as data:
                        workbook = load_workbook(data, read_only=True, data_only=True)
                        try:
                            assert workbook.sheetnames
                        finally:
                            workbook.close()
    elif path.suffix == '.xlsx':
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            assert workbook.sheetnames
        finally:
            workbook.close()
    else:
        assert path.stat().st_size


def _notebook(tmp_path, task, options, providers):
    archive_path = tmp_path / 'notebooks.zip'
    build(tmp_path / 'notebooks', revision=REVISION, archive=archive_path)
    with ZipFile(archive_path) as bundle:
        notebook = json.loads(bundle.read(CLIENTS[task]))
    settings, _, workspace, execute, results = (''.join(cell['source'])
        for cell in notebook['cells'] if cell['cell_type'] == 'code')
    namespace = {}
    exec(settings, namespace)
    namespace.update(WORK_DIR=tmp_path / 'state', OUTPUT_DIR=tmp_path / 'results',
        MAX_PARALLEL=4 if task == 'industry_apk' else 2,
        RUN_MODE='update' if providers else 'offline', IN_COLAB=False, AUTO_DOWNLOAD=False,
        INSTALL_VERIFIED=True, INSTALLATION={}, installed_dist=distribution('stratbox'), release_record=None,
        current_provenance=lambda: {})
    namespace['OPTIONS'].update(options)
    exec(workspace, namespace)
    namespace['workspace'].providers.update(providers)
    return namespace, workspace, execute, results


def _group_evidence(result, group):
    fulfillment = result.manifest['coverage']['fulfillment']
    identity = tuple(fulfillment['inventory_links'][group])
    record, = (record for record in fulfillment['records']
               if tuple(record[key] for key in _RECORD_KEY) == identity)
    return record


def _inspect_industry(result, path, issues):
    reports = result.manifest['metrics']['series']
    assert {family: report['requested_issues'] for family, report in reports.items()} == {
        family: list(dates) for family, dates in issues.items()}
    assert all(result.manifest['coverage']['groups'][f'{family}_publications']['processed'] == 1
               for family in issues)
    with ZipFile(path) as archive:
        workbooks = set()
        values = {}
        for family, report in reports.items():
            assert set(report['products']) == {'apk', 'total'}
            assert {metric: product['origin'] for metric, product in report['products'].items()} == {
                'apk': 'derived', 'total': 'published'}
            for metric, product in report['products'].items():
                workbooks.add(product['name'])
                with closing(load_workbook(BytesIO(archive.read(product['name'])), data_only=True)) as book:
                    assert book['Metadata']['B1'].value == 'latest'
                    value = book['итого']['B4'].value
                    assert isinstance(value, (int, float))
                    values[family, metric] = value
        assert set(archive.namelist()) == {*workbooks, 'industry-report.json'}
        assert len(workbooks) == 4
        assert values['issuance', 'apk'] == 174 and values['issuance', 'total'] == 3000
        assert values['debt', 'apk'] != values['debt', 'total']


def _inspect_dbf(path, originals):
    date_root = 'regulatory-reporting/2026/2026-04-01/'
    form_root = date_root + 'form-0409101/'
    name = '101-20260401.dbf'
    with ZipFile(path) as archive:
        unit = json.loads(archive.read(form_root + '_manifest.json'))
        assert unit['form_code'] == '0409101' and unit['status'] == 'processed'
        assert json.loads(archive.read(date_root + '_manifest.json'))['forms'] == [unit]
        assert json.loads(archive.read('regulatory-reporting/_manifest.json'))['selection_scope'] == 'caller_local'
        entry, = unit['files']
        assert entry['source_dbf'] == name
        rows = list(csv.reader(archive.read(form_root + entry['csv_file']).decode('utf-8-sig').splitlines()))
        assert rows == [['CODE', 'VALUE'], ['001', '0001.20'], ['002', '0002.30']]
        preservation = json.loads(archive.read(form_root + entry['preservation_evidence']))
        assert [field['name'] for field in preservation['fields']] == ['CODE', 'VALUE']
        assert preservation['source']['sha256'] == sha256(originals[name]).hexdigest()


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
    path, = paths
    if task == 'industry_apk':
        _inspect_industry(result, path, options['issues'])
    elif task == 'dbf_csv':
        _inspect_dbf(path, originals)
    elif task == 'banking_forms':
        report = result.manifest['metrics']['forms']
        assert set(report) == {'135'}
        assert set(report['135']['issues']) == {'2026-11-01'}
        with closing(load_workbook(path, read_only=True, data_only=True)) as book:
            cells = {cell for sheet in book for row in sheet.values for cell in row}
            assert {'Selected bank', 10} <= cells
            assert 90 not in cells
    elif task == 'escrow_history':
        with ZipFile(path) as archive:
            assert archive.read('sources/2026-06-01/01062026.xlsx') == originals['01062026.xlsx']
            with closing(load_workbook(BytesIO(archive.read('Escrow Accounts.xlsx')), data_only=True)) as book:
                assert len(book.sheetnames) == 10 and book['КДКД']['B5'].value == 12.25
        assert _group_evidence(result, 'publications')['coverage']['counts']['satisfied'] == 1
    elif task == 'cbr_originals':
        with ZipFile(path) as archive:
            original, = (name for name in archive.namelist() if name.endswith('.xlsx'))
            (body, _), = providers['http'].resources.values()
            assert archive.read(original) == body
    elif task == 'frank_rg':
        from stratbox.domains.frank_rg.common.naming import canonical_filename
        from stratbox.domains.frank_rg.methods.publications.recognition import recognize

        rule, period, extension, _ = recognize(_FRANK_SELECTED)
        canonical = canonical_filename(period, rule, extension)
        with ZipFile(path) as archive:
            assert set(archive.namelist()) == {canonical, 'selection_report.json'}
            assert archive.read(canonical) == originals[_FRANK_SELECTED]
            assert json.loads(archive.read('selection_report.json'))['planned_actions'] == []
        supplied = options['input_dir']
        assert {file.name: file.read_bytes() for file in supplied.iterdir()} == originals


def _restore_snapshot(tmp_path, roots):
    snapshot = tmp_path / 'snapshot'
    for root in roots:
        copytree(root, snapshot / root.name)
    for root in roots:
        root.rename(tmp_path / (root.name + '-before-restore'))
        copytree(snapshot / root.name, root)


def smoke_generated_notebook(tmp_path, task):
    """Called by the wheel and sdist smoke harness with the isolated installed distribution."""
    inputs = tmp_path / 'inputs'
    inputs.mkdir()
    options, providers = _scenario(task, inputs)
    originals = {path.name: path.read_bytes() for path in inputs.iterdir()}
    namespace, workspace, execute, results = _notebook(tmp_path, task, options, providers)

    outputs = []
    for show_progress in (True, False):
        namespace['SHOW_PROGRESS'] = show_progress
        exec(execute, namespace)
        exec(results, namespace)
        result = namespace['result']
        outputs.append(result.output_dir)
        assert result.outcome == 'succeeded', result.manifest
        assert result.manifest['outcome']['coverage'] == 'complete', result.manifest
        assert json.loads(result.manifest_path.read_text('utf-8')) == result.manifest
        paths = result.downloads()
        assert paths
        for path in paths:
            _inspect_product(path)
        _inspect_route(task, result, paths, originals, options, providers)
        if show_progress:
            assert namespace['task_handle'].done()
            assert namespace['task_handle'].result() is result
    assert outputs[0] != outputs[1]

    run_id = result.manifest['task']['run_id']
    state, output = namespace['WORK_DIR'], namespace['OUTPUT_DIR']
    runs = state / task / 'runs'
    run_directories = set(runs.iterdir())
    output_directories = set((output / task).iterdir())
    available_before, downloads_before = result.presentation()
    digests = {path: sha256(path.read_bytes()).digest() for path in available_before}
    if task == 'kep2':
        _restore_snapshot(tmp_path, (state, output))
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
    assert set((output / task).iterdir()) == output_directories
    if task == 'escrow_history':
        _check_escrow_gap(tmp_path / 'gap')


def _check_escrow_gap(tmp_path):
    from stratbox.sdk.analytical.escrow import SOURCE
    from stratbox.shared.data.materials.carriers import Material
    from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication

    issues = ('2026-05-01', '2026-06-01', '2026-07-01')
    raw = _ten_measure_publication()
    options = {
        'issues': issues,
        'original_inputs': {issue: Material(raw, source_id=SOURCE, metadata={'issue_id': issue})
                            for issue in (issues[0], issues[-1])},
        'source_inputs': {'index': Material(b'<html><body></body></html>', 'text/html', SOURCE + '.index')},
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
    assert len(partial.presentation()[1]) == 1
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
    assert reopened.presentation() == partial.presentation()
    assert _group_evidence(reopened, 'publications')['coverage'] == evidence
