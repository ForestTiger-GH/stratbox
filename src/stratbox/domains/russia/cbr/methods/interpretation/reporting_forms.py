"""Methods interpretation reporting_forms."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context
from decimal import Decimal, InvalidOperation
from stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.accounts import (
    AXES, disclosed, measurement, reporting_window,
)
from stratbox.domains.russia.cbr.common.provenance import source_use
from stratbox.domains.russia.cbr.common.issues import issue_parameters, resolve_form_period, period_context
from stratbox.domains.russia.cbr.common.subjects import subject_choices
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.russia.cbr.methods.tables.reporting_forms.geometry import FIELDS, _shape


def _number(token):
    if token is None or not str(token).strip():
        return None, "blank"
    text = str(token).strip()
    if text in {"-", "—", "–"}:
        return None, "dash"
    if text in {"...", "…", "н/д"}:
        return None, "missing"
    try:
        value = Decimal(text.replace(" ", "").replace(",", "."))
    except InvalidOperation:
        return None, "unparsed"
    return (value, "reported") if value.is_finite() else (None, "unparsed")


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.series_id:
        raise StratboxValueError("cbr.form_tables_required")
    parameters = issue_parameters(inputs, context, tables.issue_id)
    issue = str(parameters.get("issue_id") or tables.issue_id)
    period, period_kind = resolve_form_period(settings, parameters, issue)
    if settings.code == "102" and (period_kind != "interval" or period[1] >= issue):
        raise StratboxValueError("cbr.form_flow_period_invalid", context=period_context(settings, issue,
            rule='interval_required' if period_kind != 'interval' else 'period_must_precede_issue',
            period=period, kind=period_kind))
    assertion = None
    if settings.code == "101" and period_kind == "interval":
        assertion = reporting_window(issue, None, period)
        period, period_kind = issue, "as_of"
    if settings.code in {"101", "123", "135", "802", "805"} and (period_kind != "as_of" or str(period) != issue):
        raise StratboxValueError("cbr.form_stock_date_mismatch", context=period_context(settings, issue,
            rule='stock_date_mismatch', period=period, kind=period_kind))
    if settings.require_measurement and ("unit" not in parameters or "scale" not in parameters):
        raise StratboxValueError("cbr.form_published_measurement_required", context=period_context(
            settings, issue, rule='measurement_required', period=period, kind=period_kind))
    unit, scale = parameters.get("unit", settings.unit), Decimal(str(parameters.get("scale", settings.scale)))
    if not scale.is_finite() or scale <= 0:
        raise StratboxValueError("cbr.form_scale_invalid")
    if settings.code == "134" and (period_kind != "as_of" or str(period) != issue):
        raise StratboxValueError("cbr.form_stock_date_mismatch", context=period_context(settings, issue,
            rule='stock_date_mismatch', period=period, kind=period_kind))
    if settings.code == "803" and (period_kind != "interval" or issue and period[1] >= issue):
        raise StratboxValueError("cbr.form_flow_period_required", context=period_context(settings, issue,
            rule='interval_required' if period_kind != 'interval' else 'period_must_precede_issue',
            period=period, kind=period_kind))
    choices = subject_choices((), parameters)
    if choices == ():
        raise StratboxValueError("cbr.subject_selection_invalid")
    selected = None if choices is None else {
        (choice.namespace, choice.subject_id): (ordinal, choice)
        for ordinal, choice in enumerate(choices)
    }
    rows, findings, lineage = [], set(), []
    usable, observed = False, set()
    periods = tables.metadata.get("bank_periods", {})
    windows = {}
    for physical in tables.tables:
        shape = _shape(physical, settings)
        if shape is None:
            raise StratboxValueError("cbr.form_fields_unsupported", context={
            **reference_context(form=settings.code, source_ref=settings.series_id),
            'format': 'dbf', 'required_subject_fields': FIELDS[settings.code][0],
            'required_code_fields': FIELDS[settings.code][1],
            'required_value_fields': tuple(name for _, names in FIELDS[settings.code][2] for name in names)})
        subject_field, code_fields, channels, extras, dataset = shape
        namespace = "cbr.banking_group.registration" if subject_field == "REGN_GKO" else "cbr.bank.registration"
        # Bind columns and immutable carrier identity once for this DBF member.
        offsets = {field.name: index for index, field in enumerate(physical.fields)}
        subject_index = offsets[subject_field]
        code_indices = tuple(offsets[name] for name in code_fields)
        channels = tuple((channel, name, offsets[name]) for channel, name in channels)
        dimensions = tuple((key, offsets[key]) for key in extras if key in offsets)
        source_identity = physical.material.identity
        lineage.append(source_identity)
        for record in physical.records:
            context.checkpoint()
            if record.deleted:
                continue
            values = record.values
            subject = str(values[subject_index]).strip().lstrip("0") or "0"
            if not subject.isdecimal() or subject == "0":
                findings.add("cbr.form_subject_unparsed")
                continue
            codes = tuple(str(values[index]).strip() for index in code_indices)
            if not all(codes):
                continue
            usable = True
            subject_key = namespace, subject
            if selected is not None and subject_key not in selected:
                continue
            observed.add(subject_key)
            code = ":".join(codes)
            if settings.code in {"135", "805"}:
                code = code.upper().replace("Н", "H").replace(" ", "")
                if code in {"H20.2", "H20.4"}:
                    code = code.replace(".", "_")
            identity = tuple((key, str(values[pos]).strip()) for key, pos in dimensions)
            if settings.code == "101":
                if "DT" in offsets:
                    raw_day = str(values[offsets["DT"]]).strip()
                    if raw_day and raw_day not in (issue, issue.replace("-", "")):
                        raise StratboxValueError("cbr.form_stock_date_mismatch")
                if subject not in windows:
                    windows[subject] = reporting_window(issue, periods.get(subject), assertion)
                window = windows[subject]
                category = str(values[offsets["PRIZ"]]).strip() if "PRIZ" in offsets else ""
            for channel, field, index in channels:
                if settings.code == "101" and not disclosed(channel, issue, category):
                    continue
                value, status = _number(values[index])
                if status == "unparsed":
                    findings.add("cbr.form_numeric_token_unparsed")
                quantity = "ratio" if settings.code in {"135", "805"} else "flow" if settings.code in {"102", "803"} else "stock"
                row = {"subject_namespace": namespace, "subject": subject,
                    "metric": f"cbr.forms.{settings.code}.{dataset}.{code}.{channel}",
                    "unit": "percent" if quantity == "ratio" else unit,
                    "scale": Decimal(1) if quantity == "ratio" else scale,
                    "measure_kind": quantity, "period": period, "period_kind": period_kind,
                    "perimeter": "consolidated_group" if subject_field == "REGN_GKO" else "credit_institution",
                    "value": value, "value_status": status, "raw_token": values[index],
                    "form": settings.code, "source_dataset": dataset, "source_code": code,
                    "measure": channel, "reporting_date": issue,
                    "evidence_ref": f"sha256:{source_identity.sha256}#record={record.ordinal}&field={field}",
                    "dimensions": identity}
                if settings.code == "101":
                    if AXES[channel][1] != "closing" and not window:
                        if status not in {"missing", "blank", "dash"}:
                            findings.add("cbr.form_flow_period_required")
                        continue
                    row.update(measurement(channel, issue, window))
                    if row["movement"] != "closing":
                        row["period_basis"] = periods[subject][1] if subject in periods else "explicit_interval"
                    # Legacy depositary plans report quantities, not currency.
                    if dict(identity).get("PLAN") in {"Д", "D"}:
                        row.update(unit="piece", scale=Decimal(1))
                if selected is not None:
                    ordinal, choice = selected[subject_key]
                    row.update(subject_order=ordinal, subject_label=choice.label or subject)
                    if choice.reference_identity is not None:
                        row["subject_reference"] = choice.reference_identity
                rows.append(row)
    if not usable:
        raise StratboxValueError("cbr.form_no_observations")
    semantics = {"form": settings.code}
    if selected is not None:
        semantics["subject_selection"] = tuple(selected)
        findings.update("cbr.selected_subject_not_observed:" + namespace + ":" + subject
            for namespace, subject in selected.keys() - observed)
    assessment = Assessment("partial" if findings else "complete", tuple(sorted(findings)),
        qualifications=frozenset({"published_fields_only"}) if settings.code in {"134", "803"} else frozenset())
    uses = (*tuple(tables.metadata.get("source_uses", ())),
        *(source_use(settings.series_id, issue, identity,
            role="source_dbf_csv" if item.material.metadata.get("representation") == "dbf_csv" else "source_dbf")
          for item, identity in zip(tables.tables, lineage, strict=True)))
    dataset = SourceDataset(settings.series_id, tuple(rows), semantics, issue,
        tuple(lineage), assessment, source_uses=tuple(dict.fromkeys(uses)))
    return {"dataset": dataset, "assessment": assessment}
