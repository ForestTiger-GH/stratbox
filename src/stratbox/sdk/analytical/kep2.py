"""Prepare the monthly Rosstat KEP2 product from an exact local workbook."""

from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import re

from stratbox.domains.rosstat.common.kep2 import KEP2_INDICATORS, KEP2_MEASURES
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import ObservationQuery
from stratbox.shared.errors import StratboxError, StratboxValueError

from ._measurements import phase
from ._parallel import parallelism
from ._retained import _available, _read_pages, _unavailable_reason


SOURCE = "rosstat.short_term_indicators"
PRODUCT = "rosstat.kep2.monthly"
MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
INDICATORS = tuple(item.id for item in KEP2_INDICATORS)
MEASURES = tuple(item[0] for item in KEP2_MEASURES)
MAX_SOURCE_BYTES = 64 * 1024**2
_GROUP = "source_indicators"


def _read_original(context, path, issue):
    location = PublicationAsset(SOURCE, issue, "main_workbook", path.as_posix(), "xlsx",
                                {"media_type": MEDIA_TYPE, "filename": path.name})
    with context.invoke("command.material.read", inputs={"location": location},
                    parameters={"max_bytes": MAX_SOURCE_BYTES}) as opened:
        return opened.require().output("material")


def _source_state(box, issue):
    horizon = box.session.journal.checkpoint().tail
    box.state.advance(page_limit=256, max_pages=1000)
    key = SourceStateKey(SOURCE, issue, "main_workbook")
    results, links, observations = {}, defaultdict(set), []
    for page in _read_pages(box, (key,), horizon):
        results.update((result.accepted_value_id, result) for result in page.results)
        for link in page.matching_links:
            if link.key == key:
                links[link.accepted_value_id].add((link.material_identity, link.qualification))
        observations.extend(observation for observation in page.observations
                            if observation.key == key and observation.material_identity is not None)
    latest = max(observations, key=lambda observation: (observation.observed_at, observation.sequence), default=None)
    return (tuple(sorted(results.values(), key=lambda result: result.sequence, reverse=True)),
            links, None if latest is None else latest.material_identity)


def _original_references(context, results, material_identity):
    seen = set()
    for result in results:
        reference = result.retained_reference
        if (result.stage != "retained" or not isinstance(reference, ImmutableMaterialRef)
                or reference.metadata.get("media_type") != MEDIA_TYPE
                or reference.metadata.get("asset_id") != "main_workbook"
                or material_identity is not None and reference.identity != material_identity
                or reference.effect_id in seen):
            continue
        seen.add(reference.effect_id)
        if _available(context.box, context.store, reference):
            yield reference


def _matching_dataset(context, issue, results, links, material_identity):
    box = context.box
    miss = "no_qualified_observations"
    for result in results:
        if (result.action_id != "command.observations.validate" or result.output_name != "dataset"
                or not result.persistent or result.payload_durability != "durable"
                or (material_identity, "domain_validated") not in links[result.accepted_value_id]):
            continue
        if box.evidence.read(result.manifest_ref).get("basis_build_identity") != box.build_identity:
            miss = "build_changed"
            continue
        retained = result.retained_reference
        if not isinstance(retained, ImmutableMaterialRef):
            miss = "observation_representation_unavailable"
            continue
        unusable = _unavailable_reason(box, context.store, retained)
        if unusable is not None:
            miss = unusable
            continue
        reference = result.accepted_use_ref
        try:
            dataset = box.evidence.value(reference, max_bytes=256 * 1024**2)
        except StratboxValueError as exc:
            if exc.code not in {"evidence.payload_unavailable", "evidence.object_missing", "evidence.object_limit"}:
                raise
            miss = exc.code
            continue
        if (dataset.source_id != SOURCE or dataset.issue_id != issue or not any(
                use.coordinate.material_identity == material_identity and use.coordinate.asset_id == "main_workbook"
                for use in dataset.source_uses)):
            miss = "observation_source_basis_mismatch"
            continue
        return reference, dataset, retained, "validated_observation_hit"
    return None, None, None, miss


def _record_coverage(context, dataset):
    counts = defaultdict(Counter)
    value_statuses = defaultdict(Counter)
    unresolved = defaultdict(list)
    for row in dataset.rows:
        indicator = row["indicator_id"]
        counts[indicator][row["frequency"]] += 1
        value_statuses[indicator][row["value_status"]] += 1
        if (row["value_status"] == "unparsed" or row["unit"] is None) and len(unresolved[indicator]) < 20:
            unresolved[indicator].append(row["evidence_ref"])
    for indicator in INDICATORS:
        findings = tuple(finding for finding in dataset.assessment.findings if indicator in finding.split(":"))
        status = ("missing" if not counts[indicator]["monthly"] else "failed"
                  if findings or indicator in unresolved else "processed")
        context.record(indicator, group=_GROUP, status=status,
                       detail={"section_findings": findings, "frequencies": dict(counts[indicator]),
                               "value_statuses": dict(value_statuses[indicator]),
                               "unresolved_evidence_sample": unresolved.get(indicator, ())})
    return {indicator: dict(count) for indicator, count in counts.items()}


def _extract(context, original, issue):
    box = context.box
    with context.invoke("operation.series.extract_workbook", inputs={"material": original},
                    target=SOURCE, parameters={"issue_id": issue, "required_indicators": INDICATORS}) as result:
        result.require()
        reference = result.accepted_use("dataset")
        dataset = result.output("dataset")
    with context.invoke("operation.dataset.retain", inputs={"dataset": box.evidence.bind(reference),
            "destination": context.relative(context.workspace / "retained" / "observations" / issue)}) as retained:
        representation = retained.require().output("reference")
    return reference, dataset, representation


