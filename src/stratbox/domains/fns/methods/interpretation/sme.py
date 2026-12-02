"""fns / methods / interpretation / sme."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from decimal import Decimal
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.fns.common.semantics import IDENTIFIERS
from stratbox.domains.fns.common.evidence import interpreted_use
from stratbox.domains.fns.common.dates import parse_day


def _integer(value):
    if type(value) is int and 0 <= value < 10**18:
        return value
    if isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]{0,17}", value):
        return int(value)
    raise StratboxValueError("fns.sme.nonnegative_integer_required")


def interpret_counters(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.source_id:
        raise StratboxValueError("fns.sme.source_mismatch")
    issue = inputs.get("issue") or tables.issue_id or getattr(context, "parameters", {}).get("as_of")
    if isinstance(issue, Mapping):
        if issue.get("source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.sme.issue_source_mismatch")
        issue = issue.get("as_of", issue.get("issue_id"))
    elif issue is not None and hasattr(issue, "issue_id"):
        if getattr(issue, "source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.sme.issue_source_mismatch")
        issue = issue.issue_id
    expected_day = parse_day(issue) if issue else None
    rows, findings, seen, present, levels = [], [], set(), set(), set()
    tokens = tables.metadata.get("tokens", {})
    material_id = tables.material.identity.sha256 if tables.material else "unretained"
    observed_days = set()
    methodology_identity = fingerprint(("reviewed_sme_counter_map", settings))
    definitions = {field: fingerprint((settings.source_id, field, "stock", "count"))
        for field in settings.counters}
    for ordinal, record in enumerate(tables.tables):
        context.checkpoint()
        source_day = record.get("stat_date")
        if not isinstance(source_day, str) or not re.fullmatch(r"\d{2}\.\d{2}\.20\d{2} 00:00:00", source_day):
            raise StratboxValueError("fns.sme.source_date_format_changed")
        day = parse_day(source_day[:10])
        observed_days.add(day)
        if expected_day is not None and day != expected_day:
            raise StratboxValueError("fns.sme.source_date_mismatch")
        level, label = record.get("cnt_level"), record.get("cnt_name")
        if type(level) is not int or level not in {0, 1, 2} or not isinstance(label, str) or not label.strip():
            raise StratboxValueError("fns.sme.geography_invalid")
        subject = record.get("ssrf") if level == 0 else label
        if not isinstance(subject, str) or not subject or level == 0 and not re.fullmatch(r"[0-9]{1,3}", subject):
            raise StratboxValueError("fns.sme.geography_code_invalid")
        if (level, subject) in seen:
            raise StratboxValueError("fns.sme.duplicate_geography")
        seen.add((level, subject))
        levels.add(level)
        values = {field: _integer(record[field]) for field in settings.counters if field in record}
        for total, parts in (("cnt_total", ("cnt_ul_total", "cnt_ip_total")),
            ("cnt_ul_total", ("cnt_ul_micro", "cnt_ul_mini", "cnt_ul_normal")),
            ("cnt_ip_total", ("cnt_ip_micro", "cnt_ip_mini", "cnt_ip_normal"))):
            if total in values and all(part in values for part in parts) and values[total] != sum(values[part] for part in parts):
                raise StratboxValueError("fns.sme.counter_total_inconsistent")
        missing = set(settings.counters) - values.keys()
        findings.extend("fns.sme.counter_missing:" + field for field in sorted(missing))
        findings.extend("fns.sme.unmapped_field:" + field for field in sorted(set(record) - IDENTIFIERS - set(settings.counters)))
        namespace, perimeter = {
            0: ("fns.ssrf", "published_subject"),
            1: ("fns.sme.federal_district", "published_federal_district"),
            2: ("fns.sme.country", "published_national"),
        }[level]
        reference_identity = fingerprint((namespace, subject, label))
        for field, value in values.items():
            present.add(field)
            raw = tokens.get((ordinal, field))
            if raw is None:
                raw = str(record[field])
            rows.append({"metric": field, "subject": subject, "subject_namespace": namespace,
                "published_label": label, "geographic_level": level,
                "period": day.isoformat(), "period_kind": "as_of", "frequency": "monthly",
                "measure_kind": "stock", "unit": "count", "scale": Decimal(1),
                "perimeter": perimeter, "value": value, "value_status": "reported",
                "dimensions": (),
                "definition_identity": definitions[field],
                "methodology_identity": methodology_identity,
                "reference_identity": reference_identity,
                "raw_token": raw, "evidence_ref": f"sha256:{material_id}#json:{ordinal}:{field}"})
    if len(observed_days) != 1:
        raise StratboxValueError("fns.sme.mixed_observation_dates")
    if levels != {0, 1, 2}:
        findings.append("fns.sme.geographic_levels_partial")
    assessment = Assessment("partial" if findings else "complete", tuple(dict.fromkeys(findings)),
        settings.counters, tuple(field for field in settings.counters if field in present))
    day = next(iter(observed_days))
    dataset = SourceDataset(settings.source_id, tuple(rows),
        {"grain": ("subject_namespace", "subject", "metric", "period", "perimeter"),
         "period_model": "stock_at_published_stat_date", "physical_fields_retained": True},
        day.isoformat(), (tables.material.identity,) if tables.material else (), assessment,
        source_uses=interpreted_use(tables, settings.source_id, day.isoformat(),
            tuple(sorted({tuple(sorted((key, type(value).__name__) for key, value in record.items()))
                for record in tables.tables})), settings))
    return {"dataset": dataset, "assessment": assessment}
