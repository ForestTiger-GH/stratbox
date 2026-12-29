"""Methods views products."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.products import View
from stratbox.shared.data.datasets.models import SourceDataset


def _form_presentation(rows, choices=None):
    import pandas as pd
    from importlib.resources import files
    from stratbox.domains.russia.cbr.calculations.reporting_forms.model import parse_form_model
    from stratbox.domains.russia.cbr.products.reporting_forms.output import build_form_sheets
    from stratbox.domains.russia.cbr.products.reporting_forms.settings import FORM_VIEW_SETTINGS
    codes = {str(row.get("form", "")) for row in rows}
    if len(codes) != 1 or next(iter(codes)) not in FORM_VIEW_SETTINGS:
        raise StratboxValueError("cbr.product_form_model_required")
    form = next(iter(codes))
    required = {"reporting_date", "source_code", "name", "measure", "section", "model_unit", "subject_label"}
    if any(not required <= row.keys() or row.get("value_status") not in {"derived", "missing"} for row in rows):
        raise StratboxValueError("cbr.product_form_model_required")
    labels = {}
    for row in rows:
        key = row["subject_namespace"], row["subject"]
        if key in labels and labels[key] != row["subject_label"]:
            raise StratboxValueError("cbr.product_subject_label_conflict")
        labels[key] = row["subject_label"]
    if choices is not None:
        for choice in choices:
            labels[(choice.namespace, choice.subject_id)] = choice.label or labels.get(
                (choice.namespace, choice.subject_id), choice.subject_id)
    if len(set(labels.values())) != len(labels):
        raise StratboxValueError("cbr.product_distinct_subject_labels_required")
    long = pd.DataFrame([{"Дата": str(row["reporting_date"])[8:10] + "." + str(row["reporting_date"])[5:7] + "." + str(row["reporting_date"])[:4],
        "Банк": labels[(row["subject_namespace"], row["subject"])], "REGN": row.get("source_subject", row["subject"]), "Форма": row["form"],
        "IndicatorId": row["metric"], "Код": row["source_code"], "Показатель": row["name"],
        "Значение": row["value"], "Measure": row["measure"], "Раздел": row["section"],
        "Единица": row["model_unit"]} for row in rows], dtype=object)
    banks = long[["Банк", "REGN"]].drop_duplicates().rename(columns={"Банк": "bank", "REGN": "regn"})
    if choices is not None:
        banks = pd.DataFrame([(labels[(choice.namespace, choice.subject_id)], choice.subject_id)
            for choice in choices], columns=("bank", "regn"))
    banks["sort"] = range(1, len(banks) + 1)
    model = parse_form_model(files("stratbox.domains.russia.cbr.calculations.reporting_forms.models").joinpath("form" + form + ".csv").read_bytes(), form)
    order = {row["metric"]: row["order"] for row in rows if row.get("order") is not None}
    layout = FORM_VIEW_SETTINGS[form]
    sheets = build_form_sheets(profile=layout, df_long=long, df_banks=banks, model_df=model, indicator_order=order)
    return {"kind": "prepared_form", "form": form, "layout": layout,
        "sheets": tuple((name, tuple(frame.columns), tuple(frame.itertuples(index=False, name=None)))
            for name, frame in sheets.items())}


def prepare(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset):
        raise StratboxValueError("cbr.product_dataset_required")
    if settings.kind == 'industry_issue':
        from stratbox.domains.russia.cbr.methods.records.workbooks import native_tables
        from stratbox.domains.russia.cbr.calculations.industry.records import derive
        from stratbox.domains.russia.cbr.methods.views.industry_records import issue
        metrics = tuple(context.parameters.get('metrics') or ('apk',))
        if metrics not in (('apk',), ('apk', 'lpk')):
            raise StratboxValueError('cbr.product_industry_sheet_set_incomplete')
        try:
            parents = native_tables(dataset)
            calculations = []
            for table in parents:
                context.checkpoint()
                calculations.extend(derive(table, member) for member in metrics)
            value = issue(parents, calculations)
        except (ValueError, KeyError, TypeError) as error:
            raise StratboxValueError('cbr.product_industry_sheet_set_incomplete') from error
        return {'view': View(value, {'kind': 'industry_issue', 'coverage': dataset.assessment},
            (*dataset.lineage, dataset.identity, *(table.identity for table in calculations)),
            source_uses=dataset.source_uses, assessment=dataset.assessment)}
    from stratbox.domains.russia.cbr.common.subjects import subject_choices, select_subject_rows
    from stratbox.shared.data.selection import observation_query, select_observations
    choices = subject_choices(dataset.rows, context.parameters)
    metrics = context.parameters.get("metrics")
    query = observation_query(context.parameters.get("observation_query", {}))
    from dataclasses import replace
    if choices is not None:
        query = replace(query, subjects=choices)
    if metrics is not None:
        query = replace(query, metrics=tuple(str(value) for value in metrics))
    selected_dataset = select_observations(dataset, query)
    rows, _ = select_subject_rows(selected_dataset.rows, choices)
    assessment = selected_dataset.assessment
    if not rows:
        raise StratboxValueError("cbr.product_selection_empty")
    if settings.kind == "forms":
        return {"view": View(_form_presentation(rows, choices), {"kind": "forms", "coverage": selected_dataset.assessment},
            (*dataset.lineage, dataset.identity, selected_dataset.identity), source_uses=dataset.source_uses,
            assessment=selected_dataset.assessment)}
    if settings.kind == "industries":
        from stratbox.domains.russia.cbr.methods.views.industries import prepare as prepare_industry
        return {"view": View(prepare_industry(rows, context.parameters),
            {"kind": "industries", "coverage": selected_dataset.assessment},
            (*dataset.lineage, dataset.identity, selected_dataset.identity), source_uses=dataset.source_uses,
            assessment=selected_dataset.assessment)}
    if settings.kind == "escrow":
        periods = tuple(sorted({str(row.get("reporting_date", row["period"])) for row in rows}))
        require_complete = context.parameters.get("require_complete_history", True)
        if type(require_complete) is not bool:
            raise StratboxValueError("cbr.product_history_requirement_boolean_required")
        if require_complete:
            membership = getattr(dataset, "history_membership", None)
            if not assessment.complete or (len(periods) > 1
                    and (membership is None or not membership.complete)):
                raise StratboxValueError("cbr.product_history_incomplete")
        latest = periods[-1]
        regions = tuple(dict.fromkeys(row["subject"] for row in rows
            if str(row.get("reporting_date", row["period"])) == latest))
        selected = tuple(context.parameters.get("regions", regions))
        selected_set = set(selected)
        if not selected or len(selected_set) != len(selected) or not selected_set <= {row["subject"] for row in rows}:
            raise StratboxValueError("cbr.product_region_selection_invalid")
        rows = tuple(row for row in rows if row["subject"] in selected_set)
        from ..tables.project_finance.coverage import coverage, observations
        _, _, incomplete = coverage(observations(rows), periods, selected)
        missing = tuple(metric for metric in incomplete if metrics is None or metric in metrics)
        if missing:
            assessment = replace(assessment, status="partial" if assessment.complete else assessment.status,
                findings=tuple(dict.fromkeys((*assessment.findings, "escrow_indicator_not_observed"))))
    missing_display = context.parameters.get("missing_display", "source_token")
    if missing_display not in {"source_token", "blank"}:
        raise StratboxValueError("cbr.product_missing_display_invalid")
    # Source and calculation content is sealed independently of product styling.
    return {"view": View(rows, {"kind": settings.kind, "sheets": tuple(
        {"metric": sheet.metric, "title": sheet.title, "name": sheet.name, "number_format": sheet.number_format}
        for sheet in settings.sheets if metrics is None or sheet.metric in metrics),
        "region_order": selected if settings.kind == "escrow" else (),
        "period_order": periods if settings.kind == "escrow" else (),
        "geography_issue": context.parameters.get("geography_issue") if settings.kind == "escrow" else None,
        "missing_display": missing_display,
        "coverage": assessment}, (*dataset.lineage, dataset.identity, selected_dataset.identity),
        source_uses=dataset.source_uses, assessment=assessment)}
