"""FNS correspondence after extraction. Native columns are immutable under all eight procedures."""
from collections import Counter

from stratbox.domains.russia.fns.common.bindings import columns
from stratbox.domains.russia.fns.common.calendars import aligned, day
from stratbox.domains.russia.fns.common.indicators import INDICATORS, LEGAL, MEMBERS, SME, USES
from stratbox.domains.russia.fns.common.rules import RULES
from stratbox.domains.russia.fns.methods.records import native
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.harmonisation.evaluate import apply, convert
from stratbox.shared.errors import StratboxValueError


_CONCEPTS = {item.id: item for item in INDICATORS}


def _reference():
    from stratbox.shared.reference.geography._regional_data import registry_digest
    return registry_digest()


def _territories(table):
    from stratbox.shared.reference.geography._regional_match import resolve_region
    cache = {}
    actual = day(table.issue)
    for row in table.rows:
        key = row['region_code'], row['region_name'], row['level'], row['perimeter']
        if key not in cache:
            code, name, level, _ = key
            match = resolve_region(name, source=table.series, code=code if level == 0 else '',
                                   as_of=actual, role=('subject', 'district', 'country')[level])
            cache[key] = match.row_id
        yield cache[key]


def _comparable(table, deps, use):
    keys = [(deps['aligned_date'][i], deps['territory'][i], r['level'], r['perimeter'],
             deps['indicator'][i], tuple(sorted(deps['dimensions'][i].items())))
            for i, r in enumerate(table.rows)]
    multiplicity = Counter(keys)
    affected = set()
    if table.series == SME:
        from stratbox.domains.russia.fns.common.bindings import CHECKS
        groups = {}
        for record in (*table.rows, *table.semantics.get('control_rows', ())):
            region = record['level'], record['region_code'] or record['region_name'], record['perimeter']
            groups.setdefault(region, {})[record['member']] = record['value']
        for region, values in groups.items():
            for check in table.coverage.pending_controls:
                operands = CHECKS.get(check, ())
                if any(values.get(role) is None for role in operands):
                    affected.update((region, role) for role in operands)
    else:
        for record in table.semantics.get('controls', ()):
            if record.get('status') == 'conflict':
                affected.add((record.get('subject'), record.get('field')))
                if record.get('code') == 'partition':
                    affected.update((record.get('subject'), term[0]) for term in record['operands'])
    observed = set(table.coverage.observed)
    alternatives = set(table.semantics.get('revision_alternatives', ()))
    for i, row in enumerate(table.rows):
        region = row['level'], row['region_code'] or row['region_name'], row['perimeter']
        subject = (row['region_code'] + ':' if row['region_code'] else '') + row['region_name']
        blocked = (region, row['member']) in affected or (subject, row['metric']) in affected
        concept = _CONCEPTS[deps['indicator'][i]]
        yield bool(deps['territory'][i] and deps['aligned_date'][i] and deps['quantity'][i] is not None
                   and use in concept.allowed_uses and concept.measure_kind == 'stock'
                   and row['value_status'] == 'reported' and multiplicity[keys[i]] == 1
                   and not blocked and row['coordinate'] in observed
                   and (row['metric'], row['evidence_ref']) not in alternatives)


def evaluate(dataset, properties=(), languages=('ru', 'en'), use='regional', *, full=True):
    if getattr(dataset, 'history_membership', None) is not None:
        from stratbox.domains.russia.fns.methods.alignment.history import evaluate_history
        return evaluate_history(dataset, properties, languages, use, full=full)
    table = dataset if isinstance(dataset, StatisticalTable) else native(dataset)
    if table.series not in RULES or use not in USES or set(languages) - {'ru', 'en'}:
        raise StratboxValueError('statistics.invalid_selection')
    requested = tuple(properties) if properties else ()
    if full:
        requested = tuple(dict.fromkeys((*requested, 'comparable')))
    if not requested:
        raise StratboxValueError('statistics.invalid_selection')
    languages = tuple(sorted(set(languages)))
    actual = day(table.issue)
    dictionary = columns(table.series, table.issue)
    for row in table.rows:
        if (row['period'] != table.issue or dictionary.get(row['metric']) != (row['member'], row['alias'])
                or row['unit'] != 'count' or row['scale'] != 1
                or row['value'] is not None and (type(row['value']) is not int or row['value'] < 0)):
            raise StratboxValueError('statistics.invalid_row')
    members = {row['member']: MEMBERS[row['member']] for row in table.rows}
    concepts = {code: _CONCEPTS[member.indicator_id] for code, member in members.items()}

    def describe(data, rule):
        key = rule.property_id
        references = {}
        evidence = (rule.id, data.definition)
        if key == 'territory':
            references['geography'] = _reference()
        elif key == 'names':
            evidence = tuple((code, tuple((lang, member.titles[lang], member.short_titles[lang],
                        concepts[code].unit_titles[lang]) for lang in languages)) for code, member in members.items())
        elif key == 'comparable':
            evidence = (evidence, use)
        elif key == 'aligned_date':
            references['calendar'] = fingerprint((data.series, 'first.v1', actual, aligned(data.series, actual)))
        else:
            evidence = (evidence, tuple((key, concepts[key].meaning_identity, members[key].key) for key in members))
        options = dict(input_unit='count', output_unit='count', input_scale=1, output_scale=1,
                       output_basis='standard') if key == 'quantity' else {}
        return dict(definition=fingerprint(evidence), references=references, **options)

    def produce(data, rule, deps):
        key = rule.property_id
        if key == 'aligned_date':
            target = aligned(data.series, actual)
            return (target.isoformat() if target else None,) * len(data.rows)
        if key == 'territory':
            return _territories(data)
        if key == 'comparable':
            return _comparable(data, deps, use)
        if key == 'role':
            return (row['metric'] for row in data.rows)
        if key == 'dimensions':
            return (members[row['member']].dimension_values for row in data.rows)
        if key == 'indicator':
            return (members[row['member']].indicator_id for row in data.rows)
        if key == 'quantity':
            return (convert(row['value'], row['unit'], row['scale'], _CONCEPTS[concept].unit,
                            _CONCEPTS[concept].scale) if row['value_status'] == 'reported' else None
                    for row, concept in zip(data.rows, deps['indicator'], strict=True))
        if key == 'names':
            labels = {code: {lang: item.titles[lang] for lang in languages} for code, item in members.items()}
            return (labels[row['member']] for row in data.rows)
        raise StratboxValueError('statistics.unknown_rule')

    result = apply(table, RULES[table.series], requested, describe=describe, produce=produce)
    unresolved = tuple((row['coordinate'], prop) for prop, column in result.additions.items()
                       for row, value in zip(result.rows, column, strict=True)
                       if value is None or prop == 'comparable' and not value)
    cov = result.coverage
    gaps = (*cov.missing, *cov.unavailable, *cov.disputed, *cov.withheld, *cov.pending_controls)
    assessment = Assessment('complete' if cov.complete and not unresolved else 'partial',
                            tuple(sorted({prop for _, prop in unresolved})), cov.expected or (), cov.observed)
    return dict(dataset=result, assessment=assessment, applications=result.receipts, unresolved=unresolved, gaps=gaps)


def execute(inputs, settings, context, *, full):
    value = inputs['dataset']
    if value.source_id != settings.source_id:
        raise StratboxValueError('statistics.unknown_source')
    args = getattr(context, 'parameters', {})
    return evaluate(value, args.get('properties', ()), args.get('languages', ('ru', 'en')),
                    args.get('use', 'regional'), full=full)


def standardise(inputs, settings, context):
    return execute(inputs, settings, context, full=False)
