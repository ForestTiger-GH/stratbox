"""Retained CBR calculations, separate from both DBF observations and rendered books."""
from dataclasses import replace
from hashlib import sha256
from importlib.resources import files
import json
import re

from stratbox.domains.russia.cbr.calculations.reporting_forms.methods import SUPPORTED_FORMS
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.shared.data.space.observation_csv import MAX_ROWS, SCHEMA, WRITER, decode_rows
from stratbox.sdk.space.acquisition.sources import invoke


CALCULATED = "cbr.forms.calculated"
_TABLE = {"financial_formulas": "form-model", "net_adjustment": "form-adjustments"}


def _verify(dataset, meta):
    if (type(dataset) is not DerivedDataset or dataset.source_id != meta["target"]
            or dataset.issue_id != meta["issue"] or dataset.native is not None
            or dataset.history_membership is not None or not dataset.rows
            or dataset.assessment.status != meta["coverage"]
            or dataset.identity != meta["dataset_identity"]
            or meta["operand_identity"] not in dataset.lineage):
        raise ValueError("forms.calculated_identity_mismatch")
    form = dataset.semantics["form"]
    calculation = dataset.semantics["calculation"]
    if (dataset.source_id != "cbr.reporting_forms.f" + form or _TABLE.get(calculation) != meta["table"]
            or any(row["form"] != form or row["reporting_date"] != dataset.issue_id
                   or row["value_status"] not in ("derived", "missing") for row in dataset.rows)):
        raise ValueError("forms.calculated_scope_mismatch")
    if calculation == "financial_formulas":
        if form not in SUPPORTED_FORMS:
            raise ValueError("forms.model_unavailable")
        resource = files("stratbox.domains.russia.cbr.calculations.reporting_forms.models").joinpath("form" + form + ".csv")
        formula_sha256 = sha256(resource.read_bytes()).hexdigest()
        if not any(getattr(i, "sha256", None) == formula_sha256 for i in dataset.lineage):
            raise ValueError("forms.model_revision_required")
    elif calculation != "net_adjustment" or form not in ("134", "803"):
        raise ValueError("forms.calculated_scope_mismatch")


def reopen(meta, data, *, max_rows=MAX_ROWS):
    """Rebuild the typed result without reusing any session authority or DBF handles."""
    if (meta["schema"] != CALCULATED or meta["writer"] != WRITER or not meta.get("dataset_shell")
            or not 0 < meta["row_count"] <= min(MAX_ROWS, max_rows)
            or not re.fullmatch("[a-f0-9]{64}", meta.get("source_sha256", ""))
            or sha256(data).hexdigest() != meta["table_sha256"]):
        raise ValueError("forms.calculated_pin_mismatch")
    shell = restore_tree(json.loads(meta["dataset_shell"]), max_nodes=100_000)
    if type(shell) is not DerivedDataset or shell.rows:
        raise ValueError("forms.calculated_shell_required")
    rows = tuple(decode_rows(data, dict(meta, max_rows=min(MAX_ROWS, max_rows))))
    result = replace(shell, rows=rows)
    _verify(result, meta)
    return result


def _retain(space, source, calculated, *, workspace=None, progress=None):
    """Publish a separate member and keep source identity independent of rendering."""
    from stratbox.sdk.space.acquisition.writer import encode_records

    if source.role != "records" or source.metadata.get("schema") != SCHEMA:
        raise ValueError("forms.source_records_required")
    route = space.routes.resolve(source.metadata["target"], source.metadata["asset_id"])
    table = _TABLE[calculated.semantics["calculation"]]
    issue = source.metadata["issue"]
    with encode_records(space, route, issue, calculated, source_sha256=source.metadata["source_sha256"],
                        workspace=workspace, progress=progress) as encoded:
        path, = encoded["members"].values()
        meta = dict(encoded["metadata"], schema=CALCULATED, table=table,
                    operand_identity=source.metadata["dataset_identity"], operand_sha256=source.sha256)
        if not meta.get("dataset_shell"):
            raise ValueError("forms.calculated_shell_required")
        _verify(calculated, dict(meta, target=route.target, issue=issue))
        ref, = space.capture(route.target, issue, role="records", asset_id=route.asset_id,
            members={table + "/part-0001.csv": path}, metadata=meta,
            basis=(CALCULATED, table, encoded["basis"], meta["operand_identity"], source.sha256))
    return ref


def calculate_records(space, source, *, negative_values=None):
    """Calculate from one verified native CSV. A scoped adjustment requires an explicit sign policy."""
    from stratbox.sdk.space.acquisition.records import records_dataset

    target = source.metadata["target"]
    form = target.removeprefix("cbr.reporting_forms.f")
    if (target == form or source.role != "records" or source.metadata.get("schema") != SCHEMA
            or source.member != "form-observations/part-0001.csv"):
        raise ValueError("forms.source_records_required")
    with space.box() as box:
        dataset = records_dataset(space, source, box=box)
        if form in SUPPORTED_FORMS and negative_values is None:
            result = invoke(box, "command.calculate.formula", {"dataset": dataset},
                            "cbr.forms.f" + form + ".model")["dataset"]
        elif form in ("134", "803"):
            from stratbox.domains.russia.cbr.calculations.reporting_forms.adjustments import net_adjustments
            result = net_adjustments(dataset, negative_values=negative_values)
        else:
            raise ValueError("forms.model_unavailable")
        return _retain(space, source, result)


def workbook_from_records(space, references, *, subject_selection=None, max_rows=3_000_000):
    """Render a pinned, single-form history from calculated records only. Return an encoded XLSX."""
    from stratbox.shared.data.history import HistoryLimits, RevisionPolicy
    from stratbox.sdk.space.acquisition.records import records_dataset

    refs = tuple(references)
    if (not refs or len(refs) > 10_000 or type(max_rows) is not int or not 0 < max_rows <= MAX_ROWS
            or any(ref.role != "records" or ref.member != "form-model/part-0001.csv"
                   or ref.metadata.get("schema") != CALCULATED for ref in refs)
            or len({ref.metadata["target"] for ref in refs}) != 1
            or len({ref.metadata["issue"] for ref in refs}) != len(refs)
            or sum(ref.metadata["row_count"] for ref in refs) > max_rows):
        raise ValueError("forms.model_selection_invalid")
    refs = sorted(refs, key=lambda ref: ref.metadata["issue"])
    with space.box() as box:
        models = tuple(records_dataset(space, ref, box=box) for ref in refs)
        if len(models) == 1:
            history = models[0]
        else:
            policy = RevisionPolicy(expected_issues=tuple(model.issue_id for model in models),
                conflicts="reject", max_rows=max_rows,
                limits=HistoryLimits(max_candidates=max_rows, max_coordinates=max_rows, max_witnesses=max_rows))
            history = invoke(box, "operation.observations.history", {"datasets": models, "policy": policy},
                "cbr.forms.f" + models[0].semantics["form"] + ".model")["dataset"]
        options = {} if subject_selection is None else {"subject_selection": tuple(subject_selection)}
        return invoke(box, "operation.product.render", {"dataset": history},
                      "cbr.forms.workbook", format="xlsx", **options)["product"]
