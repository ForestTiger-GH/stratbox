"""minfin / methods / alignment / budget."""
from stratbox.shared.data.datasets.models import IntegratedDataset
from stratbox.domains.russia.minfin.statistics.catalog import BY_ROLE
from stratbox.shared.errors import StratboxValueError
from stratbox.domains.russia.minfin.methods.validation.budget import validate


def align(inputs, settings, context):
    result = validate(inputs, settings, context)
    dataset = result["dataset"]
    bindings = {}
    for row in dataset.rows:
        marker = row["metric"]
        if marker in bindings:
            continue
        concept = BY_ROLE.get((dataset.source_id, row["source_code"]))
        if (concept is None or concept.unit != row["unit"] or concept.scale != row["scale"]
                or concept.time_basis != row["value_basis"] or concept.population != row["perimeter"]):
            raise StratboxValueError("minfin.dataset.reviewed_unit_mismatch")
        bindings[marker] = {"indicator": concept.id, "unit": concept.unit, "scale": concept.scale,
            "definition": concept.definition_id, "titles": dict(concept.titles),
            "dimensions": {"frequency": concept.frequency, "perimeter": concept.population}}
    if isinstance(dataset, IntegratedDataset) and dataset.semantics.get("bindings") == bindings:
        return {"dataset": dataset, "assessment": dataset.assessment}
    value = IntegratedDataset(dataset.source_id, dataset.rows,
        {**dataset.semantics, "bindings": bindings}, dataset.issue_id,
        (*dataset.lineage, dataset.identity), dataset.assessment, source_uses=dataset.source_uses)
    return {"dataset": value, "assessment": value.assessment}
