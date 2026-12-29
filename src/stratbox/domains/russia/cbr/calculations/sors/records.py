"""Lossless, reusable regional OKVED2 records from a certified SORS calculation."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from itertools import product

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import StatisticalCoverage
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import ByteIdentity

from .inputs.dependencies import DEPENDENCIES
from .portfolio import PORTFOLIO_SCOPES, PRIMARY_PORTFOLIO_SCOPE
from .schema import TARGET_METRICS


SERIES = "cbr.sors"
SCHEMA = "cbr.sors.regional_okved2.v1"
TABLES = {metric: metric.replace("_", ".", 1).replace(".fx", ".source_fx")
          for metric in TARGET_METRICS}
KEY = ("region_code", "class_code")
CONTROLS = ("source_vector", "fixed_point", "feasibility")
# These fields preserve distinctions that a flat "one number per cell" export loses.
_FIELDS = (
    "region_code", "region_name", "region_order", "federal_district_code",
    "federal_district_name", "federal_district_order", "section_code", "section_name",
    "section_order", "class_code", "class_name", "class_order", "publication_category_code",
    "is_individually_published", "portfolio_scope", "metric", "metric_name", "metric_order",
    "value", "value_precision", "published_value", "exact_value", "publication_status",
    "latent_status", "evidence_method", "assumption_tier", "evidence_strength",
    "identification_status", "fact_id", "feasibility_confirmed", "lower_bound", "upper_bound",
    "lower_attained", "upper_attained", "lower_unbounded", "upper_unbounded", "bounds_certified",
    "is_reconstructed", "is_final_accepted", "is_estimate", "is_zero_at_published_precision",
    "is_exact_zero", "is_lp_certified", "lp_lower_certified", "lp_upper_certified",
    "source_observation_ids", "supporting_partition_ids", "supporting_relation_ids",
    "supporting_fact_ids", "proof_ids",
)
PROFILE = RecordProfile(
    id="cbr.sors.regional_okved2", kind="derived", schema=SCHEMA,
    order=("period", *_FIELDS, "value_status", "unit", "scale", "evidence_ref"), key=KEY,
    projected_roles=("value", "value_status", "lower_bound", "upper_bound"),
    status_encoding="value_status",
    evidence_requirements=("origin", "method", "definition", "parents", "evidence_ref",
                           *("control:" + control for control in CONTROLS)),
    writer="statistical_csv", inverse="statistical_csv", loss_policy="exact",
    eligible_uses=("analysis",),
)


def _parents(vector):
    supplied = {item[0] for item in vector}
    roles = tuple((dep.input_name, dep.series_id) for dep in DEPENDENCIES
                  if dep.required or dep.input_name in supplied)
    if tuple(item[:2] for item in vector) != roles:
        raise StratboxValueError("sors.input_dependencies_incomplete")
    for _, _, digest, size in vector:
        ByteIdentity(digest, size)
    # Include the role even when two inputs have identical source bytes.
    return tuple(fingerprint(item) for item in vector)


def _row(source, edition):
    row = {name: source[name] for name in _FIELDS}
    for name, value in row.items():
        if type(value) is float:
            row[name] = Decimal(str(value))
    row.update(period=source["as_of_date"], unit="RUB", scale=1_000_000,
               value_status="derived" if source["is_final_accepted"] else "unavailable")
    row["evidence_ref"] = fingerprint((edition, row))
    return row


def _check_cell(row, table, metric):
    accepted = row["is_final_accepted"]
    if (row["metric"] != metric or row["period"] != table.issue
            or row["unit"] != "RUB" or row["scale"] != 1_000_000
            or row["portfolio_scope"] != PRIMARY_PORTFOLIO_SCOPE
            or row["feasibility_confirmed"] is not True or row["bounds_certified"] is not True
            or row["is_estimate"] is not False or type(accepted) is not bool
            or row["is_reconstructed"] is not accepted
            or row["value_status"] != ("derived" if accepted else "unavailable")
            or row["publication_status"] != ("EXACT" if accepted else "UNKNOWN")
            or row["value"] != row["published_value"]
            or (row["value"] is not None) != accepted
            or (row["exact_value"] is not None) != (row["value_precision"] == "EXACT")
            or row["value_precision"] not in (("EXACT", "PUBLISHED") if accepted else ("NONE",))
            or accepted and not row["fact_id"]):
        raise StratboxValueError("sors.content_identity_mismatch")
    for side in ("lower", "upper"):
        bound = row[side + "_bound"]
        if ((bound is None) is not row[side + "_unbounded"]
                or type(row[side + "_attained"]) is not bool
                or bound is not None and type(bound) not in (int, Decimal)):
            raise StratboxValueError("sors.content_identity_mismatch")
    lower, upper = row["lower_bound"], row["upper_bound"]
    point, published = row["exact_value"], row["value"]
    if (lower is not None and upper is not None and lower > upper
            or published is not None and published < 0
            or point is not None and type(point) not in (int, Decimal)
            or row["is_zero_at_published_precision"] is not (accepted and published == 0)
            or row["is_exact_zero"] is not (accepted and point == 0)):
        raise StratboxValueError("sors.content_identity_mismatch")
    evidence = {k: v for k, v in row.items() if k != "evidence_ref"}
    if row["evidence_ref"] != fingerprint((table.edition, evidence)):
        raise StratboxValueError("sors.content_identity_mismatch")


def validate_records(table, metric):
    """Check record semantics again after an offline inverse. No solver required."""
    basis = table.semantics
    if (table.series != SERIES or table.kind != "derived" or table.table != TABLES[metric]
            or table.key != KEY or table.definition != SCHEMA or table.coverage.scope != "full"
            or table.origin != basis["source_bundle"] or table.method != basis["rules_fingerprint"]
            or table.parents != _parents(basis["inputs"]) or table.edition != basis["result"]
            or basis["portfolio_scope"] != PRIMARY_PORTFOLIO_SCOPE or basis["measure_kind"] != "stock"
            or basis["strict_status"] != "OPTIMAL" or basis["deterministic_status"] != "FIXED_POINT"
            or basis["publication_step"] <= 0 or date.fromisoformat(table.issue).isoformat() != table.issue
            or tuple(sorted(CONTROLS)) != table.coverage.controls
            or table.coverage.pending_controls or table.coverage.eligible_uses != ("analysis",)):
        raise StratboxValueError("sors.input_dependencies_invalid")
    regions, classes = basis["regions"], basis["classes"]
    if (not regions or not classes or len(regions) * len(classes) != len(table.rows)
            or table.coverage.expected is None or len(table.coverage.expected) != len(table.rows)
            or table.coverage.excluded or table.coverage.missing or table.coverage.withheld
            or table.coverage.disputed
            or len(set(regions)) != len(regions) or len(set(classes)) != len(classes)):
        raise StratboxValueError("sors.content_identity_mismatch")
    expected = set(product(regions, classes))
    region_labels, class_labels = {}, {}
    for row in table.rows:
        _check_cell(row, table, metric)
        region, branch = (row[key] for key in KEY)
        location = tuple(row[name] for name in ("region_name", "region_order", "federal_district_code",
                                                "federal_district_name", "federal_district_order"))
        activity = tuple(row[name] for name in ("class_name", "class_order", "section_code", "section_name",
                                                "section_order", "publication_category_code",
                                                "is_individually_published"))
        if (region_labels.setdefault(region, location) != location
                or class_labels.setdefault(branch, activity) != activity):
            raise StratboxValueError("sors.content_identity_mismatch")
        expected.discard((region, branch))
    if expected:
        raise StratboxValueError("sors.content_identity_mismatch")
    return table


def _table(metric, issue, basis, rows):
    observed, unresolved = [], []
    for row in rows:
        key = fingerprint(tuple(row[name] for name in KEY))
        (observed if row["is_final_accepted"] else unresolved).append(key)
    coverage = StatisticalCoverage(
        "full", expected=tuple(observed + unresolved), observed=tuple(observed),
        unavailable=tuple(unresolved), controls=CONTROLS, eligible_uses=("analysis",),
    )
    table = StatisticalTable(
        "derived", SERIES, issue, basis["result"], TABLES[metric], tuple(rows), KEY, coverage,
        origin=basis["source_bundle"], method=basis["rules_fingerprint"], definition=SCHEMA,
        parents=_parents(basis["inputs"]), semantics=basis,
    )
    return validate_records(table, metric)


def project(dataset):
    """Require the sealed strict result, complete source vector and matching public rows."""
    from stratbox.shared.reference.assets import qualified_reference_use
    from .admission import validate_bundle_context
    from .assembly import _identities
    from .identity import validate_content
    from .inputs.validation import validate_source_bundle
    from .results import SorsRestorationResult
    from .stages import observation_rows

    if (type(dataset) is not DerivedDataset or dataset.source_id != SERIES
            or type(dataset.native) is not SorsRestorationResult or not dataset.assessment.complete):
        raise StratboxValueError("sors.certified_values_required")
    result = dataset.native
    bundle, summary = result.source_bundle, result.summary
    if bundle is None or result.run_config is None:
        raise StratboxValueError("sors.input_source_parameters_required")
    validate_content(result)
    validate_bundle_context(bundle)
    validate_source_bundle(bundle, raise_on_error=True)
    classifier = qualified_reference_use(bundle.lineage, package="stratbox.shared.reference.okved2", role="data")
    rules = result.run_config.rules_fingerprint
    if (summary.strict_status != "OPTIMAL" or summary.deterministic_status != "FIXED_POINT"
            or set(summary.portfolio_scopes) != set(PORTFOLIO_SCOPES)
            or not dataset.issue_id == summary.as_of_date == bundle.as_of_date == result.run_config.as_of_date
            or not bundle.publication_step == summary.publication_step == result.run_config.publication_step
            or _identities(bundle, result.run_config) != (
                summary.dataset_id, summary.strict_model_id, summary.execution_run_id)
            or summary.regional_metric_rows != len(dataset.rows)
            or set(bundle.source_grid["as_of_date"]) != {summary.as_of_date}
            or dataset.semantics.get("rules_fingerprint") != rules
            or dataset.semantics.get("input_topology") != "coupled"
            or dataset.semantics.get("measure_kind") != "stock"
            or dataset.semantics.get("unit") != "million_rubles"
            or dataset.semantics.get("portfolio_scope") != PRIMARY_PORTFOLIO_SCOPE
            or tuple(dataset.source_uses) != tuple(bundle.source_uses)
            or dataset.lineage != tuple(bundle.lineage) or result.evidence.inputs != tuple(bundle.lineage)
            or dataset.rows != observation_rows(result.regional_okved2_grid)):
        raise StratboxValueError("sors.content_identity_mismatch")
    vector = tuple((item.input_name, item.series_id, item.original_sha256, item.original_size)
                   for item in bundle.dependency_manifest_grid.itertuples(index=False)
                   if item.status == "resolved")
    basis = dict(
        inputs=vector, source_bundle=bundle.evidence.output.sha256, result=result.evidence.output.sha256,
        classifier=classifier.reference_id, classifier_sha256=classifier.identity.sha256,
        classifier_snapshot=classifier.snapshot_identity.sha256, input_method=bundle.method_fingerprint,
        dataset_id=summary.dataset_id, strict_model_id=summary.strict_model_id,
        execution_run_id=summary.execution_run_id, rules_fingerprint=rules,
        strict_status=summary.strict_status, deterministic_status=summary.deterministic_status,
        solver_backend=summary.solver_backend, solver_version=summary.solver_version,
        publication_step=Decimal(str(summary.publication_step)), measure_kind="stock",
        portfolio_scope=PRIMARY_PORTFOLIO_SCOPE, regions=tuple(bundle.atomic_regions_grid["region_code"]),
        classes=tuple(bundle.okved2_classes_grid["class_code"]),
    )
    groups = {metric: [] for metric in TABLES}
    for row in dataset.rows:
        if (row["metric"] not in groups or row["strict_model_id"] != summary.strict_model_id
                or row["rules_fingerprint"] != rules or row["evidence_layer"] != "PRIMARY"
                or row["unit"] != "million_rubles"):
            raise StratboxValueError("sors.content_identity_mismatch")
        groups[row["metric"]].append(_row(row, basis["result"]))
    return {TABLES[m]: _table(m, dataset.issue_id, basis, rows) for m, rows in groups.items()}
