"""frank rg / methods / publications / recognition."""
from __future__ import annotations
from stratbox.domains.russia.frank_rg.common.naming import _canonical_period, _date_period, _matches, _supplier_name, _week_period, normalize_file_name, normalize_label_text
from stratbox.domains.russia.frank_rg.common.recognition import RULES


def recognize(filename, rules=RULES):
    stem, dot, extension = filename.rpartition(".")
    format = extension.casefold() if dot else ""
    stem = stem if dot else filename
    canonical = _canonical_period(stem)
    if canonical:
        label, periodicity, period = canonical
        candidates = [rule for rule in rules if rule.periodicity == periodicity
            and normalize_label_text(rule.canonical_label) == normalize_label_text(label)]
    elif _supplier_name(stem):
        normalized = normalize_file_name(stem)
        candidates = [rule for rule in rules if _matches(normalized, rule)]
        if candidates:
            priority = min(rule.priority for rule in candidates)
            candidates = [rule for rule in candidates if rule.priority == priority]
            period = _week_period(normalized) if candidates[0].periodicity == "month_week" else _date_period(normalized)
        else:
            period = None
    else:
        candidates, period = [], None
    if len(candidates) != 1:
        return None, None, format, "identity_conflict" if candidates else "unclassified"
    rule = candidates[0]
    if period is None:
        return rule, None, format, "publication_period_unresolved"
    if format not in {"xlsx", "xlsm", "xls", "xlsb"}:
        return rule, period, format, "unsupported_format"
    if rule.min_period_date and period.snapshot_date < rule.min_period_date:
        return rule, period, format, "period_before_reviewed_name_scope"
    return rule, period, format, None
