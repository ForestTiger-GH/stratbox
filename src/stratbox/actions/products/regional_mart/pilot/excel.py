"""Render and verify the three physical projections of one accepted matrix."""

from datetime import datetime
from io import BytesIO
from itertools import zip_longest
from xml.etree import ElementTree
from zipfile import ZipFile

from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES, ROLES, TOC, XLSX
from stratbox.actions.products.regional_mart.pilot.profile import SHEETS, representation_id
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.identity import canonical_manifest_bytes

MAX_BOOK_BYTES = 16 * 1024**2
_LINK = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}hyperlink'


def _projection(matrix, role):
    axis = matrix.semantics['axes'][role]
    lookup = {(row['metric'], row['geo_id'], row['period']): row['value'] for row in matrix.rows}
    for spec in SHEETS:
        rows = (('Код территории', 'Территория', *(day.isoformat() for day in axis)),)
        yield spec, (*rows, *((geo_id, name, *(lookup[spec.metric_id, geo_id, day] for day in axis))
                              for geo_id, name, *_ in matrix.semantics['geography']))


def render_book(matrix, role, *, context):
    import xlsxwriter

    target = BytesIO()
    options = {'constant_memory': True, 'strings_to_formulas': False, 'strings_to_urls': False}
    with xlsxwriter.Workbook(target, options) as book:
        book.set_properties({'title': 'Региональная витрина', 'created': datetime(2000, 1, 1)})
        toc = book.add_worksheet(TOC)
        toc.write_string(0, 0, 'Региональная витрина')
        toc.write_string(1, 0, matrix.semantics['snapshot_id'])
        toc.write_string(2, 0, matrix.assessment.status)
        toc.write_string(3, 0, 'Квартальные и годовые даты — подмножества месячных дат.')
        toc.write_string(4, 0, 'Пустые ячейки и происхождение значений описаны в описи выпуска.')
        toc.write_string(5, 0, f'Покрытие: {matrix.assessment.coverage.counts.satisfied} / '
                               f'{matrix.assessment.coverage.counts.required}')
        toc.write_string(6, 0, 'Мартовский поток, если включён в профиль, остаётся мартовским.')
        for offset, (spec, rows) in enumerate(_projection(matrix, role), 7):
            toc.write_url(offset, 0, f"internal:'{spec.name}'!A1", string=spec.name)
            sheet = book.add_worksheet(spec.name)
            sheet.write_url(0, 0, f"internal:'{TOC}'!A1", string=TOC)
            sheet.freeze_panes(2, 2)
            sheet.set_column(0, 0, 24)
            sheet.set_column(1, 1, 42)
            sheet.set_column(2, 2 + len(matrix.semantics['axes'][role]), 14)
            for row_index, values in enumerate(rows, 1):
                context.checkpoint()
                context.budget.charge('cells', len(values))
                for column, value in enumerate(values):
                    if value is not None:
                        if isinstance(value, str):
                            sheet.write_string(row_index, column, value)
                        else:
                            sheet.write_number(row_index, column, float(value))
    data = target.getvalue()
    if len(data) > MAX_BOOK_BYTES:
        raise ValueError('The regional XLSX exceeds the bounded pilot representation size.')
    return EncodedProduct(data, XLSX, descriptor={'filename': BOOK_NAMES[role]},
                          assessment=matrix.assessment)


def _expected_links(projection):
    return [{f'A{offset}': f"'{spec.name}'!A1" for offset, (spec, _) in enumerate(projection, 8)},
            *({'A1': f"'{TOC}'!A1"} for _ in projection)]


def verify_book(matrix, role, value, *, checkpoint):
    from openpyxl import load_workbook

    body = BytesIO(value.data)
    projection = tuple(_projection(matrix, role))
    with ZipFile(body) as zipped:
        entries = zipped.infolist()
        if (len(entries) > 24 or len({entry.filename for entry in entries}) != len(entries)
                or sum(entry.file_size for entry in entries) > 16 * MAX_BOOK_BYTES):
            raise ValueError(f'XLSX package budget exceeded for {role}.')
        for index, expected in enumerate(_expected_links(projection), 1):
            checkpoint()
            sheet = ElementTree.fromstring(zipped.read(f'xl/worksheets/sheet{index}.xml'))
            links = {item.attrib.get('ref'): item.attrib.get('location') for item in sheet.iter(_LINK)}
            if links != expected:
                raise ValueError(f'XLSX navigation differs from the accepted projection for {role}.')
    workbook = load_workbook(body, read_only=True, keep_links=False)
    try:
        if workbook.sheetnames != [TOC, *(spec.name for spec, _ in projection)]:
            raise ValueError(f'XLSX sheet order differs for {role}.')
        for spec, rows in projection:
            worksheet = workbook[spec.name]
            expected_rows = ((TOC, *(None for _ in range(len(rows[0]) - 1))), *rows)
            for actual, expected in zip_longest(worksheet.iter_rows(values_only=True), expected_rows):
                checkpoint()
                if actual is None or expected is None or len(actual) > len(expected):
                    raise ValueError(f'XLSX dimensions differ for {role}/{spec.name}.')
                actual = (*actual, *(None for _ in range(len(expected) - len(actual))))
                for observed, target in zip(actual, expected):
                    if target is not None and not isinstance(target, str):
                        # XLSX serializes a binary float to at most 16 significant digits.
                        target = float(format(float(target), '.16g'))
                        if type(observed) not in (int, float):
                            raise ValueError(f'XLSX cell is not numeric for {role}/{spec.name}.')
                    if observed != target:
                        raise ValueError(f'XLSX cell differs for {role}/{spec.name}.')
    finally:
        workbook.close()


def verify_bundle(matrix, books, *, context):
    verified = {}
    identities = {}
    matrix_identity = matrix.identity
    for role in ROLES:
        product = books[role]
        if (product.media_type != XLSX or len(product.data) > MAX_BOOK_BYTES
                or product.descriptor.get('filename') != BOOK_NAMES[role]):
            raise ValueError(f'Wrong representation for {role}.')
        verify_book(matrix, role, product, checkpoint=context.checkpoint)
        identities[role] = {'name': BOOK_NAMES[role], 'sha256': product.identity.sha256,
                            'size': product.identity.size}
        verified[role] = EncodedProduct(product.data, XLSX,
            descriptor={**product.descriptor, 'representation_profile': representation_id(role),
                        'matrix_identity': matrix_identity}, assessment=matrix.assessment)
    coverage = matrix.assessment.coverage
    index = canonical_manifest_bytes({
        'schema': 1, 'matrix_identity': matrix_identity, 'books': identities,
        'profile_id': matrix.semantics['profile_id'], 'snapshot_id': matrix.semantics['snapshot_id'],
        'snapshot_sha256': matrix.semantics['snapshot_sha256'], 'geography_sha256': matrix.semantics['geography_sha256'],
        'coverage': {'status': coverage.status, 'required': coverage.counts.required,
                     'satisfied': coverage.counts.satisfied, 'expectation_identity': coverage.expectation_identity},
        'axes': matrix.semantics['axes'], 'rows': matrix.rows,
    })
    verified['index'] = EncodedProduct(index, 'application/json',
        descriptor={'representation_profile': representation_id('index'), 'matrix_identity': matrix_identity},
        assessment=matrix.assessment)
    return verified
