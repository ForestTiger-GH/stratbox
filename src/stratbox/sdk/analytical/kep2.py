"""Prepare the monthly Rosstat KEP2 product from an exact local workbook."""

from collections import Counter
from datetime import date
from pathlib import Path
import re

from stratbox.domains.rosstat.common.kep2 import KEP2_INDICATORS, KEP2_MEASURES
from stratbox.sdk.analytical._retained import _available
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import ObservationQuery
from stratbox.shared.errors import StratboxValueError

from ._measurements import phase
from ._parallel import completed, parallelism


SOURCE = "rosstat.short_term_indicators"
PRODUCT = "rosstat.kep2.monthly"
MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
INDICATORS = tuple(item.id for item in KEP2_INDICATORS)
MEASURES = tuple(item[0] for item in KEP2_MEASURES)
MAX_SOURCE_BYTES = 64 * 1024**2


def _read_original(box, path, issue):
    location = PublicationAsset(SOURCE, issue, "main_workbook", path.as_posix(), "xlsx",
                                {"media_type": MEDIA_TYPE, "filename": path.name})
    with box.invoke("command.material.read", inputs={"location": location},
                    parameters={"max_bytes": MAX_SOURCE_BYTES}) as opened:
        return opened.require().output("material")


def _source_state(box, issue):
    box.state.advance()
    key = SourceStateKey(SOURCE, issue, "main_workbook")
    page = box.state.read((key,), stages=("retained", "observations"), view="current", limit=200)
    return key, tuple(sorted(page.results, key=lambda result: result.sequence, reverse=True))


def _original_references(results):
    return tuple(result.retained_reference for result in results
        if result.stage == "retained" and isinstance(result.retained_reference, ImmutableMaterialRef)
        and result.retained_reference.metadata.get("media_type") == MEDIA_TYPE
        and result.retained_reference.metadata.get("asset_id") == "main_workbook")


def _matching_dataset(box, key, results, material_identity):
    for result in results:
        if (result.action_id != "command.observations.validate" or result.output_name != "dataset"
                or not result.persistent or result.payload_durability != "durable"
                or not result.assessment_complete):
            continue
        manifest = box.evidence.read(result.manifest_ref)
        if manifest.get("basis_build_identity") != box.build_identity:
            continue
        reference = result.accepted_use_ref
        links = box.state.links(reference, keys=(key,))
        if any(link.material_identity == material_identity
               and link.qualification == "domain_validated" for link in links.matching_links):
            try:
                dataset = box.evidence.value(reference, max_bytes=256 * 1024**2)
            except StratboxValueError as exc:
                if exc.code not in {"evidence.payload_unavailable", "evidence.object_missing", "evidence.object_limit"}:
                    raise
            else:
                return reference, dataset, result.retained_reference.identity.sha256
    return None, None, None


def _record_coverage(context, dataset):
    observed = {row["indicator_id"] for row in dataset.rows}
    for indicator in INDICATORS:
        findings = tuple(finding for finding in dataset.assessment.findings if indicator in finding.split(":"))
        if indicator not in observed:
            context.record(indicator, status="missing", detail={"section_findings": findings})
        elif findings:
            context.record(indicator, status="failed", detail={"section_findings": findings})
        else:
            context.record(indicator, status="processed")


def _extract(context, original, issue):
    box = context.box
    with box.invoke("operation.series.extract_workbook", inputs={"material": original},
                    target=SOURCE, parameters={"issue_id": issue, "required_indicators": INDICATORS}) as result:
        result.require()
        reference = result.accepted_use("dataset")
        dataset = result.output("dataset")
    with box.invoke("operation.dataset.retain", inputs={"dataset": box.evidence.bind(reference),
            "destination": context.relative(context.workspace / "retained" / "observations" / issue)}) as retained:
        digest = retained.require().output("reference").identity.sha256
    return reference, dataset, digest


def _deliver(context, reference, output_filename, include_evidence, include_metadata, include_csv):
    box = context.box
    options = {"observation_query": ObservationQuery(filters={"indicator_id": INDICATORS, "measure": MEASURES}),
               "workbook_settings": {"sheet_name": "Росстат", "headers": ("Показатель", "Тип значения"),
                   "header_row": 4, "freeze_panes": "C5", "number_format": "#,##0.0",
                   "title": "КРАТКОСРОЧНАЯ СТАТИСТИКА РОССТАТА", "subtitle": "Ежемесячные показатели",
                   "include_evidence": include_evidence, "include_metadata": include_metadata,
                   "include_empty_periods": True}}
    with phase(context, 'rendering'), box.invoke("command.view.prepare", inputs={"dataset": box.evidence.bind(reference)},
                    target=PRODUCT, parameters=options) as prepared:
        view = box.evidence.bind(prepared.require().accepted_use("view"))
    outputs = [("xlsx", output_filename)]
    if include_csv:
        outputs.append(("csv", Path(output_filename).with_suffix(".csv").name))
    destination = context.relative(context.workspace / 'retained' / 'products' / 'kep2')
    jobs = tuple((name, 'operation.product.retain', {
                  'inputs': {'view': view, 'destination': destination}, 'target': PRODUCT,
                  'parameters': {'format': extension}}) for extension, name in outputs)
    retained = {}
    with phase(context, 'rendering'), completed(box, jobs, window=parallelism(context)) as results:
        for name, product in results:
            retained[name] = product.require().output('reference')
    for _, name in outputs:
        context.materialize(retained[name], name)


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

    box = context.box
    key, state_results = _source_state(box, issue)
    originals = tuple(ref for ref in _original_references(state_results) if _available(box, context.store, ref))
    saved = originals[0] if originals else None
    local = None
    if context.mode == "refresh" or path.is_file() and (context.mode != "rebuild" or saved is None):
        with phase(context, 'acquisition'):
            local = _read_original(box, path, issue)
        saved = next((ref for ref in originals if ref.identity == local.identity), None)
    if local is None and saved is None:
        raise FileNotFoundError(f"Missing KEP2 workbook for {issue}: {path}")

    if saved is None:
        with phase(context, 'acquisition'), box.invoke("command.artifact.commit", inputs={"material": local,
                "destination": context.relative(context.workspace / "retained" / "originals" / issue)}) as original:
            saved = original.require().output("reference")

    reference, dataset, data_digest = (None, None, None)
    if context.mode in {"update", "offline"}:
        reference, dataset, data_digest = _matching_dataset(box, key, state_results, saved.identity)
    reused = reference is not None
    if reference is None:
        with phase(context, 'extraction'):
            reference, dataset, data_digest = _extract(context, local or saved, issue)

    _record_coverage(context, dataset)
    _deliver(context, reference, output_filename, include_evidence, include_metadata, include_csv)

    return {"issue": issue, "original_sha256": saved.identity.sha256, "observation_sha256": data_digest,
        "dataset_identity": reference.value_identity, "observations": len(dataset.rows),
        "frequencies": dict(Counter(row["frequency"] for row in dataset.rows)),
        "value_statuses": dict(Counter(row["value_status"] for row in dataset.rows)),
        "qualification": dataset.assessment.status, "findings": dataset.assessment.findings,
        "reused_observations": reused}
