"""Atomic scientific records and bounded SORS projection through the actual CSV inverse."""
from dataclasses import replace
from decimal import Decimal
import json

import pytest

from stratbox.domains.russia.cbr.calculations.sors import records, stages
from stratbox.domains.russia.cbr.calculations.sors.assembly import _identities
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
from stratbox.domains.russia.cbr.calculations.sors.identity import validate_content
from stratbox.domains.russia.cbr.calculations.sors.inputs import validation
from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import DEPENDENCIES
from stratbox.domains.russia.cbr.calculations.sors.strict.quantities import attach_observation_bindings, build_quantity_graph
from stratbox.sdk.analytical import sors
from stratbox.sdk.space import DataSpace
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.shared.identity import canonical_manifest_bytes
from support import execute_model_methods
from test_snapshots import small_complete_bundle


ISSUE = "2026-06-01"


def _tables(digest="a" * 64):
    """Two classifications exercise exact zero, publication precision and unknown bounds."""
    vector = tuple((dep.input_name, dep.series_id, f"{i:064x}", i + 1)
                   for i, dep in enumerate(DEPENDENCIES) if dep.required)
    basis = dict(inputs=vector, source_bundle="e" * 64, result=digest,
                 classifier="reference.okved2", classifier_sha256="b" * 64,
                 classifier_snapshot="c" * 64, input_method="f" * 64,
                 dataset_id="dataset", strict_model_id="model", execution_run_id="run",
                 rules_fingerprint="d" * 64, strict_status="OPTIMAL",
                 deterministic_status="FIXED_POINT", solver_backend="fixture", solver_version="1",
                 publication_step=Decimal("1"), measure_kind="stock",
                 portfolio_scope="CORPORATE_TOTAL", regions=("r1",), classes=("01", "02"))
    tables = {}
    for metric, name in records.TABLES.items():
        rows = []
        for code in basis["classes"]:
            known = code == "01"
            exact = known and metric == "debt_total"
            source = dict.fromkeys(records._FIELDS)
            source.update(
                region_code="r1", region_name="Region", class_code=code, class_name="Class " + code,
                as_of_date=ISSUE, metric=metric, portfolio_scope="CORPORATE_TOTAL",
                value=0.0 if known else None, published_value=0.0 if known else None,
                value_precision="EXACT" if exact else "PUBLISHED" if known else "NONE",
                exact_value=0.0 if exact else None, fact_id="zero" if known else None,
                publication_status="EXACT" if known else "UNKNOWN",
                is_reconstructed=known, is_final_accepted=known, feasibility_confirmed=True,
                bounds_certified=True, is_estimate=False, is_zero_at_published_precision=known,
                is_exact_zero=exact, lower_bound=0.0, upper_bound=(0.0 if exact else 0.5) if known else None,
                lower_attained=True, upper_attained=exact, lower_unbounded=False, upper_unbounded=not known,
                source_observation_ids=("01_05_A:cell",) if known else (), proof_ids=("proof",),
            )
            rows.append(records._row(source, digest))
        tables[name] = records._table(metric, ISSUE, basis, rows)
    return tables


def test_six_tables_share_receipt_and_reopen_by_issue_or_older_pin(tmp_path):
    root = tmp_path / "space"
    first = _tables()
    with DataSpace.open(root, mode="offline") as space:
        saved = sors._publish(space, first)
        assert sors._publish(space, first).references == saved.references
        assert len(saved.references) == 12
        assert space.store.check_members(saved.references)
        assert len(space.store.list("records")) == 12
        assert not space.store.list("originals") and not space.store.list("wiki")
        second = sors._publish(space, _tables("1" * 64))
        assert saved.references[0].revision != second.references[0].revision

    with DataSpace.open(root, create=False, mode="offline") as space:
        reopened = sors.reopen(space, issue=ISSUE, reference=saved.references[-1])
        assert reopened.tables == first
        assert reopened.references == saved.references
        current = sors.reopen(space, issue=ISSUE, table="debt.rub")
        assert list(current.tables) == ["debt.rub"]
        assert current.tables["debt.rub"].edition == "1" * 64
        published, unknown = current.tables["debt.rub"].rows
        assert published["value"] == Decimal(0) and published["exact_value"] is None
        assert published["upper_bound"] == Decimal("0.5") and not published["upper_attained"]
        assert unknown["value_status"] == "unavailable" and unknown["value"] is None
        assert unknown["upper_unbounded"] and unknown["upper_bound"] is None
        assert reopened.tables["debt.total"].rows[0]["is_exact_zero"]
        assert len(current.tables["debt.rub"].coverage.unavailable) == 1
        with pytest.raises(ValueError):
            sors.reopen(space, issue="2026-07-01", reference=saved.references[0])
        with pytest.raises(ValueError):
            sors.reopen(space, issue=ISSUE, table="apk")


