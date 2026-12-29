"""rosstat / methods / views / monthly."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from dataclasses import fields, replace
from stratbox.shared.data.selection import observation_query, select_observations
from stratbox.shared.data.products import View
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS
from stratbox.domains.russia.rosstat.common.monthly import _settings


def monthly(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != "rosstat.short_term_indicators":
        raise StratboxValueError("rosstat.kep2.dataset_required")
    allowed = {item.id for item in KEP2_INDICATORS}
    for row in dataset.rows:
        context.checkpoint()
        if row.get("frequency") != "monthly":
            continue
        if row.get("indicator_id") not in allowed or row.get("subject_namespace") != "iso3166-1" or row.get("subject") != "RU":
            raise StratboxValueError("rosstat.kep2.product_scope_conflict")
    query = observation_query(context.parameters.get("observation_query", {}))
    if "frequency" in query.filters and query.filters["frequency"] != ("monthly",):
        raise StratboxValueError("rosstat.kep2.monthly_query_required")
    query = replace(query, filters={**query.filters, "frequency": ("monthly",)})
    selected = select_observations(dataset, query)
    if not any(row["value"] is not None for row in selected.rows):
        raise StratboxValueError("rosstat.kep2.monthly_values_required")
    layout = _settings(context.parameters)
    return {"view": View(selected, {"view_id": "rosstat.kep2.monthly",
        "date_convention": "next_period_start",
        "requested_indicators": query.filters.get("indicator_id", ()),
        "requested_measures": query.filters.get("measure", ()),
        "workbook_settings": {field.name: getattr(layout, field.name)
            for field in fields(layout)}}, (*dataset.lineage, dataset.identity), source_uses=selected.source_uses)}
