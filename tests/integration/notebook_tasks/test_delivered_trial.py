"""Exercise the actual six cells. Hosted settings are simulated, publisher I/O is finite."""
from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
from types import ModuleType
from zipfile import ZipFile

import pytest

from scripts.build_analytical_notebooks import build
from scripts.release_qualification import clients


ROOT = Path(__file__).resolve().parents[3]
RELEASE = ROOT / 'examples/notebooks'
ARCHIVE = 'Stratbox_Notebooks_26.1223.zip'
TASKS = ('cbr_originals', 'dbf_csv', 'escrow_history', 'industry_apk',
         'banking_forms', 'kep2', 'frank_rg', 'regional_mart')
DAY = '2026-04-01'


@pytest.fixture(scope='module')
def delivered(tmp_path_factory):
    generated = tmp_path_factory.mktemp('trial')
    extracted = tmp_path_factory.mktemp('delivered')
    pin = json.loads((RELEASE / 'Stratbox_Regional_Mart.ipynb').read_bytes())['metadata']['stratbox']['revision']
    build(generated, revision=pin, trial=True)
    metadata, expected = clients(generated, pin)
    actual, published = clients(RELEASE, pin)
    assert metadata == actual and expected == published
    assert set(actual['clients']) == set(TASKS)
    assert (generated / 'README.md').read_bytes() == (RELEASE / 'README.md').read_bytes()
    with ZipFile(RELEASE / ARCHIVE) as archive:
        assert archive.testzip() is None
        assert archive.namelist() == ['notebooks/' + name for name in sorted(published)]
        for name, payload in published.items():
            raw = archive.read('notebooks/' + name)
            assert raw == payload
            (extracted / name).write_bytes(raw)
    checks = list((RELEASE / 'checks').glob('*.ipynb'))
    assert len(checks) == 6
    for path in checks:
        doc = json.loads(path.read_bytes())
        assert doc['metadata']['stratbox']['revision'] == pin
        for cell in doc['cells']:
            if cell['cell_type'] == 'code':
                assert not cell['outputs'] and cell['execution_count'] is None
                compile(''.join(cell['source']), path.name, 'exec')
    return {key: (generated / row['filename'], extracted / row['filename']) for key, row in actual['clients'].items()}


def _cells(path):
    doc = json.loads(Path(path).read_bytes())
    return [compile(''.join(c['source']), c['id'], 'exec') for c in doc['cells'] if c['cell_type'] == 'code']


def _bank(inbox, carrier):
    from tests.unit.macrobanks.cbr_forms.support import character_dbf
    raw = character_dbf(('REGN', 'NUM_SC', 'IITG', 'PLAN', 'A_P'),
        (('1481', '45.2', '123.4', 'A', '1'), ('2000', '45.2', '9876.5', 'A', '1')))
    if carrier == 'dbf':
        path = inbox / '101-20260401.dbf'
        path.write_bytes(raw)
    else:
        path = inbox / '101-20260401.zip'
        with ZipFile(path, 'w') as archive:
            archive.writestr('form.dbf', raw)
    return path


def _supply(state, inputs, carrier, options):
    task = state['TASK']
    if task in ('cbr_originals', 'regional_mart'):
        return
    space = state['workspace']
    if task == 'banking_forms':
        path = _bank(space.incoming('cbr.reporting_forms.f101'), carrier)
        if carrier == 'technical':
            export = space.run('dbf_csv', form_codes=('101',), dates_override=(DAY,))
            assert len(export.technical_refs) == 2 and not export.original_refs
            path.unlink()
    elif task == 'industry_apk':
        from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book
        from tests.unit.macrobanks.test_cbr_industries_0105a_debt_corp import _workbook_bytes
        debt = space.incoming('cbr.corporate_lending.debt_0105a')
        issuance = space.incoming('cbr.corporate_lending.issuance_0104a')
        (debt / '01_05_A_Debt_corp_20260101.xlsx').write_bytes(
            _workbook_bytes(report_date='01.01.2026', kemerovo_name='Кемеровская область - Кузбасс'))
        (issuance / '01_04_A_New_loans_corp_20260801.xlsx').write_bytes(_book(date_text='Июль 2026'))
    else:
        if task == 'frank_rg':
            target = options['expected_families'][0]
        elif task == 'dbf_csv':
            target = 'cbr.reporting_forms.f101'
        elif task == 'kep2':
            target = 'rosstat.short_term_indicators'
        else:
            target = 'cbr.project_finance.escrow'
        inbox = space.incoming(target)
        for item in inputs.iterdir():
            if task != 'escrow_history' or item.name == '01062026.xlsx':
                (inbox / item.name).write_bytes(item.read_bytes())