def test_no_partial_publication_or_unqualified_operands(tmp_path):
    tables = _tables()
    last = tables["overdue.total"]
    with DataSpace.open(tmp_path / "space", mode="offline") as space:
        with pytest.raises(ValueError):
            sors.retain(space, DerivedDataset("cbr.sors", ()))
        with pytest.raises(ValueError):
            sors._publish(space, {"debt.total": tables["debt.total"]})
        for altered in (
            replace(last, method="changed"),
            replace(last, semantics={**last.semantics, "inputs": last.semantics["inputs"][:-1]}),
            replace(last, rows=({**last.rows[0], "upper_attained": True}, last.rows[1])),
        ):
            with pytest.raises(ValueError):
                sors._publish(space, {**tables, last.table: altered})
        assert not space.store.list("records")


def test_inverse_rejects_changed_csv_or_descriptor(tmp_path):
    with DataSpace.open(tmp_path / "space", mode="offline") as space:
        saved = sors._publish(space, _tables())
        members = {ref.member: ref for ref in saved.references}
        data = space.store.read(members["debt-rub.csv"])
        evidence = space.store.read(members["debt-rub.json"])
        with pytest.raises(ValueError):
            sors._decode(data + b"x", evidence, "debt_rub")
        doc = json.loads(evidence)
        doc["descriptor"]["issue"] = "2026-07-01"
        with pytest.raises(ValueError):
            sors._decode(data, canonical_manifest_bytes(doc), "debt_rub")


def test_observation_bindings_require_an_intact_source_and_retain_both_seals():
    source = small_complete_bundle()
    graph = build_quantity_graph(source)
    changed = replace(source, source_grid=source.source_grid.iloc[:-1].copy())
    altered_receipts = replace(source, evidence=replace(source.evidence, inputs=()))
    for invalid in (changed, altered_receipts):
        with pytest.raises(ValueError, match="sors.content_identity_mismatch"):
            attach_observation_bindings(invalid, graph)
    bound = attach_observation_bindings(source, graph)
    assert source.observation_bindings_grid.empty
    assert not bound.observation_bindings_grid.empty
    assert bound.evidence.output != source.evidence.output
    assert bound.evidence.inputs == source.evidence.inputs == source.lineage
    validate_content(source)
    validate_content(bound)


def test_solver_output_becomes_derived_records_with_complete_source_vector(tmp_path, monkeypatch):
    pytest.importorskip("highspy")
    bundle = small_complete_bundle()
    config = SorsRunConfig(ISSUE)
    admitted = stages.SorsModelInputs(bundle, config, _identities(bundle, config))
    result = execute_model_methods(admitted, config)
    values = stages.SorsCertifiedValues(result, "fixture-state", "fixture-feasibility")
    dataset = stages.observations_assemble({"values": values}, None, None)["dataset"]
    # This fixture has one region and one class. The production publisher gate
    # requires the reviewed 96 nodes and 88 classes. Retain all other checks.
    monkeypatch.setattr(validation, "validate_source_bundle", lambda bundle, **kwargs: None)
    with DataSpace.open(tmp_path / "space", mode="offline") as space:
        with pytest.raises(ValueError):
            sors.retain(space, replace(dataset, rows=dataset.rows[:-1]))
        assert not space.store.list("records")
        saved = sors.retain(space, dataset)
        assert len(saved.tables) == 6 and len(saved.references) == 12
        table = sors.reopen(space, issue=ISSUE, table="debt.rub").tables["debt.rub"]
        assert table.rows[0]["value"] == Decimal("100")
        assert table.kind == "derived" and len(table.parents) == 10
        assert table.semantics["strict_model_id"] == result.summary.strict_model_id
        assert table.semantics["classifier"] == "reference.okved2"
        assert table.issue == ISSUE and table.coverage.eligible_uses == ("analysis",)


@pytest.mark.parametrize("changes", [
    {"is_exact_zero": True},
    {"is_zero_at_published_precision": False},
    {"lower_bound": Decimal("1"), "upper_bound": Decimal("0.5")},
    {"upper_attained": 1},
    {"upper_bound": "0.5"},
    {"published_value": -1, "value": -1},
])
def test_numeric_claims_are_checked_even_when_row_digest_matches(changes):
    original = _tables()["debt.rub"]
    known, unknown = original.rows
    altered = {**known, **changes}
    altered.pop("evidence_ref")
    altered["evidence_ref"] = fingerprint((original.edition, altered))
    with pytest.raises(ValueError):
        records.validate_records(replace(original, rows=(altered, unknown)), "debt_rub")


def test_matrix_requires_a_closed_scope_and_consistent_geography():
    original = _tables()["debt.rub"]
    with pytest.raises(ValueError):
        records.validate_records(replace(original, coverage=replace(original.coverage, expected=None)), "debt_rub")
    known, unknown = original.rows
    altered = {**unknown, "region_name": "A different region"}
    altered.pop("evidence_ref")
    altered["evidence_ref"] = fingerprint((original.edition, altered))
    with pytest.raises(ValueError):
        records.validate_records(replace(original, rows=(known, altered)), "debt_rub")
