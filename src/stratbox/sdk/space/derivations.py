"""Recheck the admitted cross-source method before creating derived economic facts."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import Decimal

from stratbox.core.storage.universe import derivations, queries, edition
from stratbox.core.storage.universe.registry import digest, encode
from stratbox.shared.data.datasets.comparison import (
    DENSITY_ID as _METHOD, OFFICES, POPULATION, verified_density_terms,
)
from stratbox.shared.data.datasets.models import DerivedDataset



def _literal(value):
    if isinstance(value, Mapping):
        return {k: _literal(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_literal(v) for v in value]
    if isinstance(value, (date, Decimal)):
        return str(value)
    if value is None or type(value) in (str, int, bool):
        return value
    raise ValueError("universe.derived_literal_invalid")



def _requalify(dataset, proof, metadata, parent, sources, reviews, checkpoint):
    """Repeat the pure matching rule over the pinned evidence, including rejected rows."""
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.datasets.comparison import prepare_comparison
    from stratbox.shared.data.qualifications import operand_semantics

    links = [data for key, data in reviews.items()
             if key.startswith("mappings/") and "edition" in data
             and fingerprint(("reporting_perimeters", data)) == proof.get("reference_identity")]
    if len(links) != 1:
        raise ValueError("universe.derived_mapping_required")
    scope = tuple({"entity": entity, "perimeter": perimeter, "date": day}
                  for entity, perimeter, day in proof["requested"])
    selection = dict(rows=sources, model=metadata["model"], snapshot_id=parent.snapshot_id,
                     content_sha256=parent.content_sha256, complete=True, correspondence=links[0])
    from types import SimpleNamespace
    result = prepare_comparison({"scope": {"coordinates": scope}, "slice": selection},
                                context=SimpleNamespace(checkpoint=checkpoint))
    if (fingerprint(result["proof"]) != fingerprint(proof)
            or dataset.assessment != result["proof"]["assessment"]):
        raise ValueError("universe.derived_proof_mismatch")
    operands = result["numerator"], result["denominator"]
    expected = {(a["subject"], a["perimeter"], a["period"]): (a, b)
                for a, b in zip(operands[0].rows, operands[1].rows)}
    settings = dataset.semantics.get("derivation_settings_identity")
    if not settings or dataset.semantics.get("derivation_operation") != "ratio":
        raise ValueError("universe.derivation_unqualified")
    for row in dataset.rows:
        pair = expected.get((row["subject"], row["perimeter"], row["period"]))
        if (pair is None or tuple(pair[0]["parent_fact_ids"]) != tuple(row["parent_fact_ids"])
                or pair[0]["reference_identity"] != row["reference_identity"]
                or pair[0]["evidence_ref"] != row["evidence_ref"]
                or pair[1]["evidence_ref"] != row["denominator_evidence_ref"]
                or pair[0]["dimensions"] != row["dimensions"]):
            raise ValueError("universe.derived_coverage_invalid")
        actual = tuple(operand_semantics(value, operand.semantics)
                       for value, operand in zip(pair, operands))
        basis = row["derivation_basis"]
        if (basis.get("operation") != "ratio" or basis.get("settings_identity") != settings
                or tuple(x["operand_identity"] for x in basis["operands"]) != tuple(x.identity for x in actual)):
            raise ValueError("universe.derived_proof_mismatch")
        for field, role in (("definition_identity", "derived_definition"),
                            ("methodology_identity", "derived_methodology")):
            meanings = tuple(dict.fromkeys(getattr(x, field) for x in actual))
            reviewed = fingerprint((role, "ratio", settings, meanings, row["metric"],
                                    row["measure_kind"], row["unit"], row["scale"]))
            if not all(meanings) or reviewed != row[field]:
                raise ValueError("universe.derived_proof_mismatch")


def derive(store, snapshot_id, dataset, *, method, gaps, parameters, references, cutoff, scenario,
           strict, checkpoint, reconcile):
    """Only a certified January ratio from one pinned integrated parent is admissible."""
    if checkpoint is not None:
        checkpoint()
    if (method != _METHOD or not isinstance(dataset, DerivedDataset)
            or not 1 <= len(dataset.rows) <= 10000 or type(strict) is not bool
            or dataset.semantics.get("applicability_profile") != "scientific"
            or dataset.semantics.get("applicability_outcome") != "pass"
            or dataset.assessment.status not in {"partial", "complete"}):
        raise ValueError("universe.derivation_unqualified")
    proof = dataset.semantics.get("comparison")
    if not isinstance(proof, Mapping) or proof.get("method") != method:
        raise ValueError("universe.derivation_unqualified")
    with queries._view(store, snapshot_id, None, "", None, checkpoint) as view:
        parent, metadata = view[:2]
        if (parent.kind != "integration" or not metadata["model"] or not metadata["mappings"]
                or tuple(proof.get("snapshot") or ()) != (parent.snapshot_id, parent.content_sha256, metadata["model"])):
            raise ValueError("universe.parent_changed")
        if any(not row.get("parent_fact_ids") for row in dataset.rows):
            raise ValueError("universe.derived_coverage_invalid")
        required = {fact for row in dataset.rows for fact in row["parent_fact_ids"]}
        if not required or len(required) > 70000:
            raise ValueError("universe.derived_parent_invalid")
        issues = {entry[0]: entry[6] for entry in metadata["readers"]}
        evidence, sources = {}, []
        for _, record in view[-1]:
            if record.get("source") == OFFICES or record.get("source") in POPULATION:
                if len(sources) >= 250_000:
                    raise ValueError("universe.comparison_limit")
                sources.append(dict(record, issue=issues[record["key"]]))
            fact = record.get("fact_id")
            if fact in required:
                if record["status"] != "accepted" or fact in evidence:
                    raise ValueError("universe.ambiguous_contributor")
                evidence[fact] = record
    if set(evidence) != required:
        raise ValueError("universe.derived_parent_invalid")
    inputs = store.inspect_snapshot(parent.input_snapshot_id)
    if store.check_receipts(inputs):
        raise ValueError("universe.receipt_invalid")
    reference_ids = tuple(sorted(references))
    tokens = (metadata["model"], *metadata["mappings"], *metadata["dictionaries"], *reference_ids)
    reviews = {token: edition(store, token) for token in tokens}
    _requalify(dataset, proof, metadata, parent, sources, reviews, checkpoint)
    if parameters is not None and not isinstance(parameters, Mapping):
        raise ValueError("universe.parameters_invalid")
    if not isinstance(scenario, str) or not isinstance(cutoff, (str, date)):
        raise ValueError("universe.parameters_invalid")
    if gaps and _literal(gaps) != _literal(proof["gaps"]):
        raise ValueError("universe.derived_coverage_invalid")
    missing, covered = [], set()
    for gap in proof["gaps"]:
        entity, perimeter, day = coordinate = tuple(gap["coordinate"])
        if coordinate in covered:
            raise ValueError("universe.duplicate_expected")
        covered.add(coordinate)
        missing.append(dict(entity=entity, perimeter=perimeter, period_start=day, period_end=day,
                            period_kind="as_of", measure=method, reason="unqualified_operands",
                            detail=_literal(gap)))
    values = []
    matched = set()
    for row in dataset.rows:
        coordinate = row["subject"], row["perimeter"], row["period"]
        if checkpoint is not None and not len(values) % 128:
            checkpoint()
        if coordinate in covered:
            raise ValueError("universe.derived_coverage_invalid")
        covered.add(coordinate)
        matched.add(coordinate)
        terms, links = verified_density_terms(row, evidence, method)
        values.append((_literal(terms), links))
    if (matched != set(map(tuple, proof["matched"])) or covered != set(map(tuple, proof["requested"]))
            or len(covered) != len(proof["requested"])):
        raise ValueError("universe.derived_coverage_invalid")
    values.sort(key=lambda pair: (pair[0]["subject"], pair[0]["perimeter"], pair[0]["period"]))
    basis = dict(engine="universe/economy/2", kind="derivation", space_id=store.space_id,
                 scope=method, parent_id=parent.snapshot_id, parent_hash=parent.content_sha256,
                 input_snapshot_id=parent.input_snapshot_id, method=method, revision="density/1",
                 parameters=_literal(parameters or {}), references=reference_ids,
                 model=metadata["model"], dictionaries=metadata["dictionaries"], mappings=metadata["mappings"],
                 cutoff=str(cutoff), scenario=scenario, result_schema="derived-ratio.v1",
                 assessment=dataset.assessment.status, partial=bool(missing) or not dataset.assessment.complete,
                 proof=dataset.identity, terms=digest(values), gap_digest=digest(missing))
    if len(encode(basis)) > 8 * 1024**2:
        raise ValueError("universe.document_too_large")
    return derivations.retain(store, parent, basis, values, missing, strict=strict,
                              checkpoint=checkpoint, reconcile=reconcile)


def inspect_derivation(space, snapshot_id):
    snapshot = space.universe.snapshot(snapshot_id)
    if (snapshot.kind != 'derivation' or snapshot.scope != _METHOD
            or snapshot.coverage != 'complete' or not 1 <= snapshot.facts <= 10_000):
        raise ValueError('space.complete_density_derivation_required')
    return snapshot
