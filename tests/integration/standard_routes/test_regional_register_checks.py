"""One register row, one declared scope and lossless display of large counts."""
from contextlib import closing
from datetime import date
from decimal import Decimal
from io import BytesIO

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.periods.assembly import assemble
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.periods.workbooks import render
from stratbox.sdk.analytical.regional.archive import _fns
from tests.integration.standard_routes.test_regional_workbooks import _matrix


_HEADERS = 'total,ul_total,ip_total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium'
_DAY = date(2025, 12, 10)
_END = date(2025, 12, 31)
_REGION = 'sb-ru:belgorod@subject'


def _archive(tmp_path, header, rows, *, legal=False):
    target = 'fns.1yur' if legal else 'fns.sme'
    day = date(2026, 1, 1) if legal else _DAY
    path = tmp_path / 'register.csv'
    path.write_text(f'region_code,region_name,{header}\n{rows}\n', encoding='utf-8')
    return Source(target, 'regional-archive.v1', 'records', path.name, day.isoformat(), path, day)


def _register(tmp_path):
    return closing(Matrix(tmp_path, 'ru-core', _END, 'fixture', lambda: None))


@pytest.mark.parametrize(('fields', 'payload'), [
    (_HEADERS, '999,,,1,1,1,1,1,1'),
    (_HEADERS, '6,4,,1,1,1,1,1,1'),
    (_HEADERS, '6,,2,1,1,1,1,1,1'),
    (_HEADERS.replace(',ul_total,ip_total', ''), '999,1,1,1,1,1,1'),
])
def test_counter_conflict_is_fatal_before_archive_admission_and_on_replay(tmp_path, fields, payload):
    source = _archive(tmp_path, fields, '31,Белгородская область,' + payload)
    with pytest.raises(ValueError, match='Inconsistent SME'):
        _fns(source.target, _DAY, source.data())
    with _register(tmp_path) as matrix, pytest.raises(ValueError, match='Inconsistent SME'):
        assemble(matrix, [source])


@pytest.mark.parametrize(('payload', 'ul', 'size'), [
    ('6,,,1,1,1,1,1,1', None, 2), ('5,,,1,0,1,1,1,1', None, 1), ('6,,,1,,1,1,1,1', None, None),
])
def test_missing_size_and_printed_blank_stay_unknown_while_zero_contributes(tmp_path, payload, ul, size):
    source = _archive(tmp_path, _HEADERS, '31,Белгородская область,' + payload)
    with _register(tmp_path) as matrix:
        assemble(matrix, [source])
        assert matrix.facts('fns.sme.cnt_ul_total', _REGION).get(_END) == ul
        assert matrix.facts('fns.sme.all_mini', _REGION).get(_END) == size
        if size is None:
            check, = matrix.qualifications
            assert check['kind'] == 'sme_consistency' and check['checks']['total_from_six'] == 'unverified'


def test_absent_r4_subtotal_uses_the_same_qualified_operands_as_the_public_formula(tmp_path):
    from stratbox.domains.russia.fns.calculations.register_subtotals import subtotal
    from stratbox.domains.russia.fns.methods.products.inputs import wide

    source = _archive(tmp_path, _HEADERS.replace(',ul_total,ip_total', ''),
                      '31,\u0411\u0435\u043b\u0433\u043e\u0440\u043e\u0434\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,5,1,0,1,1,1,1')
    table = wide(source.target, _DAY, source.data())
    result = subtotal(table, 'M02')
    assert result.kind == 'derived' and result.rows[0]['value'] == 2
    with _register(tmp_path) as matrix:
        assemble(matrix, [source])
        assert matrix.facts('fns.sme.cnt_ul_total', _REGION)[_END] == result.rows[0]['value']


@pytest.mark.parametrize('legal', [False, True])
def test_unqualified_perimeters_retain_original_numbers_in_evidence_only(tmp_path, legal):
    source = _archive(tmp_path, 'le_not_ceased__all' if legal else 'total',
                      '29,Архангельская область,12\n72,Тюменская область,0', legal=legal)
    with _register(tmp_path) as matrix:
        result = assemble(matrix, [source])
        assert not result['satisfied'] and not result['values']
        pending = [row for row in matrix.qualifications if row['kind'] == 'fns_perimeter_pending']
        assert len(pending) == 2 and all(r['reason'] == 'perimeter_required' for r in pending)
        assert all(len(r['candidates']) == 2 and r['as_of'] == source.issue for r in pending)
        assert {r['code']: next(iter(r['observations'].values()))['value'] for r in pending} == {
            '29': '12', '72': '0'}


def test_excel_precision_boundary_is_checked_against_exact_evidence():
    matrix = _matrix()
    metric = matrix.sheets[-1].metric_id
    target = matrix.territories[0].row_id
    dates = matrix.axes['annual']
    facts = {day: Decimal(number) for day, number in zip(dates, (999999999999999, 9007199254740993), strict=True)}
    matrix.facts = lambda key, row: facts if (key, row) == (metric, target) else {}
    matrix.values = lambda key, row, axis, role: tuple(matrix.facts(key, row).get(d) for d in axis)
    raw = render(matrix, 'annual', checkpoint=lambda: None)
    with closing(load_workbook(BytesIO(raw), read_only=True)) as book:
        sheet = book.worksheets[2]
        assert sheet['C7'].value == 999999999999999
        assert sheet['D7'].data_type == 's' and sheet['D7'].value == '9007199254740993'


def test_native_register_records_use_the_same_six_operand_check(tmp_path):
    import csv
    from stratbox.domains.russia.fns.common.semantics import COUNTERS

    path = tmp_path / 'sme.csv'
    sample = Source('fns.sme', 'source-observations.v1', 'records', path.name, _DAY.isoformat(), path, _DAY)
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(('period', 'period_kind', 'metric', 'unit', 'scale', 'value_status',
                         'geographic_level', 'subject', 'published_label', 'evidence_ref', 'value'))
        for key in COUNTERS:
            if key not in ('cnt_ul_total', 'cnt_ip_total'):
                writer.writerow((_DAY.isoformat(), 'as_of', key, 'count', 1, 'reported', 0,
                                 '31', 'Белгородская область', key, 999 if key == 'cnt_total' else 1))
    with _register(tmp_path) as matrix, pytest.raises(ValueError, match='Inconsistent SME'):
        assemble(matrix, [sample])


def test_regional_alignment_binds_archive_bytes_to_the_qualified_source():
    from dataclasses import replace
    from hashlib import sha256

    from stratbox.actions.model import SourceRequirement
    from stratbox.domains.russia.fns.methods.products.inputs import wide
    from stratbox.domains.russia.fns.methods.alignment import evaluate
    from tests.integration.space.test_regional_archive import _SME

    day = date(2025, 12, 10)
    table = wide('fns.sme', day, _SME)
    qualified = evaluate(table, use='regional')['dataset']
    requirement = SourceRequirement(frozenset({'fns.sme'}), issue_id=day.isoformat())
    for item in (table, qualified):
        assert requirement.validate(item) is item
        use, = item.source_uses
        assert use.evidence_ref == sha256(_SME).hexdigest()
        assert use.coordinate.semantic_identity == table.identity
    with pytest.raises(ValueError):
        requirement.validate(replace(table, origin='label'))
    with pytest.raises(ValueError):
        replace(requirement, issue_id='2025-11-10').validate(qualified)
