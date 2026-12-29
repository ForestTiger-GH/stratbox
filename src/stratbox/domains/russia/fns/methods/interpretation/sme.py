"""fns / methods / interpretation / sme."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from decimal import Decimal
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.russia.fns.common.semantics import IDENTIFIERS
from stratbox.domains.russia.fns.common.evidence import interpreted_use
from stratbox.domains.russia.fns.common.dates import parse_day
from stratbox.domains.russia.fns.methods.validation.sme import reconcile
from stratbox.domains.russia.fns.common.bindings import CHECKS
from stratbox.domains.russia.fns.common.publications import SME_PUBLICATION
from stratbox.domains.russia.fns.common.selection import native_roles, selection


def _integer(value):
    if type(value) is int and 0 <= value < 10**18:
        return value
    if isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]{0,17}", value):
        return int(value)
    raise StratboxValueError("fns.sme.nonnegative_integer_required")


_CHECKS = {'cnt_ul_total': 'Q1', 'cnt_ip_total': 'Q2', 'cnt_total': 'Q3', 'total_from_six': 'Q4'}
_PERIMETERS = {
    0: ("fns.ssrf", "published_subject"),
    1: ("fns.sme.federal_district", "published_federal_district"),
    2: ("fns.sme.country", "published_national"),
}


def _mask(settings, parameters, tables, day):
    fields, scope = selection(parameters, tables.metadata)
    roles = native_roles(settings.source_id, fields, scope, day)
    selected = set(roles or settings.counters)
    explicit = set(scope.controls) if scope else set()
    if selected - set(settings.counters) or explicit - CHECKS.keys():
        raise StratboxValueError('statistics.invalid_selection')
    counter = {f'M{index:02}': key for index, key in enumerate(settings.counters, 1)}
    groups = {key: {counter[name] for name in names} for key, names in CHECKS.items()}
    checks = explicit | {key for key, values in groups.items() if values <= selected}
    # R4 proves the grand total from six size components independently of subtotals.
    if selected != groups['Q4']:
        checks.update(key for key in ('Q1', 'Q2') if selected & groups[key])
    if 'cnt_total' in selected:
        checks.add('Q4')
    needed = selected.union(*(groups[key] for key in checks))
    dimensions = scope.dimensions if scope else {}
    level = dimensions.get('geographic_level', dimensions.get('level'))
    if level is not None and level not in ('0', '1', '2'):
        raise StratboxValueError('statistics.invalid_selection')
    levels = set(_PERIMETERS) if level is None else {int(level)}
    return (tuple(field for field in settings.counters if field in selected),
            tuple(field for field in settings.counters if field in needed - selected),
            checks, levels)


def _identity(record):
    level = record.get('cnt_level')
    if type(level) is not int or level not in _PERIMETERS:
        raise StratboxValueError("fns.sme.geography_invalid")
    # The reviewed register label has priority. The shorter name stays available as evidence.
    primary, alias = record.get('cnt_name'), record.get('name')
    for candidate in (primary, alias):
        if candidate is not None and not isinstance(candidate, str):
            raise StratboxValueError("fns.sme.geography_invalid")
    label = primary or alias
    if not label or not label.strip():
        raise StratboxValueError("fns.sme.geography_invalid")
    subject = record.get("ssrf") if level == 0 else label
    if not isinstance(subject, str) or not subject or level == 0 and not re.fullmatch(r"[0-9]{1,3}", subject):
        raise StratboxValueError("fns.sme.geography_code_invalid")
    return level, subject, label


def _observation_date(record):
    value = record.get('stat_date')
    if not isinstance(value, str) or not re.fullmatch(r"\d{2}\.\d{2}\.20\d{2} 00:00:00", value):
        raise StratboxValueError("fns.sme.source_date_format_changed")
    day = parse_day(value[:10])
    if not SME_PUBLICATION.accepts(day):
        raise StratboxValueError("fns.sme.source_date_mismatch")
    return day


def _checked(values, protected, requested, subject, level):
    for check in reconcile(values, protected=protected):
        code = _CHECKS.get(check.identity)
        if code not in requested:
            continue
        if check.status == 'conflict':
            raise StratboxValueError("fns.sme.counter_total_inconsistent")
        status = check.status
        # A diagnostic reconstruction cannot independently verify a reported subtotal.
        if code == 'Q3' and any(origin != 'published' for _, _, origin in check.operands):
            status = 'unverified'
        yield {'code': code, 'field': check.target, 'subject': subject, 'level': level,
               'status': status, 'expected': check.candidate, 'actual': check.published,
               'operands': check.operands}


def interpret_counters(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.source_id:
        raise StratboxValueError("fns.sme.source_mismatch")
    parameters = getattr(context, 'parameters', {})
    issue = inputs.get("issue")
    if isinstance(issue, Mapping):
        if issue.get("source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.sme.issue_source_mismatch")
        issue_values = issue.get("as_of"), issue.get("issue_id")
    else:
        if getattr(issue, "source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.sme.issue_source_mismatch")
        issue_values = (getattr(issue, 'issue_id', issue),)
    if not tables.tables:
        raise StratboxValueError("fns.sme.mixed_observation_dates")
    day = _observation_date(tables.tables[0])
    claims = (*issue_values, tables.issue_id, tables.metadata.get('as_of'),
              parameters.get('issue_id'), parameters.get('as_of'))
    if any(parse_day(value) != day for value in claims if value):
        raise StratboxValueError("fns.sme.source_date_mismatch")
    selected, support, checks, expected_levels = _mask(settings, parameters, tables, day)
    rows, supplemental, findings, controls, gaps = [], [], [], [], []
    seen, present, levels, extras = set(), set(), set(), set()
    # A key deliberately skipped by the numerical mask is not structural absence.
    # Record presence only, without interpreting unrelated or withheld counters.
    skipped_totals = {'cnt_ul_total', 'cnt_ip_total'} - set(selected) - set(support)
    present_totals = set()
    tokens = tables.metadata.get("tokens", {})
    material_id = tables.material.identity.sha256 if tables.material else "unretained"
    methodology_identity = fingerprint(("reviewed_sme_counter_map", settings))
    definitions = {field: fingerprint((settings.source_id, field, "stock", "count"))
                   for field in (*selected, *support)}
    for ordinal, record in enumerate(tables.tables):
        context.checkpoint()
        if ordinal and _observation_date(record) != day:
            raise StratboxValueError("fns.sme.mixed_observation_dates")
        level, subject, label = _identity(record)
        if (level, subject) in seen:
            raise StratboxValueError("fns.sme.duplicate_geography")
        seen.add((level, subject))
        levels.add(level)
        extras.update(set(record) - IDENTIFIERS - set(settings.counters))
        if record.get('cnt_name') and record.get('name') and record['cnt_name'] != record['name']:
            findings.append('fns.sme.geography_alias_differs')
        if level not in expected_levels:
            continue
        if level == 0:
            present_totals.update(skipped_totals.intersection(record))
        namespace, perimeter = _PERIMETERS[level]
        reference_identity = fingerprint((namespace, subject, label))
        values, protected = {}, set()
        for field in (*selected, *support):
            value = record.get(field)
            locator = f"sha256:{material_id}#json:{ordinal}:{field}"
            if field not in record or value in (None, '', '-', '...', '…', 'x', 'х'):
                if field not in record:
                    status = 'absent'
                else:
                    status = 'missing' if value in (None, '') else 'withheld'
                    protected.add(field)
                findings.append("fns.sme.counter_missing:" + field)
                raw = None if field not in record else 'null' if value is None else value
                gaps.append({'field': field, 'subject': subject, 'level': level,
                             'status': status, 'raw_token': raw, 'evidence_ref': locator})
                continue
            values[field] = _integer(value)
            if field in selected:
                present.add(field)
            raw = tokens.get((ordinal, field), str(value))
            row = {"metric": field, "subject": subject, "subject_namespace": namespace,
                "published_label": label, "geographic_level": level,
                "cnt_name": record.get("cnt_name"), "name": record.get("name"),
                "period": day.isoformat(), "period_kind": "as_of", "frequency": "monthly",
                "measure_kind": "stock", "unit": "count", "scale": Decimal(1),
                "perimeter": perimeter, "value": values[field], "value_status": "reported",
                "dimensions": (), "definition_identity": definitions[field],
                "methodology_identity": methodology_identity,
                "reference_identity": reference_identity, "source_row": ordinal,
                "raw_token": raw, "evidence_ref": locator}
            (rows if field in selected else supplemental).append(row)
        controls.extend(_checked(values, protected, checks, subject, level))
    if not expected_levels <= levels:
        findings.append("fns.sme.geographic_levels_partial")
    findings.extend("fns.sme.unmapped_field:" + field for field in sorted(extras))
    source_fields = tuple(field for field in selected if field in present)
    coverage = {'published_levels': tuple(sorted(levels)), 'selected_levels': tuple(sorted(expected_levels)),
                'unmapped_fields': tuple(sorted(extras)), 'checks': tuple(sorted(checks)),
                'omitted_subtotals_present': tuple(sorted(present_totals)),
                'selected_complete': expected_levels <= levels and not any(g['field'] in selected for g in gaps)}
    assessment = Assessment("partial" if findings else "complete", tuple(dict.fromkeys(findings)),
                            selected, source_fields)
    dataset = SourceDataset(settings.source_id, tuple(rows),
        {"grain": ("subject_namespace", "subject", "metric", "period", "perimeter"),
         "period_model": "stock_at_published_stat_date", "physical_fields_retained": True,
         "release_schema": "fns.sme.counters.v1", "layout": "register",
         "selected_fields": selected, "source_fields": source_fields,
         "control_fields": support, "control_rows": tuple(supplemental),
         "coverage": coverage, "controls": tuple(controls), "gaps": tuple(gaps)},
        day.isoformat(), (tables.material.identity,) if tables.material else (), assessment,
        source_uses=interpreted_use(tables, settings.source_id, day.isoformat(),
            tuple(sorted({tuple(sorted((key, type(value).__name__) for key, value in record.items()))
                for record in tables.tables})), settings))
    return {"dataset": dataset, "assessment": assessment}
