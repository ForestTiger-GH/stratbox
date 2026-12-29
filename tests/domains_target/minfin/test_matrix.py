"""Independent fiscal checks and compact table restart without retained sources."""
from dataclasses import replace
from datetime import date
from decimal import Decimal
import pytest

from stratbox.core.commands.decoding import workbook_decode
from stratbox.domains.russia.minfin import records
from stratbox.domains.russia.minfin.common.numbers import numeric_value, quantity
from stratbox.domains.russia.minfin.statistics.catalog import BINDINGS, BY_ROLE, TABLES
from stratbox.domains.russia.minfin.statistics.controls import balance
from tests.domains_target.minfin.test_static_domain import context, workbook


def matrix(rows, target='minfin.fedbud.annex3.monthly', headers=('Jan-11', 'February 2011')):
    original = workbook(rows, headers=headers, source=target)
    physical = workbook_decode({'material': original}, None, context())['physical']
    return records.extract(target, physical)


HEADLINES = (
    ('1', 'Доходы, всего', '12 405,77³', '10.1'),
    ('2', 'Расходы, всего', '10 000,00', '11'),
    ('3', 'Дефицит (-)/Профицит (+)', '2405.77', '-1'),
)


def test_matrix_dictionary_has_qualified_row_identity():
    assert len(TABLES) == 10
    assert len(BINDINGS) == 324 + 11 + 20
    assert len(BY_ROLE) == len(BINDINGS)
    for prefix, ending in (('fedbud.annex3', 'domestic'), ('conbud', 'vat'), ('subbud', 'profit_tax')):
        assert BY_ROLE['minfin.' + prefix + '.monthly', '1.2.1'].id.endswith('.' + ending)
    assert BY_ROLE['minfin.conbud.monthly', '4'].time_basis == 'stock'
    assert BY_ROLE['minfin.nwf.flows', '4.6'].unit == 'tonne'
    series = 'minfin.subbud.monthly'
    for lang in ('ru', 'en'):
        assert len({BY_ROLE[series, key].titles[lang] for key in ('4.1.2', '4.2.2', '4.3.2')}) == 3


def test_matrix_metric_discovery_respects_historic_roles():
    target = 'minfin.fedbud.annex3.annual'
    assert sum(len(records.codes(series)) for series in TABLES) == len(BINDINGS)
    key = next(rule.code for rule in TABLES[target].rows if rule.metric == 'budget.health_sport')
    for year, expected in ((2010, key), (2011, key + '.detail')):
        plan = records.plan_fields(target, date(year, 1, 1), (key, key + '.detail'))
        assert plan['fields'] == (expected,)
        assert len(plan['gaps']) == 1


def test_budget_projection_reopens_and_keeps_scope():
    dataset = matrix((*HEADLINES, ('2.10.', 'Социальная политика', '1', '—')))
    assert dataset.assessment.status == 'complete'
    target = dataset.source_id
    body = records.encode(dataset)
    assert body.startswith(b'line,indicator,2011-01,2011-02\n')
    assert b'evidence_ref' not in body
    replay = records.decode(target, body)
    assert records.encode(replay) == body
    assert replay.rows[0]['value'] == Decimal('12405.77')
    assert next(row for row in replay.rows if row['source_code'] == '2.10'
                and row['period_id'] == '2011-02')['value_status'] == 'dash'
    result = records.align(replay)
    assert result.semantics['bindings']['budget.social_policy']['indicator'].endswith('.social_policy')
    assert records.align(result).rows == result.rows
    selected = records.select(replay, metrics=('budget.social_policy',), periods=('2011-01-31',))
    assert len(selected.rows) == 1
    concept = BY_ROLE[target, '2.10']
    assert concept.short_titles['en'] == 'Social policy'
    assert records.select(replay, metrics=(concept.id,), periods=('2011-01',)).rows == selected.rows
    with pytest.raises(ValueError):
        records.encode(selected)
    with pytest.raises(ValueError):
        records.decode(target, body.replace(b'2011-01', b'2011-02'))


