"""Prepare existing observation content and render selected representations."""
from __future__ import annotations
from collections.abc import Sized
from io import StringIO
from itertools import islice
import csv
import json
from stratbox.core.execution.context import command_progress
from stratbox.shared.data.products import EncodedProduct, View
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.selection import ObservationQuery, select_observations
from stratbox.shared.data.configuration import field_value, parameter


def view_prepare(inputs, settings, parameters, context):
    dataset, filters = inputs["dataset"], parameter(parameters, settings, "filters", {})
    if not isinstance(dataset, SourceDataset):
        from stratbox.core.rendering.statistics import project
        return {'view': project(dataset, settings, parameters)}
    if field_value(settings, 'view_profiles'):
        from stratbox.core.rendering.statistics import check_source
        check_source(dataset, settings, parameters)
    selected = select_observations(dataset, ObservationQuery(filters=filters)) if filters else dataset
    return {"view": View(selected,
                         {} if settings is None else settings, (*dataset.lineage, dataset.identity), dataset.source_uses)}


def product_render(inputs, settings, parameters, context):
    view = inputs["view"]
    rows = view.value.rows if isinstance(view.value, SourceDataset) else view.value
    fmt = parameter(parameters, settings, "format", "csv")
    progress = command_progress(context)
    total = len(rows) if isinstance(rows, Sized) else None

    def report_rows(completed):
        progress.report(phase='render_rows', unit='rows', completed=completed, total=total)

    if fmt == "csv":
        columns = tuple(field_value(settings, "columns", ())) or tuple(sorted({key for row in rows for key in row}))
        stream = StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        report_rows(0)
        source, completed = iter(rows), 0
        while batch := tuple(islice(source, 1024)):
            writer.writerows(batch)
            completed += len(batch)
            report_rows(completed)
        data, media = stream.getvalue().encode("utf-8"), "text/csv"
    elif fmt in {"json", "jsonl"}:
        encode = lambda value: json.dumps(value, default=str, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        report_rows(0)

        def encoded_rows():
            for position, row in enumerate(rows, 1):
                yield encode(dict(row)) if fmt == 'jsonl' else dict(row)
                if position % 1024 == 0 or position == total:
                    report_rows(position)

        data = ("\n".join(encoded_rows()) if fmt == "jsonl" else encode(list(encoded_rows()))).encode()
        media = "application/x-ndjson" if fmt == "jsonl" else "application/json"
    else:
        renderer = context.provider("renderer")
        progress.report(phase='render_finalize', unit='files', completed=0)
        data, media = renderer.render(view, format=fmt, checkpoint=context.checkpoint)
    return {"product": EncodedProduct(data, media, view.lineage, source_uses=view.source_uses,
        assessment=view.assessment)}
