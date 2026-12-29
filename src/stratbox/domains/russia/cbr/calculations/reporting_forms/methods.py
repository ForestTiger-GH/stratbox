"""Evaluate reviewed financial models on retained, semantically admitted observations."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from datetime import date
from decimal import Decimal
from importlib import import_module
from importlib.resources import files

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.identity import ByteIdentity

SUPPORTED_FORMS = frozenset({"101", "102", "123", "135", "802", "805"})


def _admit(row, settings, spec, channels):
    """Retained values require the same scientific admission as fresh source rows."""
    if row.get("form") != settings.code or row.get("value_status") not in {"reported", "blank", "dash", "missing"}:
        raise StratboxValueError("cbr.form_model_input_unqualified")
    day = row.get("reporting_date")
    try:
        issued = date.fromisoformat(day)
    except (TypeError, ValueError):
        raise StratboxValueError("cbr.form_model_reporting_date_required") from None
    code, measure = str(row.get("source_code", "")), str(row.get("measure", ""))
    if not code or measure not in channels:
        raise StratboxValueError("cbr.form_model_measure_unqualified")
    expected_metric = f"cbr.forms.{settings.code}.{spec.dataset}.{code}.{measure}"
    if row.get("source_dataset") != spec.dataset or row.get("source_metric", row.get("metric")) != expected_metric:
        raise StratboxValueError("cbr.form_model_metric_unreviewed")
    ratio = settings.code in {"135", "805"}
    if row.get("unit") != ("percent" if ratio else settings.unit) or row.get("scale") != (Decimal(1) if ratio else settings.scale):
        raise StratboxValueError("cbr.form_model_metric_unreviewed")
    if row.get("measure_kind") != ("ratio" if ratio else "flow" if settings.code == "102" else "stock"):
        raise StratboxValueError("cbr.form_model_quantity_invalid")
    namespace = row.get("source_subject_namespace", row.get("subject_namespace"))
    permitted = {"cbr.banking_group.registration"} if settings.code == "802" else (
        {"cbr.banking_group.registration", "cbr.bank.registration"} if settings.code == "805" else {"cbr.bank.registration"})
    if namespace not in permitted or row.get("subject_namespace") not in {namespace, "canonical"}:
        raise StratboxValueError("cbr.form_model_subject_namespace_invalid")
    raw_subject = str(row.get("source_subject", row.get("subject", "")))
    if not raw_subject.isdecimal() or not int(raw_subject):
        raise StratboxValueError("cbr.form_model_subject_invalid")
    perimeter = "consolidated_group" if namespace == "cbr.banking_group.registration" else "credit_institution"
    if row.get("perimeter") != perimeter:
        raise StratboxValueError("cbr.form_model_perimeter_invalid")
    period = row.get("period")
    if settings.code == "102":
        if row.get("period_kind") != "interval" or not isinstance(period, tuple) or len(period) != 2:
            raise StratboxValueError("cbr.form_model_flow_period_invalid")
        try:
            start, end = map(date.fromisoformat, period)
        except (TypeError, ValueError):
            raise StratboxValueError("cbr.form_model_flow_period_invalid") from None
        if start > end or end >= issued:
            raise StratboxValueError("cbr.form_model_flow_period_invalid")
    elif row.get("period_kind") != "as_of" or period != day:
        raise StratboxValueError("cbr.form_model_stock_period_invalid")
    extras = dict(row.get("dimensions", ()))
    if settings.code == "101" and (not extras.get("PLAN") or not extras.get("A_P")):
        raise StratboxValueError("cbr.form_model_account_plan_missing")
    if not row.get("evidence_ref"):
        raise StratboxValueError("cbr.form_model_evidence_missing")
    numeric = row.get("value")
    if (row["value_status"] == "reported") != (numeric is not None):
        raise StratboxValueError("cbr.form_model_value_status_invalid")
    if numeric is not None and (not isinstance(numeric, (Decimal, int)) or not Decimal(numeric).is_finite()):
        raise StratboxValueError("cbr.form_model_value_invalid")
    return day, raw_subject, code, measure, extras


def calculate(inputs, settings, context):
    import pandas as pd
    from stratbox.domains.russia.cbr.calculations.reporting_forms.model import parse_form_model
    from stratbox.domains.russia.cbr.calculations.reporting_forms.formula import build_formula_long
    from stratbox.domains.russia.cbr.calculations.reporting_forms.direct_form import build_direct_long
    from stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.schema import DirectDatasetSpec

    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.series_id:
        raise StratboxValueError("cbr.form_model_dataset_mismatch")
    if settings.code not in SUPPORTED_FORMS:
        raise StratboxValueError("cbr.form_financial_model_requires_publisher_evidence")
    spec = import_module("stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.form" + settings.code).DEFAULT_SPEC
    channels = {**spec.measure_fields, **spec.optional_measure_fields} if isinstance(spec, DirectDatasetSpec) else {"VALUE": ()}
    from stratbox.domains.russia.cbr.common.subjects import subject_choices, select_subject_rows
    # The reviewed chapter-A formulas operate on the closing total only.
    operands = dataset.rows
    if settings.code == "101":
        from stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.accounts import AXES
        if any(row.get("form") != "101" or row.get("measure") not in AXES for row in operands):
            raise StratboxValueError("cbr.form_model_measure_unqualified")
        operands = tuple(row for row in operands if row["measure"] == "VALUE"
                         and dict(row.get("dimensions", ())).get("PLAN") not in {"Д", "D"})
        if any(row.get("movement", "closing") != "closing" or row.get("currency_basis", "total") != "total"
               for row in operands):
            raise StratboxValueError("cbr.form_model_quantity_invalid")
    # Validate the supplied source scope before selecting independent subjects.
    for row in operands:
        _admit(row, settings, spec, channels)
    choices = subject_choices(operands, context.parameters)
    selected_rows, missing_subjects = select_subject_rows(operands, choices)
    accepted, axes = {}, {}
    for row in selected_rows:
        context.checkpoint()
        day, subject, code, measure, extras = _admit(row, settings, spec, channels)
        namespace = row.get("source_subject_namespace", row["subject_namespace"])
        plan, side = extras.get("PLAN"), extras.get("A_P")
        if settings.code == "101":
            if side not in ("1", "2"):
                raise StratboxValueError("cbr.form_model_account_side_invalid")
            plan = "А" if plan.upper() in ("А", "A") else plan
        key = day, namespace, subject, spec.normalize_account(code) if plan else code, plan, side
        values = accepted.setdefault(key, {})
        if measure in values:
            raise StratboxValueError("cbr.form_model_duplicate_variable")
        values[measure] = row.get("value")
        axis_key = day, namespace, subject
        previous = axes.setdefault(axis_key, row)
        axis_fields = ("subject", "subject_namespace", "source_subject", "source_subject_namespace", "period", "period_kind", "perimeter")
        if any(previous.get(name) != row.get(name) for name in axis_fields):
            raise StratboxValueError("cbr.form_model_axes_conflict")
    if not accepted:
        raise StratboxValueError("cbr.form_model_inputs_empty")
    formula_bytes = files("stratbox.domains.russia.cbr.calculations.reporting_forms.models").joinpath("form" + settings.code + ".csv").read_bytes()
    model = parse_form_model(formula_bytes, settings.code)
    output = []
    for day, namespace in sorted({key[:2] for key in accepted}):
        source = []
        for (observed, source_namespace, subject, code, plan, side), values in accepted.items():
            if (observed, source_namespace) != (day, namespace):
                continue
            mandatory = set(spec.measure_fields) if isinstance(spec, DirectDatasetSpec) else {"VALUE"}
            if not mandatory <= values.keys():
                raise StratboxValueError("cbr.form_model_channels_incomplete")
            source.append({"REGN": subject, "CODE": code, **values,
                **({"PLAN": plan} if plan is not None else {}), **({"SIDE": side} if side is not None else {})})
        subjects = sorted((subject for observed, source_namespace, subject in axes if (observed, source_namespace) == (day, namespace)),
            key=lambda subject: (axes[(day, namespace, subject)].get("subject_order", 0), subject))
        banks = pd.DataFrame([(str(axes[(day, namespace, value)].get("subject_label", value)), value, ordinal)
            for ordinal, value in enumerate(subjects, 1)], columns=["bank", "regn", "sort"])
        snapshots = [(date.fromisoformat(day).strftime("%d.%m.%Y"), pd.DataFrame(source, dtype=object))]
        if isinstance(spec, DirectDatasetSpec):
            long, order = build_direct_long(date_raw_list=snapshots, banks_df=banks, model_df=model, spec=spec)
        else:
            long, order = build_formula_long(snapshots, banks, model, spec)
        for item in long.to_dict("records"):
            original = axes[(day, namespace, str(item["REGN"]))]
            value = item["Значение"]
            missing = value is None or value == "" or value != value
            unit = item["Единица"]
            output.append({"metric": str(item["IndicatorId"]), "subject": original["subject"],
                "subject_namespace": original["subject_namespace"], "period": original["period"],
                "period_kind": original["period_kind"], "measure_kind": "ratio" if unit == "percent" else original["measure_kind"],
                "unit": "RUB" if unit == "thousand_rub" else unit,
                "scale": Decimal(1000) if unit == "thousand_rub" else Decimal(1),
                "perimeter": original["perimeter"], "value": None if missing else Decimal(str(value)),
                "value_status": "missing" if missing else "derived", "raw_token": None,
                "evidence_ref": f"cbr.form_model:{settings.code}/{day}/{item['REGN']}/{item['IndicatorId']}",
                "name": str(item["Показатель"]), "form": settings.code, "order": order.get(str(item["IndicatorId"])),
                "reporting_date": day, "source_code": str(item["Код"]), "source_dataset": spec.dataset,
                "measure": str(item["Measure"]), "section": str(item["Раздел"]), "model_unit": unit,
                "subject_label": str(item["Банк"]), "subject_order": original.get("subject_order", 0),
                **({"subject_reference": original["subject_reference"]} if original.get("subject_reference") else {}),
                **{name: original[name] for name in ("source_subject", "source_subject_namespace") if name in original}})
    if choices is not None:
        output.sort(key=lambda row: (row["subject_order"], row["reporting_date"],
            row.get("order") is None, row.get("order") or 0, row["metric"]))
    missing = any(row["value"] is None for row in output)
    assessment = Assessment('partial' if missing or missing_subjects or not dataset.assessment.complete else 'complete',
        tuple(dict.fromkeys((*dataset.assessment.findings,
            *(('cbr.form_model_missing_operands',) if missing else ()),
            *(('cbr.selected_subject_not_observed:' + namespace + ':' + subject) for namespace, subject in missing_subjects)))),
        qualifications=dataset.assessment.qualifications | frozenset({'derived_coordinates'}))
    result = DerivedDataset(settings.series_id, tuple(output), {"calculation": "financial_formulas", "form": settings.code},
        dataset.issue_id, (*dataset.lineage, dataset.identity, ByteIdentity.of(formula_bytes), fingerprint(choices)), assessment,
        source_uses=dataset.source_uses)
    qualify = getattr(context, 'qualify', None)
    accepted = getattr(context, 'accepted_input', None)
    if qualify is not None and accepted is not None and accepted('dataset') is not None:
        from stratbox.shared.data.qualifications import QualificationAssessment, QualificationFinding, ScopeRef
        scientific_authority = getattr(context, 'scientific_inputs_qualified', None)
        qualified_input = scientific_authority is not None and scientific_authority()
        outcome = 'pass' if assessment.complete and qualified_input else 'unknown'
        findings = (
            *((QualificationFinding('selected_model_operands', 'unknown', 'cbr.form_model_missing_operands'),)
                if not assessment.complete else ()),
            *((QualificationFinding('scientific_operand_authority', 'unknown', 'qualification.authority_required'),)
                if not qualified_input else ()),
        )
        evaluation = QualificationAssessment(__name__ + ':calculate',
            ScopeRef('source', 'cbr.forms.f' + settings.code + '.model'),
            (fingerprint(dataset),), outcome, findings)
        qualify('dataset', evaluation, proof={
            'form': settings.code, 'model_identity': ByteIdentity.of(formula_bytes),
            'selection_identity': fingerprint(choices), 'selected_rows': len(selected_rows),
            'output_rows': len(output), 'missing_subjects': tuple(missing_subjects),
            'checked_axes': ('source_metric', 'reporting_date', 'period', 'period_kind',
                'measure_kind', 'unit', 'scale', 'subject_namespace', 'perimeter', 'evidence_ref'),
        })
    return {"dataset": result}
