"""The analytical notebook ZIP is a stable, executable client of the installed SDK."""

from hashlib import sha256
from importlib.metadata import distribution
from io import BytesIO
import json
from zipfile import ZipFile

import nbformat
import pytest
from openpyxl import load_workbook

from scripts.build_analytical_notebooks import DEFAULT_PARALLELISM, TASKS, build


REVISION = 'a' * 40


def test_build_produces_exactly_seven_portable_clients(tmp_path):
    first, second = tmp_path / 'first.zip', tmp_path / 'second.zip'
    build(tmp_path / 'first', revision=REVISION, archive=first)
    build(tmp_path / 'second', revision=REVISION, archive=second)
    assert sha256(first.read_bytes()).digest() == sha256(second.read_bytes()).digest()
    names = {values[0] for values in TASKS.values()}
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
            assert value.metadata.stratbox == {
                'task': task, 'revision': REVISION, 'default_parallelism': DEFAULT_PARALLELISM,
            }
            cells = [cell for cell in value.cells if cell.cell_type == 'code']
            assert len(cells) == 5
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
            assert 'workspace.submit' in cells[3].source and 'workspace.run' in cells[3].source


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

        name = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-06-01.xlsx'
        (inputs / name).write_bytes(book('Exact supplied report workbook.'))
        options = {'input_dir': inputs, 'expected_families': (recognize(name)[0].source_id,),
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

        item = next(item for item in originals() if item.family == 'debt')
        path = inputs / item.source_name
        path.write_bytes(item.material.data)
        options = {'series': (item.family,), 'issues': {item.family: (item.issue_id,)},
                   'original_inputs': {item.family: {item.issue_id: path}}}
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
            ('REGN', 'C1_3', 'C2_3'), (('2000', 'H1.0', '10'),)))
        options = {'originals_dir': inputs, 'form_codes': ('135',), 'banks': (('2000', 'Selected bank'),),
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


def smoke_generated_notebook(tmp_path, task):
    """Called by the wheel and sdist smoke harness with the isolated installed distribution."""
    archive_path = tmp_path / 'notebooks.zip'
    build(tmp_path / 'notebooks', revision=REVISION, archive=archive_path)
    with ZipFile(archive_path) as bundle:
        notebook = json.loads(bundle.read(TASKS[task][0]))
    settings, _, workspace, execute, results = (''.join(cell['source'])
        for cell in notebook['cells'] if cell['cell_type'] == 'code')
    namespace = {}
    exec(settings, namespace)
    inputs = tmp_path / 'inputs'
    inputs.mkdir()
    options, providers = _scenario(task, inputs)
    namespace.update(WORK_DIR=tmp_path / 'state', OUTPUT_DIR=tmp_path / 'results',
        MAX_PARALLEL=1 if task == 'industry_apk' else 2,
        RUN_MODE='update' if providers else 'offline', IN_COLAB=False, AUTO_DOWNLOAD=False,
        INSTALL_VERIFIED=True, INSTALLATION={}, installed_dist=distribution('stratbox'), release_record=None,
        current_provenance=lambda: {})
    namespace['OPTIONS'].update(options)
    exec(workspace, namespace)
    namespace['workspace'].providers.update(providers)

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
        if task == 'industry_apk':
            products = result.manifest['metrics']['series']['debt']['products']
            assert set(products) == {'apk', 'total'}
            archive, = paths
            with ZipFile(archive) as bundle:
                assert {name for name in bundle.namelist() if name.endswith('.xlsx')} == {
                    item['name'] for item in products.values()}
        if show_progress:
            assert namespace['task_handle'].done()
            assert namespace['task_handle'].result() is result
    assert outputs[0] != outputs[1]
