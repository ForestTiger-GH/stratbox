"""Synthetic identity and caption checks, independent of the private edition gate."""
from decimal import Decimal
from io import BytesIO
from hashlib import sha256
import json
import os
from pathlib import Path

from openpyxl import Workbook
import pytest

from stratbox.domains.russia.frank_rg.common.recognition import RULES
from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize
from stratbox.domains.russia.frank_rg.statistics import ROLES
from stratbox.sdk import DataSpace, Goal, Request, StrategyBox
from stratbox.shared.data.materials.carriers import Material

from .names import SUPPLIER_NAMES


def report(source, *, caption=None, units='млн руб.', second='Two', formula=False):
    book = Workbook()
    sheet = book.active
    sheet.title = '  Data\u00a0'
    rule = next(rule for rule in RULES if rule.source_id == source)
    sheet.append((None, caption or rule.canonical_label))
    sheet.append((None, units))
    sheet.append(())
    when = '2026-04-30' if ROLES[source][1] == 'stock' else '2026-04-01 .. 2026-04-30'
    sheet.append((None, 'Регион' if source.startswith('frg.regional.') else 'Банк', 'Продукт', when))
    sheet.append((None, 'One', 'A', '=1+2' if formula else '25,125'))
    sheet.append((None, second, 'A', '—'))
    buffer = BytesIO()
    book.save(buffer)
    book.close()
    return buffer.getvalue()


def extract(box, name, data):
    rule, issue, fmt, reason = recognize(name)
    assert not reason
    material = Material(data, source_id=rule.source_id,
                        metadata={'issue_id': issue.text, 'filename': name, 'format': fmt})
    with box.invoke('operation.series.extract_workbook', target=rule.source_id,
                    inputs={'material': material}) as result:
        result.require()
        return result.output('dataset')


@pytest.mark.parametrize('source,name', SUPPLIER_NAMES)
def test_all_recognised_reports_with_explicit_economic_period(source, name):
    name = Path(name).with_suffix('.xlsx').name
    with StrategyBox() as box:
        dataset = extract(box, name, report(source))
    assert dataset.issue_id == recognize(name)[1].text
    first, second = dataset.rows
    assert (first['value'], first['scale']) == (Decimal('25.125'), Decimal(1000000))
    assert first['measure_kind'] == ROLES[source][1] and first['period_end'] == '2026-04-30'
    assert first['metric'] == 'frg.' + ROLES[source][0]
    assert second['value'] is None and second['value_status'] == 'dash'
    assert 'self_describing_matrix' in dataset.assessment.qualifications
    assert 'reviewed_layout' not in dataset.assessment.qualifications


@pytest.mark.parametrize('change', [{'caption': 'Экспресс портфели'}, {'units': 'points'},
                                    {'second': 'ONE'}, {'formula': True}])
def test_valid_filename_cannot_bypass_layout_checks(change):
    source, name = SUPPLIER_NAMES[0]
    with StrategyBox() as box:
        data = report(source, **change)
        with box.invoke('operation.series.extract_workbook', target=source,
                        inputs={'material': Material(data, source_id=source, metadata={
                            'filename': name, 'issue_id': '2026-05-01', 'format': 'xlsx'})}) as result:
            assert result.outcome != 'succeeded'


def test_local_week_reopens_managed_records_only(tmp_path):
    target = 'frg.express.issuance_weekly'
    name = dict(SUPPLIER_NAMES)[target]
    issue = recognize(name)[1].text
    goal = Goal('local', target=target, issue=issue, result='records', retain=('records',),
                inputs={'filename': name, 'material': report(target)})
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(space.preflight(Request((goal,)))) as run:
            before = run.goal('local').output('dataset')
            assert len(run.goal('local').output('group')) == 1
        assert not space.store.list('originals')
    read = Goal('week', target=target, issue=issue, result='records', read_from=('records',))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(space.preflight(Request((read,)))) as run:
            assert run.goal('week').output('dataset').identity == before.identity


@pytest.mark.skipif(not os.getenv('STRATBOX_FRANK_RG_CASES'), reason='Local edition manifest required')
def test_real_edition_comparisons():
    manifest = Path(os.environ['STRATBOX_FRANK_RG_CASES'])
    cases = json.loads(manifest.read_text(encoding='utf8'))
    assert {case['series'] for case in cases} == set(ROLES)
    with StrategyBox() as box:
        for case in cases:
            path = (manifest.parent / case['file']).resolve()
            assert path.is_relative_to(manifest.parent.resolve())
            data = path.read_bytes()
            assert sha256(data).hexdigest() == case['sha256']
            dataset = extract(box, path.name, data)
            assert dataset.source_id == case['series'] and dataset.issue_id == case['issue']
            assert len(dataset.rows) == case['rows'] and case['cells']
            for check in case['cells']:
                row, = (r for r in dataset.rows if r['source_sheet'] == check['sheet']
                        and (r['source_row'], r['source_column']) == (check['row'], check['column']))
                for key in ('metric', 'subject', 'period_start', 'period_end', 'unit', 'scale', 'value'):
                    assert str(row[key]) == str(check[key])
