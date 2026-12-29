"""Limited arithmetic for identified 134 and 803 fields, independent of financial models."""
from datetime import date
from decimal import Decimal, localcontext

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset


# These six positive/negative pairs are explicitly enumerated by the 134 format.
_PAIRS = {f"U{code}.{suffix}": (code, sign)
          for code in ("104.2.2", "106.1.2", "111.1.2", "112.2.2", "203.2.2", "207.1.2")
          for suffix, sign in ((1, "plus"), (2, "minus"))}
_SERIES = {"cbr.reporting_forms.f134": "134", "cbr.reporting_forms.f803": "803"}


def _operand(row, form, issue):
    code, measure = row["source_code"], row["measure"]
    flow = form == "803"
    namespace = "cbr.banking_group.registration" if flow else "cbr.bank.registration"
    if (row["form"] != form or row["reporting_date"] != issue or row["source_dataset"] != "published_fields"
            or row["metric"] != f"cbr.forms.{form}.published_fields.{code}.{measure}"
            or row["measure_kind"] != ("flow" if flow else "stock")
            or row["subject_namespace"] != namespace or not row["subject"].isdecimal()
            or int(row["subject"]) <= 0 or not row["evidence_ref"]
            or row["perimeter"] != ("consolidated_group" if flow else "credit_institution")
            or not row["unit"] or not isinstance(row["scale"], Decimal)
            or not row["scale"].is_finite() or row["scale"] <= 0):
        raise ValueError("forms.unqualified_adjustment")
    if flow:
        if (row["period_kind"] != "interval" or not isinstance(row["period"], tuple)
                or len(row["period"]) != 2 or len(code.split(":")) != 2 or not all(code.split(":"))
                or measure not in ("KORR_P", "KORR_M", "VSEGO")):
            raise ValueError("forms.unqualified_adjustment")
        start, end = map(date.fromisoformat, row["period"])
        if not start <= end < date.fromisoformat(issue):
            raise ValueError("forms.unqualified_adjustment")
        return (code, "plus" if measure == "KORR_P" else "minus") if measure != "VSEGO" else None
    if row["period_kind"] != "as_of" or row["period"] != issue or measure != "C3":
        raise ValueError("forms.unqualified_adjustment")
    return _PAIRS.get(code)


def net_adjustments(dataset, *, negative_values):
    """Compute one field-pair difference with an explicit convention for the negative column."""
    if type(dataset) is not SourceDataset or dataset.source_id not in _SERIES:
        raise ValueError("forms.published_fields_required")
    if negative_values not in ("magnitudes", "signed"):
        raise ValueError("forms.adjustment_sign_required")
    form = _SERIES[dataset.source_id]
    issue = dataset.issue_id
    date.fromisoformat(issue)
    pairs = {}
    for row in dataset.rows:
        pair = _operand(row, form, issue)
        if pair is None:
            continue
        key, sign = pair
        group = pairs.setdefault((row["subject"], key), {})
        if sign in group:
            raise ValueError("forms.duplicate_adjustment")
        group[sign] = row
    if not pairs:
        raise ValueError("forms.adjustment_pairs_missing")
    output, incomplete = [], False
    for (subject, code), group in sorted(pairs.items()):
        source = next(iter(group.values()))
        fields = ("period", "period_kind", "perimeter", "unit", "scale")
        if any(row[k] != source[k] for row in group.values() for k in fields):
            raise ValueError("forms.adjustment_axes_conflict")
        terms = {}
        for sign, row in group.items():
            value = row["value"]
            if row["value_status"] in ("missing", "blank", "dash") and value is None:
                continue
            if (row["value_status"] != "reported" or not isinstance(value, Decimal) or not value.is_finite()
                    or abs(value) >= Decimal("1e16") or value != value.to_integral_value()):
                raise ValueError("forms.invalid_adjustment_operand")
            positive = sign == "plus" or negative_values == "magnitudes"
            if (positive and value < 0) or (not positive and value > 0):
                raise ValueError("forms.adjustment_sign_conflict")
            terms[sign] = value
        value = None
        if len(terms) == 2:
            with localcontext() as ctx:
                ctx.prec = 40
                value = terms["plus"] - abs(terms["minus"])
        else:
            incomplete = True
        refs = tuple(group[s]["evidence_ref"] for s in ("plus", "minus") if s in group)
        output.append(dict(form=form, reporting_date=issue, source_code=code, subject=subject,
            subject_namespace=source["subject_namespace"], measure_kind=source["measure_kind"],
            metric=f"cbr.forms.{form}.net_adjustment.{code}", measure="net_adjustment",
            value=value, value_status="missing" if value is None else "derived",
            evidence_ref=fingerprint((negative_values, refs)), operands=refs,
            **{name: source[name] for name in fields}))
    findings = (*dataset.assessment.findings, *(("forms.adjustment_operands_missing",) if incomplete else ()))
    assessment = Assessment("partial" if incomplete or not dataset.assessment.complete else "complete",
                            findings, qualifications=frozenset({"field_arithmetic_only"}))
    return DerivedDataset(dataset.source_id, tuple(output),
        {"calculation": "net_adjustment", "form": form, "negative_values": negative_values}, issue,
        (*dataset.lineage, dataset.identity, fingerprint((form, negative_values, _PAIRS))),
        assessment, source_uses=dataset.source_uses)