def _check_outputs(state, inputs, providers, carrier):
    from openpyxl import load_workbook
    from tests.integration.notebook_tasks.test_build_analytical_notebooks import (
        _FRANK_SELECTED, _inspect_dbf, _inspect_route)

    task, result = state['TASK'], state['result']
    assert result.outcome in {'succeeded', 'partial'}, result.manifest.get('failure')
    assert state['STARTUP']['Итог расчёта'] == result.manifest['outcome']['execution']
    paths = result.downloads()
    assert paths and all(p.is_file() for p in paths)
    if task == 'dbf_csv':
        _inspect_dbf(result, result.files(role='technical'), {p.name: p.read_bytes() for p in inputs.iterdir()})
    elif task == 'cbr_originals':
        http = providers['http'].provider
        url, = http.resources
        assert http.requests == [url]
        _inspect_route(task, result, paths, {'workbook': http.resources[url][0]}, state['OPTIONS'], providers)
    elif task == 'regional_mart':
        if providers:
            http = providers['http'].provider
            assert http.requests and set(http.requests) == set(http.resources)
            assert result.manifest['publisher_access']['www.cbr.ru']['forbidden'] >= 1
        assert result.outcome == 'partial' and len(state['books']) == 3
        assert result.manifest['metrics']['values'] > 0
        assert state['NETWORK_TARGETS'] == ('cbr.funding.funds_org',)
        assert state['PROFILE'] == 'ru-core-escrow'
    elif task == 'frank_rg':
        assert any(p.read_bytes() == (inputs / _FRANK_SELECTED).read_bytes() for p in paths)
        assert result.manifest['metrics']['planned_actions'] == 0
    elif task == 'industry_apk':
        reports = result.manifest['metrics']['series']
        assert len([p for p in paths if p.suffix == '.xlsx']) == 4
        for name, date in (('issuance', '2026-08-01'), ('debt', '2026-01-01')):
            assert reports[name]['requested_issues'] == [date]
            origins = {k: v['origin'] for k, v in reports[name]['products'].items()}
            assert origins == {'apk': 'derived', 'total': 'published'}
    else:
        path, = (p for p in paths if p.suffix == '.xlsx')
        with closing(load_workbook(path, read_only=True, data_only=True)) as book:
            if task == 'banking_forms':
                issue = result.manifest['metrics']['forms']['101']['issues'][DAY]
                if carrier == 'technical':
                    assert issue['original']['kind'] == 'technical'
                cells = {v for sheet in book for row in sheet.values for v in row}
                assert 'Сбербанк' in cells and 123.4 in cells and 9876.5 not in cells
            elif task == 'escrow_history':
                assert result.records_refs and len(book.sheetnames) == 10
                assert book['КДКД']['B5'].value == 12.25
            else:
                assert task == 'kep2' and dict(book['Metadata'].values)['issue_id'] == '2025-01'
                assert book['Росстат']['C5'].value == 110.2


