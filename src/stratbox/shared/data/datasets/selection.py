"""Datasets selection semantic contracts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.identity import fingerprint




def select_dataset(dataset, rows):
    """Retain a closed row selection without carrying unselected native facts."""
    from dataclasses import replace
    rows = tuple(rows)
    if rows == dataset.rows: return dataset
    coverage = dataset.assessment.coverage
    if coverage is not None:
        from stratbox.shared.data.assessment import CoverageAssessment, CoverageCoordinate
        if isinstance(coverage, CoverageAssessment):
            actual = set()
            for row in rows:
                try:
                    period = row["period"]
                    if isinstance(period, tuple): period = "/".join(map(str, period))
                    dimensions = row.get("dimensions", ())
                    if isinstance(dimensions, Mapping): dimensions = tuple(sorted((str(k), str(v)) for k,v in dimensions.items()))
                    coordinate = CoverageCoordinate(str(row["subject_namespace"]), str(row["subject"]), str(row["metric"]),
                        str(row["period_kind"]), str(period), str(row["perimeter"]), tuple(dimensions))
                    actual.add(coordinate.identity)
                except (KeyError, TypeError, ValueError):
                    pass
            coverage = replace(coverage, members=tuple(member for member in coverage.members if member in actual), observed=(), selection=None)
        else:
            coverage = None
    assessment = replace(dataset.assessment, status="partial", observed=(), coverage=coverage,
        findings=(*dataset.assessment.findings, "Selected rows do not establish the full input coverage."),
        qualifications=dataset.assessment.qualifications | frozenset({"selected_rows"}))
    from stratbox.shared.data.history import project_history, history_view_labels, history_value_identity
    membership = project_history(dataset, rows, query_identity=fingerprint(("selected_rows", rows)))
    source_id, issue_id = history_view_labels(membership)
    return replace(dataset, rows=rows, source_id=source_id, issue_id=issue_id, native=None, assessment=assessment,
        lineage=(*dataset.lineage, history_value_identity(dataset)), history_membership=membership)
