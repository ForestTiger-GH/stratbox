"""Apply source rules to native sheet coordinates, preserving every publisher value."""
from datetime import date, timedelta
from functools import lru_cache

from stratbox.domains.russia.cbr.common.components import reviewed_axes
from stratbox.domains.russia.cbr.common.indicators import CONCEPTS, FIELDS, RULES, candidates, measure
from stratbox.domains.russia.cbr.common.regional_finance import territory, territory_roles
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.domains.russia.cbr.methods.records.workbooks import verify
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.harmonisation.evaluate import apply, basis, convert
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.reference.geography._regional_match import resolve_region


def point(row):
    period = row['period']
    return date.fromisoformat(str(period[-1] if isinstance(period, tuple) else period))


def label(row):
    return row.get('subject_label') or dict(row.get('dimensions', ())).get('source_hierarchy', row['subject'])


def block(book, table, row):
    choices = candidates(book, table)
    if book.code in ('C20', 'F09') and not reviewed_axes(book.code, label(row), row):
        return None
    if len(choices) == 1:
        return choices[0]
    name = ' '.join(label(row).casefold().replace('ё', 'е').split())
    unit = row['unit']
    if book.code == 'C19' and unit == 'count' and 'заемщик' in name:
        if 'задолжен' in name:
            return 6
        if 'получивш' in name:
            return 7
    if (book.code == 'C19' and unit == 'count' and 'количество' in name
            and 'кредитов' in name and 'заемщик' not in name
            and any(word in name for word in ('предоставлен', 'выдан'))):
        return 5
    if book.pattern == 'M3':
        if 'средневзвешенн' in name:
            if unit == 'month' and 'срок' in name:
                return 11
            if unit == 'percent' and 'ставк' in name:
                return 10
        if unit == 'count' and 'количество' in name and 'кредит' in name:
            return 5
        if unit == 'RUB':
            if 'задолжен' in name and 'прав требован' not in name:
                return 2 if 'просроч' in name else 1
            if 'объем' in name and ('предоставлен' in name or 'выдан' in name):
                return 3
    if book.code == 'F08' and unit == 'RUB':
        return {'средства клиентов': 12, 'средства на счетах организаций': 13,
                'депозиты юридических лиц': 14, 'средства индивидуальных предпринимателей': 15,
                'средства физических лиц на счетах эскроу': 17}.get(name)
    return None


def _scale(row):
    # A numeric OOXML value with an Excel percentage mask is stored as a fraction.
    import re
    mask = row.get('annotations', {}).get('source_number_format', '')
    stripped = re.sub(r'"[^"]*"|\\.', '', mask)
    return 100 if row['unit'] == 'percent' and '%' in stripped else row['scale']


def _resolve(book, table, row):
    index = block(book, table, row)
    entry = FIELDS.get((book.series, table, index))
    if not entry:
        return None
    member, field = entry
    concept = CONCEPTS[index]
    if (not field.applies(point(row)) or row['unit'] != field.native_unit or row['scale'] != field.native_scale
            or concept.time_basis == 'snapshot' and isinstance(row['period'], tuple)
            or concept.time_basis == 'interval' and not isinstance(row['period'], tuple)):
        return None
    return member, concept


@lru_cache(maxsize=16384)
def _territory(series, name, notes, day, role):
    local = territory(series, name, notes)
    if local:
        name, role, start = local
        if start and day < date.fromisoformat('-'.join(reversed(start.split('.')))):
            return None
    return resolve_region(name, source=series, as_of=day, role=role).row_id or None


