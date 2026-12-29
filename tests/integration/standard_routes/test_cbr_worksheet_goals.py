"""Workbook to separate managed records, isolated replay and exact post-parse properties."""
from dataclasses import replace
from datetime import date
from decimal import Decimal
from io import BytesIO
from zipfile import ZipFile

from openpyxl import Workbook
import pytest

from stratbox.domains.russia.cbr.calculations.arrears import currency_residuals, share, verify_share
from stratbox.domains.russia.cbr.common.indicators import CONCEPTS, FIELDS
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.domains.russia.cbr.methods.alignment.sheets import evaluate
from stratbox.sdk import DataSpace, Goal, Request
from stratbox.sdk.analytical import cbr_workbooks as books


CORP = 'cbr.corporate_lending.corp_debt_subj'
DEBT, OVERDUE = 'debt.rub', 'overdue.rub'
PAIR = (DEBT, OVERDUE)


def workbook(value=1250.5, *, extra=False, omit=False, duplicate=False):
    book = Workbook()
    book.remove(book.active)
    tabs = [('в\u202fрублях', value), ('в т.ч.просроч.в рублях', 125.05),
            ('итого', 1300), ('в инвалюте', 49.5)]
    if duplicate:
        tabs.append(('врублях', value))
    for title, number in reversed(tabs):
        if omit and 'проср' in title:
            continue
        page = book.create_sheet(title)
        measure = 'Просроченная задолженность' if 'проср' in title else 'Задолженность'
        page.append([measure + ', млн руб.'])
        page.append(['Территория', date(2026, 7, 1), *([date(2026, 8, 1)] if extra else [])])
        page.append(['Российская Федерация', number, *([number] if extra else [])])
        page.append(['Москва', 0, *([0] if extra else [])])
    book.create_sheet('Сноски').append(['Служебное примечание'])
    book.create_sheet('в т.ч. просроч. итого').sheet_state = 'hidden'
    data = BytesIO()
    book.save(data)
    return data.getvalue()


def _run(space, payload, tables=PAIR, *, retain=('records',), **options):
    plan = books.request(CORP, tables=tables, material=payload, retain=retain, **options)
    with space.run(plan) as result:
        assert result.outcome == 'succeeded', result.coverage()
        values = tuple(result.goal(t).output('dataset') for t in tables)
        groups = tuple(r for t in tables for r in result.goal(t).output('group')
                       if r.role == 'records') if 'records' in retain else ()
    return values, groups


def test_probe_exposes_names_and_blocks_duplicate_aliases():
    result = books.inspect_workbook(CORP, workbook(duplicate=True))
    assert {row['name'] for row in result['sheets'] if row['state'] == 'ambiguous'} == {
        'в\u202fрублях', 'врублях'}
    assert any(row['state'] == 'hidden' and row['part'].endswith('.xml') for row in result['sheets'])
    assert any(row['name'] == 'Сноски' and row['state'] == 'unknown' for row in result['sheets'])
    sheet, = (r for r in result['sheets'] if r['name'] == 'итого')
    assert sheet['used_bounds'] == (1, 1, 4, 2) and sheet['occupied'] == 7
    assert sheet['formulas'] == 0 and sum(sheet['cell_types'].values()) == 7
    assert len(sheet['signature']) == 64 and len(sheet['anchor_types']) == 7