def _exercise(path, directory, carrier):
    import os
    os.environ['STRATBOX_DEVELOPMENT'] = '1'
    from stratbox.core.runtime import dependencies
    from stratbox.sdk.space import DataSpace
    from tests.integration.notebook_tasks.test_build_analytical_notebooks import _scenario

    settings, start, review, run, present, diagnose = _cells(path)
    state = {}
    with pytest.MonkeyPatch.context() as environment:
        environment.setitem(sys.modules, 'google.colab', ModuleType('google.colab'))
        exec(settings, state)
    assert state['IN_COLAB'] and not state['PREFLIGHT_ONLY']
    task = state['TASK']
    assert task in ('frank_rg', 'kep2') or state['QUICK_TEST']
    blocked = {'rarfile'}
    if task != 'regional_mart':
        blocked.update(('olefile', 'xlrd', 'xlsxwriter', 'dbfread'))
    lookup = dependencies.distribution

    def missing(name):
        if name.lower() in blocked:
            raise dependencies.PackageNotFoundError(name)
        return lookup(name)

    dependencies.distribution = missing
    for module in blocked:
        sys.modules[module] = None
    inputs = Path(directory) / 'input'
    inputs.mkdir()
    options, providers = {}, {}
    if task not in ('banking_forms', 'industry_apk', 'regional_mart'):
        options, providers = _scenario(task, inputs)
    if task == 'regional_mart' and carrier == 'refused':
        from stratbox.sdk import StrategyBox
        from stratbox.core.runtime import CapabilityRequirement, ProviderBinding
        from tests.integration.notebook_tasks.test_analytical_archives import _PublicationHTTP
        http = _PublicationHTTP()
        with StrategyBox() as box:
            url = box.sources.source('cbr.funding.funds_org').publication.locator
        http.resources[url] = (b'', 'text/html')
        http.statuses[url] = 403
        providers['http'] = ProviderBinding('fixture', CapabilityRequirement('http'), 'ready', http,
                                            scope_id='limited-publisher')
    # Keep trial selectors intact. Only the transport and data location are fixtures.
    state.update(IN_COLAB=False, DATA_ROOT=Path(directory) / 'data', PROVIDERS=providers,
                 PROVIDER_DISCOVERY=False, NETWORK='cbr' if providers else 'offline',
                 RUN_MODE='update' if providers else 'offline')
    if task == 'regional_mart':
        from tests.integration.space.test_regional_archive import _SME, _write
        _write(inputs / '2025-12-10_SME-REG.csv', _SME)
        state.update(ARCHIVE_FOLDER=inputs, AS_OF='2026-01-10', DATE_TO='2025-12-31')
    exec(start, state)
    try:
        exec(review, state)
        _supply(state, inputs, carrier, options)
        exec(review, state)
        assert state['INSTALL_VERIFIED'] and state['WORKSPACE_READY']
        exec(run, state)
        exec(present, state)
        exec(diagnose, state)
        # Presentation closes the session. Verify the same saved run as a new reader.
        completed = state['result']
        with DataSpace.read_only(state['DATA_ROOT']) as reader:
            saved = reader.open_result(task, completed.run_id)
            assert saved.run_id == completed.run_id and saved.snapshot_id == completed.snapshot_id
            _check_outputs({**state, 'result': saved}, inputs, providers, carrier)
    finally:
        state['client'].close(state)


@pytest.mark.parametrize('task,carrier', [(task, 'zip') for task in TASKS] +
                         [('banking_forms', 'dbf'), ('banking_forms', 'technical'), ('regional_mart', 'refused')])
def test_exact_trial_cells_in_cold_interpreter(tmp_path, delivered, task, carrier):
    # The published ZIP has already been compared byte-for-byte with this build.
    generated, extracted = delivered[task]
    client = generated if carrier == 'dbf' else extracted
    script = """
import sys
sys.path[:0] = sys.argv[1:3]
from tests.integration.notebook_tasks.test_delivered_trial import _exercise
_exercise(*sys.argv[3:])
"""
    completed = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-c', script,
        str(ROOT / 'src'), str(ROOT), str(client), str(tmp_path), carrier],
        text=True, encoding='utf-8', capture_output=True, timeout=300)
    assert completed.returncode == 0, completed.stdout[-3000:] + completed.stderr[-3000:]
