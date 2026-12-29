"""Methods views industries."""
from stratbox.shared.errors import StratboxValueError
from collections import defaultdict
from stratbox.domains.russia.cbr.methods.rendering.industries import _ORDER


def prepare(rows, parameters=None):
    parameters = parameters or {}
    policy = parameters.get("geography_policy", "strict")
    if policy not in {"strict", "latest", "as_of"}:
        raise StratboxValueError("cbr.product_geography_policy_invalid")
    edition = parameters.get("geography_date")
    if policy == "as_of":
        from datetime import date
        edition = date.fromisoformat(str(edition)).isoformat()
    include_metadata = parameters.get("include_metadata", False)
    if type(include_metadata) is not bool:
        raise StratboxValueError("cbr.product_include_metadata_boolean_required")
    geography, periods = {}, {}
    for row in rows:
        reporting_date = row["reporting_date"]
        period = row["reference_period"]
        if periods.setdefault(reporting_date, period) != period:
            raise StratboxValueError("cbr.product_industry_period_conflict")
        key = row["subject"], reporting_date
        descriptor = (row["subject_label"], row["subject_kind"], row["subject_parent"], row["subject_order"])
        if key in geography and geography[key] != descriptor:
            raise StratboxValueError("cbr.product_industry_geography_conflict")
        geography[key] = descriptor
    display = {}
    by_subject = defaultdict(list)
    for (subject, day), descriptor in geography.items():
        by_subject[subject].append((day, descriptor))
    for subject, descriptors in by_subject.items():
        observed = sorted(descriptors)
        if policy == "strict" and len({descriptor for _, descriptor in observed}) != 1:
            raise StratboxValueError("cbr.product_industry_geography_conflict")
        eligible = [(day, descriptor) for day, descriptor in observed if policy != "as_of" or day <= edition]
        if not eligible:
            raise StratboxValueError("cbr.product_geography_edition_unavailable")
        display[subject] = eligible[-1][1]
    metrics = {row["metric"] for row in rows}
    if len(metrics) != 1:
        raise StratboxValueError("cbr.product_single_industry_required")
    metric = next(iter(metrics))
    dates = tuple(sorted(periods))
    labels = {row["metric_label"] for row in rows}
    if len(labels) != 1:
        raise StratboxValueError("cbr.product_industry_label_conflict")
    name = next(iter(labels))
    groups = defaultdict(list)
    for row in rows:
        dimensions = dict(row["dimensions"])
        groups[(dimensions["measure"], dimensions["currency_scope"])].append(row)
    measures = {key[0] for key in groups}
    flow = measures == {"new_loans"}
    expected = {(measure, currency) for measure, currency, _ in _ORDER
        if (measure == "new_loans") == flow}
    if set(groups) != expected:
        raise StratboxValueError("cbr.product_industry_sheet_set_incomplete")
    sheets = []
    for measure, currency, sheet_name in _ORDER:
        if (measure, currency) not in groups:
            continue
        selected = groups[(measure, currency)]
        subjects = {}
        values = {}
        for row in selected:
            subject = row["subject"]
            subjects[subject] = display[subject]
            key = subject, row["reporting_date"]
            if key in values:
                raise StratboxValueError("cbr.product_industry_duplicate")
            values[key] = row.get("value")
        ordered = sorted(subjects, key=lambda subject: (subjects[subject][3], subject))
        matrix = tuple((subject, *subjects[subject][:3], *(values.get((subject, day)) for day in dates)) for subject in ordered)
        sheets.append((sheet_name, measure, currency, matrix))
    return {"kind": "prepared_industry", "metric": metric, "name": name, "dates": dates,
        "flow": flow, "sheets": tuple(sheets), "periods": tuple(periods[day] for day in dates),
        "geography_policy": policy, "geography_date": edition,
        "geography_history": tuple((subject, day, *descriptor) for (subject, day), descriptor in sorted(geography.items())),
        "include_metadata": include_metadata}
