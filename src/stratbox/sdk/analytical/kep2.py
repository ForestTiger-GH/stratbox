"""Prepare the monthly Rosstat KEP2 product from an exact local workbook."""

from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
import re

from stratbox.actions.scenarios.kep2.render import PRODUCT, representation_key
from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS, KEP2_MEASURES
from stratbox.shared.data.expectations import ExpectationSet
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import ProcessingBasis, ProcessingGoal, ProcessingRequirement, SourceStateKey
from stratbox.shared.data.qualifications import QualificationRequirement, ScopeRef
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import ObservationQuery
from stratbox.shared.errors import StratboxError, StratboxValueError, diagnostic_view

from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical._retained import _available, _read_pages, _unavailable_reason


SOURCE = "rosstat.short_term_indicators"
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
    first = None
    for page in _read_pages(box, (key,), horizon):
        if first is None:
            first = page
        results.update((result.accepted_value_id, result) for result in page.results)
        for link in page.matching_links:
            if link.key == key:
                links[link.accepted_value_id].add((link.material_identity, link.qualification))
        observations.extend(observation for observation in page.observations
                            if observation.key == key and observation.material_identity is not None)
    latest = max(observations, key=lambda observation: (observation.observed_at, observation.sequence), default=None)
    return (tuple(sorted(results.values(), key=lambda result: result.sequence, reverse=True)),
            links, None if latest is None else latest.material_identity, first)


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


def _matching_dataset(context, issue, results, links, material_identity, state):
    box = context.box
    candidates = {result.accepted_value_id: result for result in results
        if result.action_id == 'command.observations.validate' and result.output_name == 'dataset'
        and result.persistent and result.payload_durability == 'durable'
        and (material_identity, 'domain_validated') in links[result.accepted_value_id]}
    miss = 'no_qualified_observations'
    key = SourceStateKey(SOURCE, issue, 'main_workbook')
    scope = ScopeRef('source', SOURCE)
    for basis_identity in dict.fromkeys(result.basis_identity for result in candidates.values()):
        # A caller-selected local workbook is pinned by bytes. A separate
        # publisher revision order need not exist to verify suitability.
        requirement = ProcessingRequirement('observations', basis_identity, persistent=False,
            output_name='dataset', currentness='not_required', scope=scope,
            qualifications=(QualificationRequirement('valid_observations', scope),), source_key=key)
        with context.invoke('command.processing.assess', inputs={
                'goal': ProcessingGoal(key, (requirement,)), 'state': state,
                'basis': ProcessingBasis(input_identity=material_identity.sha256),
                'evaluation_time': datetime.now(timezone.utc), 'max_bytes': 16 * 1024**2}) as assessed:
            decision, = assessed.require().output('decisions')
        reference = decision.accepted_use
        if decision.status != 'fulfilled' or reference.accepted_value_id not in candidates:
            miss = decision.reasons[0]
            continue
        result = candidates[reference.accepted_value_id]
        if box.evidence.read(result.manifest_ref).get('basis_build_identity') != box.build_identity:
            miss = 'build_changed'
            continue
        retained = result.retained_reference
        if not isinstance(retained, ImmutableMaterialRef):
            miss = 'observation_representation_unavailable'
            continue
        if (unusable := _unavailable_reason(box, context.store, retained)) is not None:
            miss = unusable
            continue
        try:
            dataset = box.evidence.value(reference, max_bytes=256 * 1024**2)
        except StratboxValueError as exc:
            if exc.code not in {'evidence.payload_unavailable', 'evidence.object_missing', 'evidence.object_limit'}:
                raise
            miss = exc.code
            continue
        if (dataset.source_id != SOURCE or dataset.issue_id != issue or not any(
                use.coordinate.material_identity == material_identity and use.coordinate.asset_id == 'main_workbook'
                for use in dataset.source_uses)):
            miss = 'observation_source_basis_mismatch'
            continue
        attestation = dataset.semantics.get('workbook_read_attestation')
        if (not isinstance(attestation, tuple) or len(attestation) != 3
                or attestation[0] != 'workbook.physical.v2' or attestation[1] not in {'xlsx', 'xlsm'}
                or not isinstance(attestation[2], tuple)
                or not {'numeric_lexemes', 'formula_expressions', 'selected_sheet_scope'}.issubset(attestation[2])):
            miss = 'workbook_read_attestation_insufficient'
            continue
        return reference, dataset, retained, 'validated_observation_hit'
    return None, None, None, miss