def test_combined_and_cold_worksheet_routes(tmp_path):
    payload = workbook()
    with DataSpace.open(tmp_path / 'first', mode='offline') as space:
        tables, refs = _run(space, payload)
        assert not space.inventory(CORP, role='originals')
        assert len(refs) == 2 and len({t.edition for t in tables}) == 1
        debt, overdue = tables
        assert debt.semantics['sheet'] == 'в\u202fрублях'
        assert debt.rows[0]['value'] == Decimal('1250.5')
        assert 'principal' in overdue.coverage.controls
        ratio = share(overdue)
        assert ratio.rows[0]['value'] == Decimal('0.1')
        assert ratio.rows[1]['value_status'] == 'unavailable'
        bad = replace(ratio, rows=(dict(ratio.rows[0], value=0), *ratio.rows[1:]))
        with pytest.raises(ValueError):
            verify_share(bad)
        from types import SimpleNamespace
        from stratbox.actions.catalog import catalog_snapshot
        from stratbox.actions.preparation.binding import bind_command
        snapshot = catalog_snapshot()
        record = snapshot.domains.domains['cbr'].series[CORP]

        def apply(name, dataset, **options):
            definition = snapshot.actions.get('command.observations.' + name)
            inputs = {'dataset': dataset}
            bound = bind_command(definition, record, CORP, options, inputs, rule_definitions=snapshot.rules)
            return bound.method.resolve()(inputs, bound.settings, SimpleNamespace(parameters=bound.parameters))['dataset']

        partial = apply('standardise', debt, properties=('quantity',), languages=('ru', 'en'), use='regional')
        assert partial == evaluate(debt, ('quantity',), full=False)['dataset']
        assert partial.additions['quantity'][0] == Decimal('1.2505')
        aligned = apply('align', partial)
        assert apply('align', aligned).identity == aligned.identity
        assert aligned == evaluate(partial)['dataset']
        assert aligned.rows == debt.rows
        assert aligned.additions['aligned_date'][0] == '2026-06-30'
        assert evaluate(aligned)['dataset'].identity == aligned.identity
        package = books.portable_zip(space, refs)
        assert space.inspect_inventory(CORP, roles=('records',), table=DEBT)['coverage']['total'] == 1

    with DataSpace.open(tmp_path / 'cold', mode='offline') as space:
        restored = books.import_zip(space, package)
        assert len(restored) == 2
        cold, _ = _run(space, None, retain=(), read_from=('records',))
        assert cold == tables
        assert not space.inventory(CORP, role='originals')
        request = Request((Goal('share', target=CORP, result='records', table='overdue_share.rub',
                                read_from=('records',)), Goal('aligned', target=CORP, result='aligned',
                                table=DEBT, read_from=('records',))))
        with space.run(request) as result:
            assert result.outcome == 'succeeded', result.coverage()
            assert result.goal('share').output('dataset') == ratio
            assert result.goal('aligned').output('dataset') == aligned


