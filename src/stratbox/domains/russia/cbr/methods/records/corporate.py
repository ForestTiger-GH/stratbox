"""Lossless source projection of an admitted corporate grid."""
from datetime import date


def record_rows(dataset):
    """Expose the selected corporate model grid when it is the only accepted row set."""
    if dataset.rows or dataset.semantics.get("interpretation") != "corporate_model_input":
        yield from dataset.rows
        return
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import validate_source_dataset
    from stratbox.shared.time.reporting_dates import month_end
    grid = validate_source_dataset(dataset.native)
    if grid.series_id != dataset.source_id or grid.issue_id != dataset.issue_id:
        raise ValueError("Corporate observations do not match the selected source.")
    statuses = {"numeric": "reported", "formula_cached": "reported", "numeric_text": "reported",
                "marker": "dash", "unparsed": "unparsed", "blank": "blank", "formula_unresolved": "missing"}
    headers = dataset.semantics.get("measurement_headers", {})
    for cell in grid.observations.itertuples(index=False):
        if cell.unit != "million_rubles":
            raise ValueError("Unknown corporate observation unit.")
        interval = cell.period_basis == "reference_month"
        if interval:
            first = date.fromisoformat(cell.period + "-01")
            period = (first.isoformat(), month_end(first).isoformat())
        else:
            period = date.fromisoformat(cell.period).isoformat()
        dimensions = (("source_series", grid.series_id), ("source_sheet", cell.sheet),
                      ("source_hierarchy", cell.row_label), ("currency", cell.currency),
                      ("source_measure", cell.measure), ("source_activity", cell.activity_raw),
                      ("source_geography", cell.geography_raw), ("source_row_dimension", cell.row_dimension))
        yield {"subject_namespace": "cbr.source_row", "subject": cell.row_label,
                     "metric": grid.series_id + "." + cell.measure, "unit": "RUB", "scale": 1_000_000,
                     "measure_kind": cell.quantity_kind, "period": period,
                     "period_kind": "interval" if interval else "as_of",
                     "period_start": period[0] if interval else None, "period_end": period[1] if interval else None,
                     "perimeter": cell.portfolio_scope, "value": cell.value, "value_status": statuses[cell.status],
                     "raw_token": cell.raw_token, "dimensions": dimensions,
                     "annotations": {"source_measurement_header": headers.get(cell.sheet) or cell.sheet_title},
                     "evidence_ref": f"{grid.source_identity.sha256}:{cell.sheet}!{cell.coordinate}"}