def evaluate(table, properties=(), languages=('ru', 'en'), use='regional', *, full=True):
    native = basis(table)
    verify(native)
    if not languages or set(languages) - {'ru', 'en'} or use not in ('source', 'regional', 'model_candidate'):
        raise StratboxValueError('statistics.invalid_selection')
    requested = tuple(dict.fromkeys((*properties, 'comparable'))) if full else tuple(properties)
    book = BOOKS[table.series]
    rows = native.rows
    roles = territory_roles(tuple(dict.fromkeys(map(label, rows))))
    mapped = tuple(_resolve(book, table.table, row) for row in rows)
    geographic = book.layout in ('R', 'X', 'F')
    def describe(data, rule):
        key = rule.property_id
        definitions = tuple(sorted({item[1].meaning_identity for item in mapped if item}))
        if key == 'names':
            definitions = tuple(sorted({item[1].display_identity(lang) for item in mapped if item
                                        for lang in languages}))
        options = {}
        if key == 'quantity':
            units = {(r['unit'], _scale(r), m[1].unit, m[1].scale)
                     for r, m in zip(rows, mapped) if m}
            inp, scale, out, target = next(iter(units)) if len(units) == 1 else ('row', 1, 'row', 1)
            options.update(input_unit=inp, input_scale=scale, output_unit=out, output_scale=target,
                           output_basis='standard')
        return dict(definition=fingerprint((rule.id, data.definition, definitions,
                                            use if key == 'comparable' else '')), **options)

    def produce(data, rule, deps):
        key = rule.property_id
        for i, (row, mapped_field) in enumerate(zip(rows, mapped)):
            day = point(row)
            if key == 'role':
                yield measure(data.table)
            elif key == 'aligned_date':
                yield (day - timedelta(days=1) if not isinstance(row['period'], tuple)
                       and day.day == 1 else day).isoformat()
            elif key == 'territory':
                title = label(row)
                notes = tuple(row.get('annotations', {}).get('source_territory_notes', '').splitlines())
                yield _territory(data.series, title, notes, day, roles.get(title, '')) if geographic else None
            elif key == 'comparable':
                yield (use in data.coverage.eligible_uses and not data.coverage.pending_controls
                       and (geographic or use == 'source') and all(values[i] is not None
                       for name, values in deps.items() if geographic or name != 'territory'))
            elif not mapped_field:
                yield None
            elif key == 'dimensions':
                axes = dict(mapped_field[0].dimension_values)
                if book.layout == 'X':
                    axes['activity'] = row['metric']
                elif book.layout == 'F':
                    from stratbox.domains.russia.cbr.methods.tables.statistics.districts import section
                    axes['activity'] = section(dict(row['dimensions'])['source_activity'])
                elif book.layout != 'R':
                    axes['component'] = label(row)
                    if book.code in ('C20', 'F09'):
                        axes.update(reviewed_axes(book.code, label(row), row))
                if isinstance(row['period'], tuple):
                    axes['interval'] = '/'.join(row['period'])
                yield axes
            elif key == 'indicator':
                yield mapped_field[1].id
            elif key == 'quantity':
                concept = mapped_field[1]
                yield convert(row['value'], row['unit'], _scale(row), concept.unit,
                              concept.scale) if row['value_status'] == 'reported' else None
            elif key == 'names':
                yield {lang: mapped_field[1].titles[lang] for lang in languages}
            else:
                raise StratboxValueError('statistics.unknown_rule')

    result = apply(table, RULES[table.series], requested, describe=describe, produce=produce)
    unresolved = tuple((row['coordinate'], prop) for prop, col in result.additions.items()
                       if geographic or prop != 'territory' for row, value in zip(rows, col)
                       if value is None or prop == 'comparable' and not value)
    cov = result.coverage
    gaps = (*cov.missing, *cov.unavailable, *cov.disputed, *cov.withheld, *cov.pending_controls)
    assessment = Assessment('complete' if cov.complete and not unresolved else 'partial',
                            tuple(sorted({prop for _, prop in unresolved})), cov.expected or (), cov.observed)
    return dict(dataset=result, assessment=assessment, applications=result.receipts, unresolved=unresolved, gaps=gaps)


def execute(inputs, settings, context, *, full=True):
    table = inputs['dataset']
    if table.series != settings.series_id:
        raise StratboxValueError('statistics.unknown_source')
    args = context.parameters
    return evaluate(table, args.get('properties', ()), args.get('languages', ('ru', 'en')),
                    args.get('use', 'regional'), full=full)


def standardise(inputs, settings, context):
    return execute(inputs, settings, context, full=False)