def test_corrections_and_separate_visibility(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        old, refs = _run(space, workbook())
        one = books.promote(space, refs, tables=PAIR)
        assert books.heads(space, CORP, tables=PAIR) == (one, one)
        new, partial = _run(space, workbook(1252, extra=True, omit=True), (DEBT,))
        assert old[0].edition != new[0].edition
        diff = books.compare(old, new)
        assert diff['removed'] == (OVERDUE,)
        assert len(diff['changes'][DEBT]['added']) == 2
        assert len(diff['changes'][DEBT]['restated']) == 1
        with pytest.raises(ValueError, match='stale_generation'):
            books.promote(space, partial, tables=PAIR)
        two = books.promote(space, partial, tables=PAIR, expected_candidate=one)
        assert books.heads(space, CORP, tables=PAIR) == (two, one)
        args = dict(role='records', issue='rolling', profile='cbr.sheet.native',
                    selection='full', table=OVERDUE)
        with pytest.raises(FileNotFoundError):
            space.resolve(CORP, **args)
        assert space.resolve(CORP, edition=old[0].edition, **args).key == refs[1].key
        assert space.resolve(CORP, snapshot_id=one, **args).key == refs[1].key
        with pytest.raises(ValueError, match='incoherent_edition'):
            books.promote(space, (partial[0], refs[1]), tables=PAIR, expected_candidate=two)
        pinned, _ = _run(space, None, retain=(), read_from=('records',), edition=old[0].edition)
        assert pinned == old


def test_control_only_transient_and_period_filter(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        (table,), _ = _run(space, workbook(extra=True), (OVERDUE,), periods=('2026-07-01',), retain=())
        assert len(table.rows) == 2 and table.coverage.scope != 'full'
        assert 'principal' in table.coverage.controls
        assert not space.store.list()
        amounts, _ = _run(space, workbook(), ('debt.total', DEBT, 'debt.source_fx'), retain=())
        assert set(currency_residuals(amounts).values()) == {0}
        assert not space.store.list()


def test_original_is_independent_of_requested_projection(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        goal = Goal('file', target=CORP, result='originals', inputs={'material': workbook()},
                    retain=('originals',))
        with space.run(Request((goal,))) as result:
            assert result.outcome == 'succeeded', result.coverage()
        assert len(space.inventory(CORP)) == 1 and not space.inventory(CORP, role='records')
        projected, _ = _run(space, None, read_from=('originals',))
        assert tuple(t.table for t in projected) == PAIR


def test_zip_rejects_modified_and_extraneous_members_before_publication(tmp_path):
    with DataSpace.open(tmp_path / 'source', mode='offline') as space:
        _, refs = _run(space, workbook())
        payload = books.portable_zip(space, refs)
    with DataSpace.open(tmp_path / 'receiver', mode='offline') as space:
        for extra in (False, True):
            changed = BytesIO()
            with ZipFile(BytesIO(payload)) as source, ZipFile(changed, 'w') as destination:
                for name in source.namelist():
                    bad = not extra and 'overdue' in name and name.endswith('.csv')
                    destination.writestr(name, source.read(name) + (b'!' if bad else b''))
                if extra:
                    destination.writestr('../outside', b'x')
            with pytest.raises(ValueError):
                books.import_zip(space, changed.getvalue())
            assert not space.store.list()


def test_binding_scope_and_semantics():
    ids = {book.code: series for series, book in BOOKS.items()}
    for code, role, number in (('C01', 'overdue.rub', 2), ('H03', 'including_rights.total', 9),
                               ('C16', 'issued.rub', 3), ('F07', 'balance.rub', 17),
                               ('H07', 'issued_count.total', 5)):
        member, field = FIELDS[ids[code], role, number]
        assert field.qualifiers['table_id'] == role
        assert member.indicator_id == CONCEPTS[number].id
    assert FIELDS[ids['F05'], 'balance.rub', 16][0].dimension_values['escrow'] == 'included'
    field = FIELDS[ids['F06'], 'balance.rub', 16][1]
    assert not field.applies(date(2019, 6, 1)) and field.applies(date(2019, 7, 1))


def test_damaged_table_does_not_discard_valid_sibling(tmp_path):
    from openpyxl import load_workbook
    book = load_workbook(BytesIO(workbook()))
    page = book['в т.ч.просроч.в рублях']
    page.append(['Москва', 1])
    payload = BytesIO()
    book.save(payload)
    with DataSpace.open(tmp_path, mode='offline') as space:
        request = books.request(CORP, tables=PAIR, material=payload.getvalue(), retain=('records',))
        with space.run(request) as result:
            assert result.outcome != 'succeeded'
            assert result.goal(DEBT).output('dataset').table == DEBT
        assert [ref.metadata['table'] for ref in space.inventory(CORP, role='records')] == [DEBT]


def test_hidden_duplicate_is_only_inventory_evidence(tmp_path):
    from openpyxl import load_workbook
    from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
    from stratbox.domains.russia.cbr.methods.tables.decoded_workbooks import decoded_sheets
    book = load_workbook(BytesIO(workbook(duplicate=True)))
    book['врублях'].sheet_state = 'veryHidden'
    data = BytesIO()
    book.save(data)
    payload = data.getvalue()
    decoded = read_workbook_cells(payload)
    names = {name for name, _ in decoded_sheets(decoded, payload, visible_only=True)}
    assert 'врублях' not in names and 'в\u202fрублях' in names
    assert {s.name for s in decoded.sheets if s.visibility == 'veryHidden'} == {'врублях'}
    with DataSpace.open(tmp_path, mode='offline') as space:
        tables, _ = _run(space, payload, retain=())
        assert tables[0].semantics['sheet'] == 'в\u202fрублях'


def test_qualified_regional_selection_and_known_at_receipt(tmp_path):
    from datetime import datetime, timedelta

    with DataSpace.open(tmp_path, mode='offline') as space:
        payload = workbook()
        _run(space, payload, (DEBT,), retain=('originals',))
        original, = space.inventory(CORP)
        assert original.relative_path.endswith('/01_05_D_Debt_subj.xlsx')
        cut = datetime.fromisoformat(original.metadata['received_at'])
        options = dict(regions=('Российская Федерация',), read_from=('originals',))
        (table,), _ = _run(space, None, (DEBT,), known_at=cut, **options)
        assert len(table.rows) == 1 and table.coverage.scope != 'full'
        cold, _ = _run(space, None, (DEBT,), retain=(), read_from=('records',),
                       regions=('Российская Федерация',))
        assert cold == (table,)
        with space.run(books.request(CORP, tables=(DEBT,), known_at=cut - timedelta(seconds=1),
                                     **options)) as result:
            assert not result.goal(DEBT).accepted('dataset')
        assert space.inspect_inventory(CORP, table=DEBT)['coverage']['total'] == 1
        assert space.inspect_inventory(CORP, roles=('originals',),
                                       edition=table.edition)['coverage']['total'] == 1


def test_local_input_is_chosen_before_testing_worksheet_membership(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        old, _ = _run(space, workbook(), retain=('originals', 'records'))
        newer, _ = _run(space, workbook(1252, omit=True), (DEBT,))
        assert old[0].edition != newer[0].edition
        with space.run(books.request(CORP, tables=(OVERDUE,))) as result:
            assert not result.goal(OVERDUE).accepted('dataset')
        fresh, _ = _run(space, workbook(1253), (DEBT,), retain=('originals',))
        reloaded, _ = _run(space, None, retain=())
        assert {t.edition for t in reloaded} == {fresh[0].edition}
        old_again, _ = _run(space, None, retain=(), edition=old[0].edition)
        assert old_again == old


def test_consumer_release_keeps_previous_accepted_with_pending_controls(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        _, refs = _run(space, workbook())
        one = books.promote(space, refs, tables=PAIR, use='regional')
        assert books.heads(space, CORP, tables=PAIR, use='regional') == (one, one)
        changed, partial = _run(space, workbook(100))
        assert 'arrears_exceed_principal' in changed[1].coverage.pending_controls
        plan = books.request(CORP, tables=PAIR, read_from=('records',))
        with space.run(plan) as result:
            assert result.outcome == 'succeeded'
            assert result.manifest['outcome']['coverage'] == 'partial'
            row, = (r for r in result.manifest['goals'] if r['table'] == OVERDUE)
            assert row['assessment_status'] == 'partial' and row['edition'] == changed[1].edition
            assert 'arrears_exceed_principal' in row['pending_controls']
        two = books.promote(space, partial, tables=PAIR, use='regional', expected_candidate=one)
        assert books.heads(space, CORP, tables=PAIR, use='regional') == (two, one)


def test_portable_group_names_and_delivery_order(tmp_path):
    with DataSpace.open(tmp_path / 'origin', mode='offline') as space:
        _, first = _run(space, workbook(), (DEBT,))
        _, second = _run(space, workbook(1254), (DEBT,))
        ordered = tuple(sorted(first + second, key=lambda ref: ref.metadata['edition'], reverse=True))
        payload = books.portable_zip(space, ordered)
        assert payload == books.portable_zip(space, ordered)
    with DataSpace.open(tmp_path / 'cold', mode='offline') as space:
        renamed = BytesIO()
        with ZipFile(BytesIO(payload)) as source, ZipFile(renamed, 'w') as destination:
            for name in source.namelist():
                if name != 'manifest.json':
                    destination.writestr('other-' + name, source.read(name))
        for bad in (payload[:12], renamed.getvalue()):
            with pytest.raises(ValueError):
                books.import_zip(space, bad)
            assert not space.store.list()
        restored = books.import_zip(space, payload)
        assert [ref.metadata['edition'] for ref in restored] == [ref.metadata['edition'] for ref in ordered]
        (selected,), _ = _run(space, None, (DEBT,), retain=(), read_from=('records',))
        assert selected.edition == ordered[-1].metadata['edition']


def test_record_only_and_joint_cut_use_the_same_availability_rule(tmp_path):
    from datetime import datetime, timedelta
    from stratbox.sdk.space.planning.named import _local_at

    with DataSpace.open(tmp_path, mode='offline') as space:
        tables, refs = _run(space, workbook(), (DEBT,))
        observed = refs[0].metadata['known_at']
        cut = datetime.fromisoformat(observed)
        previous = cut - timedelta(microseconds=1)
        assert _local_at({'received_at': observed}, cut)
        assert not _local_at({'received_at': observed}, previous)
        assert not _local_at({}, cut)
        for positions in (('records',), ('records', 'originals')):
            cold, _ = _run(space, None, (DEBT,), retain=(), read_from=positions, known_at=cut)
            assert cold == tables
            before = books.request(CORP, tables=(DEBT,), read_from=positions, known_at=previous)
            with space.run(before) as result:
                assert not result.goal(DEBT).accepted('dataset')