def _frequency_counts(statuses):
    total = sum(statuses.values())
    if not total:
        status = "absent"
    elif statuses["reported"]:
        status = "observed"
    elif statuses["blank"] == total:
        status = "unconfirmed"
    elif statuses["not_applicable"] and statuses["blank"] + statuses["not_applicable"] == total:
        status = "not_applicable"
    else:
        status = "missing"
    return {"status": status, "positions": total, "reported": statuses["reported"], "statuses": dict(statuses)}


def _record_coverage(context, dataset):
    counts = defaultdict(Counter)
    statuses = defaultdict(Counter)
    unresolved = defaultdict(list)
    for row in dataset.rows:
        indicator = row["indicator_id"]
        frequency = row["frequency"]
        counts[indicator][frequency] += 1
        statuses[indicator, frequency][row["value_status"]] += 1
        if (row["value_status"] == "unparsed" or row["unit"] is None) and len(unresolved[indicator]) < 20:
            unresolved[indicator].append(row["evidence_ref"])
    coverage = {}
    for indicator in INDICATORS:
        findings = tuple(finding for finding in dataset.assessment.findings if indicator in finding.split(":"))
        coverage[indicator] = {key: _frequency_counts(statuses[indicator, key])
                               for key in ("annual", "quarterly", "monthly")}
        monthly = coverage[indicator]["monthly"]["status"]
        status = ("missing" if not counts[indicator] else "failed" if findings or indicator in unresolved
                  else "processed" if monthly in {"observed", "not_applicable"} else "missing")
        context.record(indicator, group=_GROUP, status=status,
                       detail={"section_findings": findings, "frequencies": dict(counts[indicator]),
                               "frequency_coverage": coverage[indicator],
                               "value_statuses": dict(sum((statuses[indicator, key]
                                                          for key in coverage[indicator]), Counter())),
                               "unresolved_evidence_sample": unresolved.get(indicator, ())})
    return {indicator: dict(count) for indicator, count in counts.items()}, coverage


def _extract(context, original, issue):
    destination = context.relative(context.workspace / "retained" / "observations" / issue)
    with context.invoke("scenario.series.refresh", inputs={"material": original, "destination": destination},
                    target=SOURCE, parameters={"format": "xlsx", "issue_id": issue, "required_indicators": INDICATORS,
                        "workbook_read_profile": "exact_source", "workbook_sheet_scope": "method"}) as result:
        result.require()
        return result.accepted_use("dataset"), result.output("dataset"), result.output("reference")


