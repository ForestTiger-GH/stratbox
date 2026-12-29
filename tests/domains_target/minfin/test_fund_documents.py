"""Demonstrate the supported grammar independently of publisher qualification."""
from dataclasses import replace
from decimal import Decimal
import pytest

from stratbox.domains.russia.minfin.domain import DOMAIN
from stratbox.domains.russia.minfin.methods.interpretation.documents import interpret
from stratbox.domains.russia.minfin.methods.validation.documents import validate
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import DocumentBlock, TableEvidenceSet
from tests.domains_target.minfin.test_static_domain import context


def statement(series, title, grid, *, converted=False):
    target = 'minfin.nwf.' + series
    spec = DOMAIN.series[target].commands['command.table.interpret']
    assert 'fields' not in spec.parameters and 'required_text' not in spec.parameters
    source = Material(b'legacy doc', source_id=target)
    meta = {'converted_from': source.identity.sha256} if converted else {}
    stored = Material(b'test grid', source_id=target, metadata=meta,
                      lineage=(source.identity,) if converted else ())
    return spec.settings, TableEvidenceSet((
        DocumentBlock(1, 'paragraph', title), DocumentBlock(2, 'table', rows=grid)),
        stored, target, '2026-03-20', metadata=meta)


def test_volume_grid_needs_a_single_as_of_day_and_explicit_units():
    settings, tables = statement('volume', 'Объем Фонда национального благосостояния',
        (('Дата', 'Объем, млрд руб.', '% ВВП'), ('01.03.2026', '123,4', '4.2%')))
    result = validate(interpret({'tables': tables}, settings, context()), settings, context())
    first, second = result['dataset'].rows
    assert (first['period'], first['scale'], first['value']) == ('2026-03-01', Decimal('1e9'), Decimal('123.4'))
    assert second['unit'] == 'percent' and second['measure_kind'] == 'ratio'
    with pytest.raises(ValueError, match='layout_unsupported'):
        interpret({'tables': replace(tables, tables=(*tables.tables, tables.tables[-1]))}, settings, context())


@pytest.mark.parametrize('series,title,converted', [
    ('preferred_shares', 'Привилегированные акции в составе ФНБ на 01.03.2026', False),
    ('veb_deposits', 'Депозиты ФНБ в ВЭБ на 01.03.2026', True),
])
def test_placement_grid_distinguishes_instruments_and_rejects_another_subject(series, title, converted):
    settings, tables = statement(series, title,
        (('Банк', 'Инструмент', 'Сумма, млн руб.'), ('Bank A', 'A', '10'), ('Bank A', 'B', '15'),
         ('Итого', '', '25')), converted=converted)
    result = interpret({'tables': tables}, settings, context())['dataset']
    assert [row['subject'] for row in result.rows] == ['Bank A / A', 'Bank A / B']
    assert all(row['scale'] == Decimal('1e6') and row['period'] == '2026-03-01' for row in result.rows)
    unrelated = replace(tables.tables[0], text='Объем ФНБ на 01.03.2026')
    with pytest.raises(ValueError, match='layout_unsupported'):
        interpret({'tables': replace(tables, tables=(unrelated, tables.tables[1]))}, settings, context())
    if converted:
        with pytest.raises(ValueError, match='layout_unsupported'):
            interpret({'tables': replace(tables, metadata={})}, settings, context())