def test_fund_units_notes_opening_position_and_boundary():
    rows = (('1', 'Объем на начало периода', '0', '120'),
            ('1.2', 'Изъятия', '- 0', '0.0001'),
            ('2', 'Объем на конец периода', '120', '130'),
            ('2.1', 'в т.ч. в процентах к ВВП', '1.9%', '2.1%'),
            ('4.6', 'золото в обезличенной форме⁵', '142,04⁶', '6,12⁷'),
            ('5', 'Размещено в иные разрешенные активы на конец периода', '0', '50'))
    value = matrix(rows, 'minfin.nwf.flows', ('Январь 2008¹', 'February 2008'))
    body = records.encode(value)
    assert body.startswith(b'line,indicator,unit,2008-01,2008-02\n')
    other = records.decode(value.source_id, body)
    assert other.rows[0]['period'] == '2008-01-01'
    assert other.rows[3]['value'] == Decimal('0.0001')
    assert other.rows[5]['period'] == '2008-02-29'
    assert other.rows[6]['value'] == Decimal('1.9')
    assert other.rows[8]['scale'] == 1
    assert other.rows[8]['value'] == Decimal('142.04')
    assert quantity('0.019', 'percent', percent_format=True)[0] == Decimal('1.9')
    assert numeric_value('1,234.50')[0] == Decimal('1234.50')


@pytest.mark.parametrize('period,expected', [
    (('10.1', '11', '-1'), 'rounding_compatible'),
    (('27824.4', '31119.0', '-3295.0'), 'inconsistent'),
    (('53074.2', '55182.0', '-2107.6'), 'inconsistent'),
])
def test_published_residuals_are_qualified_separately(period, expected):
    assert balance(*map(Decimal, period), steps=(Decimal('0.1'),) * 3)[0] == expected


def test_invalid_columns_and_ambiguous_line_names_are_rejected():
    with pytest.raises(ValueError, match='periods_ambiguous'):
        matrix(HEADLINES, headers=('Jan-11', 'bad', 'Mar-11'))
    with pytest.raises(ValueError, match='reviewed_layout_mismatch'):
        matrix((*HEADLINES, ('1.2.1', 'НДС', '2', '3')))


def test_annual_subline_is_a_distinct_measure():
    rows = (*HEADLINES, ('2.8.', 'Культура, кинематография и средства массовой информации*', '1', None),
            ('', 'Культура, кинематография', None, '2'))
    dataset = matrix(rows, 'minfin.fedbud.annex3.annual', ('2010', '2011'))
    assert dataset.rows[-1]['source_code'] == '2.8.detail'
    assert dataset.rows[-3]['value_status'] == 'not_applicable'
    assert dataset.rows[-2]['value_status'] == 'not_applicable'
    assert records.encode(records.decode(dataset.source_id, records.encode(dataset))) == records.encode(dataset)


def test_path_is_a_complete_reversible_public_identity():
    target = 'minfin.fedbud.annex3.monthly'
    for stamp in ('2026-11-12', 'CAP-20261113T123456Z'):
        name = records.filename(target, stamp)
        assert records.recognize('records/russia/authorities/minfin/fedbud/' + name) == (target, stamp)
        assert records.recognize('minfin/nwf/' + name) is None
    with pytest.raises(ValueError):
        records.filename(target, 'rolling')


def test_forged_line_or_clock_is_rejected_before_projection_and_alignment():
    source = matrix(HEADLINES)
    for patch in (dict(period_id='2010-12'), dict(period_end='2011-01-30'),
                  dict(perimeter='regional'), dict(value_status='blank')):
        changed = replace(source, rows=(dict(source.rows[0], **patch), *source.rows[1:]))
        with pytest.raises(ValueError):
            records.encode(changed)
        with pytest.raises(ValueError):
            records.align(changed)


def test_fund_month_display_is_distinct_from_explicit_as_of():
    from io import BytesIO
    from openpyxl import Workbook
    from stratbox.shared.data.materials.carriers import Material

    book = Workbook()
    sheet = book.active
    sheet.append(['Code', 'Label', date(2024, 2, 1), date(2024, 3, 1)])
    sheet['C1'].number_format = '[$-419]mmmm yyyy'
    sheet['D1'].number_format = 'dd.mm.yyyy'
    sheet.append(['2', 'Объем на конец периода', 100, 120])
    sheet.append(['5', 'Размещено в иные разрешенные активы на конец периода', 30, 40])
    body = BytesIO()
    book.save(body)
    material = Material(body.getvalue(), source_id='minfin.nwf.flows')
    physical = workbook_decode({'material': material}, None, context())['physical']
    dataset = records.extract(material.source_id, physical)
    replay = records.decode(material.source_id, records.encode(dataset))
    for value in (dataset, replay):
        assert tuple(r['period'] for r in value.rows[:2]) == ('2024-02-29', '2024-03-01')