def _delivery_failure(context, product_key, error):
    if getattr(error, "outcome", None) == "cancelled":
        raise error
    occurrence = getattr(error, 'diagnostic', None)
    diagnostic = diagnostic_view(occurrence) if occurrence is not None else {
        'code': getattr(error, 'code', 'rosstat.kep2.delivery_failed'), 'message': str(error)}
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
    destination = context.relative(context.workspace / 'retained' / 'products' / 'kep2')
    retained, bases = {}, {}
    if context.capture is not None:
        from stratbox.sdk.analytical.history.replay import cached_product, remember_product
        for extension in outputs:
            basis = ('scenario.kep2.render', PRODUCT, extension, reference.value_identity, options)
            bases[extension] = basis
            prior = cached_product(context, basis)
            if prior is not None:
                retained[extension] = prior
    reused = tuple(retained)
    pending = tuple(ext for ext in outputs if ext not in retained)
    if pending:
        expectation = ExpectationSet(PRODUCT, reference.value_identity,
            required=tuple(representation_key(extension) for extension in pending), closed=True)
        with phase(context, 'rendering'), context.invoke('scenario.kep2.render', inputs={
                'dataset': box.evidence.bind(reference), 'destination': destination,
                'expectation': expectation}, target=PRODUCT, parameters=options) as result:
            if result.outcome == 'cancelled':
                result.require()
            for extension in pending:
                if extension in result.outputs:
                    retained[extension] = result.output(extension)
                    if extension in bases:
                        remember_product(context, bases[extension], result, output=extension)
                else:
                    try:
                        result.require()
                        raise StratboxValueError('product.requirements_invalid')
                    except StratboxError as error:
                        _delivery_failure(context, extension, error)
    # Rendering is complete when the representation is available. The product
    # inventory owns delivery, including failures while copying a ready file.
    for extension in outputs:
        available = extension in retained
        context.record(extension, group='requested_formats',
                       status='processed' if available else 'failed',
                       detail=('reused' if extension in reused else 'rendered') if available else 'unavailable')
    for extension, name in outputs.items():
        if extension not in retained:
            continue
        try:
            context.materialize(retained[extension], name, product_key=extension)
        except (StratboxError, OSError, RuntimeError, ValueError) as error:
            _delivery_failure(context, extension, error)
    return reused


def run(context, *, source, issue=None, output_filename="rosstat_output.xlsx",
        include_evidence=True, include_metadata=True, include_csv=False, formats=None, allow_partial=True):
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

    from stratbox.sdk.analytical.formats import requested_formats
    if type(allow_partial) is not bool:
        raise TypeError("allow_partial must be boolean.")
    context.allow_partial = allow_partial
    context.expect(_GROUP, INDICATORS, source=SOURCE + ":" + issue, phase="extraction")
    requested = requested_formats(formats, include_csv)
    outputs = {key: output_filename if key == 'xlsx' else Path(output_filename).with_suffix('.csv').name
               for key in requested}
    context.expect('requested_formats', requested, source=PRODUCT + ':' + issue, phase='rendering')
    for extension, name in outputs.items():
        context.require_product(extension, name)

    with phase(context, 'discovery'):
        state_results, links, latest, state = _source_state(context.box, issue)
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

    if context.capture is not None:
        parent = context.capture.original(SOURCE, issue, saved, path.name, asset_id='main_workbook')
    reference, dataset, representation, cache = (None, None, None, "requested_recompute")
    if context.mode in {"update", "offline"}:
        reference, dataset, representation, cache = _matching_dataset(context, issue, state_results, links, saved.identity, state)
    reused = reference is not None
    if not reused:
        with phase(context, 'extraction'):
            reference, dataset, representation = _extract(context, local or saved, issue)

    if context.capture is not None:
        context.capture.records(SOURCE, issue, dataset, reference, source_sha256=saved.identity.sha256,
                                parent=parent, asset_id='main_workbook')
    counts, coverage = _record_coverage(context, dataset)
    reused_formats = _deliver(context, reference, outputs, include_evidence, include_metadata)

    return {"issue": issue, "original_sha256": saved.identity.sha256, "original_effect_id": saved.effect_id,
        "observation_sha256": representation.identity.sha256, "observation_effect_id": representation.effect_id,
        "dataset_identity": reference.value_identity, "observations": len(dataset.rows),
        "frequencies": dict(Counter(row["frequency"] for row in dataset.rows)), "indicator_frequencies": counts,
        "value_statuses": dict(Counter(row["value_status"] for row in dataset.rows)),
        "indicator_coverage": coverage,
        "qualification": dataset.assessment.status, "findings": dataset.assessment.findings,
        "requested_formats": requested, "reused_formats": reused_formats, "reused_observations": reused, "observation_cache": cache}