def _delivery_failure(context, product_key, error):
    if getattr(error, "outcome", None) == "cancelled":
        raise error
    diagnostic = getattr(error, "diagnostic", None) or {
        "code": getattr(error, "code", "rosstat.kep2.delivery_failed"), "message": str(error)}
    if getattr(error, "outcome", None) == "unknown":
        context.fail_product(product_key, status="unknown", diagnostic=diagnostic)
    else:
        context.unavailable_product(product_key, diagnostic=diagnostic)


def _deliver(context, reference, outputs, include_evidence, include_metadata):
    box = context.box
    options = {"observation_query": ObservationQuery(filters={"indicator_id": INDICATORS, "measure": MEASURES}),
               "workbook_settings": {"sheet_name": "Росстат", "headers": ("Показатель", "Тип значения"),
                   "header_row": 4, "freeze_panes": "C5", "number_format": "#,##0.0",
                   "title": "КРАТКОСРОЧНАЯ СТАТИСТИКА РОССТАТА", "subtitle": "Ежемесячные показатели",
                   "include_evidence": include_evidence, "include_metadata": include_metadata,
                   "include_empty_periods": True}}
    with phase(context, 'rendering'), context.invoke("command.view.prepare", inputs={"dataset": box.evidence.bind(reference)},
                    target=PRODUCT, parameters=options) as prepared:
        view = box.evidence.bind(prepared.require().accepted_use("view"))
    destination = context.relative(context.workspace / 'retained' / 'products' / 'kep2')
    jobs = tuple((extension, 'operation.product.retain', {
                  'inputs': {'view': view, 'destination': destination}, 'target': PRODUCT,
                  'parameters': {'format': extension}}) for extension in outputs)
    retained = {}
    with phase(context, 'rendering'), context.completed(jobs, window=parallelism(context)) as results:
        for extension, product in results:
            try:
                retained[extension] = product.require().output('reference')
            except StratboxError as error:
                _delivery_failure(context, extension, error)
    for extension, name in outputs.items():
        if extension not in retained:
            continue
        try:
            context.materialize(retained[extension], name, product_key=extension)
        except (StratboxError, OSError, RuntimeError, ValueError) as error:
            _delivery_failure(context, extension, error)


def run(context, *, source, issue=None, output_filename="rosstat_output.xlsx",
        include_evidence=True, include_metadata=True, include_csv=False):
    """Retain source and all frequencies, then render the selected monthly product."""
    path = Path(source).expanduser().resolve()
    if path.suffix.casefold() != ".xlsx":
        raise ValueError("The KEP2 source must be an XLSX workbook.")
    issue = path.stem if issue is None else issue
    if not isinstance(issue, str) or re.fullmatch(r"[0-9]{4}-[0-9]{2}", issue) is None:
        raise ValueError("Use YYYY-MM for the KEP2 publication issue.")
    date.fromisoformat(issue + "-01")
    if (not isinstance(output_filename, str) or Path(output_filename).suffix.casefold() != ".xlsx"
            or any(char in output_filename for char in "/\\:")):
        raise ValueError("Use a plain XLSX filename for the KEP2 result.")
    if any(type(value) is not bool for value in (include_evidence, include_metadata, include_csv)):
        raise TypeError("Output switches must be booleans.")

    context.allow_partial = True
    context.expect(_GROUP, INDICATORS, source=SOURCE + ":" + issue, phase="extraction")
    outputs = {"xlsx": output_filename}
    if include_csv:
        outputs["csv"] = Path(output_filename).with_suffix(".csv").name
    for extension, name in outputs.items():
        context.require_product(extension, name)

    with phase(context, 'discovery'):
        state_results, links, latest = _source_state(context.box, issue)
    local = None
    if context.mode == "refresh" or path.is_file():
        with phase(context, 'acquisition'):
            local = _read_original(context, path, issue)
    saved = next(_original_references(context, state_results, local.identity if local else latest), None)
    if saved is None and local is None:
        raise FileNotFoundError(f"Missing KEP2 workbook for {issue}: {path}")
    if saved is None:
        with phase(context, 'acquisition'), context.invoke("command.artifact.commit", inputs={"material": local,
                "destination": context.relative(context.workspace / "retained" / "originals" / issue)}) as original:
            saved = original.require().output("reference")

    reference, dataset, representation, cache = (None, None, None, "requested_recompute")
    if context.mode in {"update", "offline"}:
        reference, dataset, representation, cache = _matching_dataset(context, issue, state_results, links, saved.identity)
    reused = reference is not None
    if not reused:
        with phase(context, 'extraction'):
            reference, dataset, representation = _extract(context, local or saved, issue)

    counts = _record_coverage(context, dataset)
    _deliver(context, reference, outputs, include_evidence, include_metadata)

    return {"issue": issue, "original_sha256": saved.identity.sha256, "original_effect_id": saved.effect_id,
        "observation_sha256": representation.identity.sha256, "observation_effect_id": representation.effect_id,
        "dataset_identity": reference.value_identity, "observations": len(dataset.rows),
        "frequencies": dict(Counter(row["frequency"] for row in dataset.rows)), "indicator_frequencies": counts,
        "value_statuses": dict(Counter(row["value_status"] for row in dataset.rows)),
        "qualification": dataset.assessment.status, "findings": dataset.assessment.findings,
        "reused_observations": reused, "observation_cache": cache}
