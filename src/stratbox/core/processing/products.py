"""Read product state through existing exact lifecycle and canonical indexes."""
from __future__ import annotations

from dataclasses import replace

from stratbox.shared.data.lifecycle import CurrentnessRequest, CurrentnessAssessment
from stratbox.shared.data.product_lifecycle import (
    AvailabilityObservation, ProductAvailabilityRequest, ProductCorrectionRequest,
    ProductHistoryQuery, ProductImpactPage, ProductImpactRequest, ProductEdition,
    ProductUseAssessment, ProductUseRequest,
)
from stratbox.shared.data.qualifications import QualificationRequirement, ScopeRef
from stratbox.shared.errors import StratboxError, StratboxValueError
from stratbox.core.publication.authority import ProductReadBudget


def publication_status(provider, reference, slot, cut, *, max_scan=10000, max_bytes=4*1024**2, budget=None):
    """Separate the exact current pointer from historical withdrawal evidence."""
    token = provider.product_token(slot, cut=cut, max_bytes=budget.remaining if budget is not None else max_bytes)
    if budget is not None:
        from stratbox.shared.data.codecs.canonical import canonical_tree
        from stratbox.shared.identity import canonical_manifest_bytes
        budget.charge(size=len(canonical_manifest_bytes(canonical_tree(token))), scanned=1)
    if token.current == reference:
        return 'current', token, True
    scans = budget.scans_left if budget is not None else max_scan
    page = provider.product_history(ProductHistoryQuery(slot, cut=cut,
        limit=min(scans, 10000), scan_limit=scans,
        max_bytes=budget.remaining if budget is not None else max_bytes))
    if budget is not None:
        budget.charge(size=page.bytes_used, scanned=page.scanned)
    if not page.complete:
        return 'unknown', token, False
    status = 'unpublished'
    for receipt in page.records:
        if receipt.operation == 'withdraw' and receipt.edition == reference:
            status = 'withdrawn'
        elif receipt.edition == reference and receipt.operation in {'publish', 'replace'}:
            status = 'historical'
        elif receipt.operation == 'replace' and receipt.previous.current == reference and status != 'withdrawn':
            status = 'superseded'
    return status, token, True


def _availability(provider, request, edition, budget):
    observed, seen = [], set()
    for member in edition.manifest.members:
        binding = member.artifact
        if binding is None or binding.identity in seen:
            continue
        seen.add(binding.identity)
        budget.charge(scanned=1)
        result = provider.available(binding.reference, max_bytes=budget.remaining)
        budget.charge(size=result.get('bytes_used', 0))
        status = result.get('status', 'unknown')
        if status not in {'available', 'missing', 'changed', 'denied', 'unavailable', 'unknown'}:
            status = 'unknown'
        identity = result.get('observed_identity')
        if status == 'available':
            identity = binding.byte_identity
        if status == 'changed' and identity is None:
            status = 'unknown'
        observed.append(AvailabilityObservation(request.edition, binding.reference,
            binding.byte_identity, request.checked_at, status, identity))
    return tuple(observed)


def _exact_edition(provider, reference, budget):
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.identity import canonical_manifest_bytes
    header = provider.product_edition_record(reference, max_bytes=budget.remaining)
    budget.charge(size=len(canonical_manifest_bytes(canonical_tree(header))), scanned=1)
    edition = budget.value(reference)
    if not isinstance(edition, ProductEdition):
        raise StratboxValueError('product.edition_invalid')
    return edition


def product_availability(provider, request):
    if not isinstance(request, ProductAvailabilityRequest):
        raise StratboxValueError('product.query_invalid')
    budget = ProductReadBudget(provider, request.max_bytes, request.max_scan)
    edition = _exact_edition(provider, request.edition, budget)
    return _availability(provider, request, edition, budget)


def assess_product(provider, request):
    if not isinstance(request, ProductUseRequest):
        raise StratboxValueError('product.query_invalid')
    budget = ProductReadBudget(provider, request.max_bytes, request.max_scan)
    try:
        return _assess_product(provider, request, budget)
    except StratboxError as error:
        if error.code not in {'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit',
                'evidence.payload_unavailable'}:
            raise
        currentness = CurrentnessAssessment(request.edition, 'unknown', request.knowledge_cut,
            request.evaluated_at, request.scope, request.policy, (error.code,), complete=False,
            scanned=budget.scanned, bytes_used=budget.used)
        return ProductUseAssessment(request.edition, request.purpose, request.policy,
            request.knowledge_cut, 'unknown', 'unknown', currentness, reasons=(error.code,))


def _assess_product(provider, request, budget):
    edition = _exact_edition(provider, request.edition, budget)
    product_scope = ScopeRef('product', edition.slot.identity)
    if request.scope not in {product_scope, edition.manifest.scope.coverage_scope}:
        raise StratboxValueError('product.query_invalid')
    policy = edition.manifest.requirements.policy
    if set(request.permitted_assumptions) - set(policy.permitted_assumptions):
        raise StratboxValueError('product.query_invalid')
    status, token, state_complete = publication_status(provider, request.edition,
        edition.slot, request.knowledge_cut, budget=budget)
    requirement = QualificationRequirement('product_publication_eligibility', product_scope,
        allowed_outcomes=('pass', 'conditional') if request.permitted_assumptions else ('pass',),
        permitted_assumptions=request.permitted_assumptions)
    currentness = provider.currentness(CurrentnessRequest(request.edition, product_scope,
        request.knowledge_cut, request.evaluated_at, policy=request.policy,
        max_scan=budget.scans_left, max_bytes=budget.remaining,
        permitted_assumptions=request.permitted_assumptions, required_qualifications=(requirement,)))
    budget.charge(size=currentness.bytes_used, scanned=currentness.scanned)
    reasons = list(currentness.reasons)
    qualification = ('invalidated' if currentness.status == 'invalidated'
        else 'disputed' if currentness.status == 'disputed'
        else edition.qualification.outcome if currentness.complete else 'unknown')
    availability = ()
    available_complete = True
    if request.require_available:
        try:
            availability = _availability(provider, ProductAvailabilityRequest(request.edition,
                request.evaluated_at, max_scan=request.max_scan, max_bytes=request.max_bytes), edition, budget)
        except StratboxError as error:
            if error.code not in {'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit'}:
                raise
            available_complete = False
            reasons.append(error.code)
        if any(value.status != 'available' for value in availability):
            reasons.append('product.retention_required')
        if any(value.status in {'unknown', 'unavailable', 'denied'} for value in availability):
            available_complete = False
    complete = state_complete and currentness.complete and available_complete
    published = status == 'current' if request.purpose in {'current', 'delivery', 'correction'} else status in {
        'current', 'historical', 'superseded'}
    if not published:
        reasons.append('product.publication_rejected')
    usable = (complete and published and qualification in {'pass', 'conditional'}
        and currentness.status in ({'current'} if request.policy == 'latest' else {'current', 'historical'})
        and (not request.require_available or all(item.status == 'available' for item in availability)))
    return ProductUseAssessment(request.edition, request.purpose, request.policy,
        request.knowledge_cut, status, qualification, currentness, availability,
        tuple(dict.fromkeys(reasons)), complete, usable, token)


def product_impact(provider, request):
    if not isinstance(request, ProductImpactRequest):
        raise StratboxValueError('product.query_invalid')
    # Reserve room for exact edition metadata after the existing graph walk.
    graph_budget = max(1, request.impact.max_bytes // 2)
    impact = provider.impact(replace(request.impact, max_bytes=graph_budget))
    remaining = request.impact.max_bytes - impact.bytes_used
    editions, complete = [], impact.complete
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.identity import canonical_manifest_bytes
    for member in impact.affected:
        try:
            record = provider.product_edition_record(member.accepted_use, max_bytes=max(1, remaining))
        except StratboxError as error:
            if error.code in {'product.edition_missing', 'product.edition_invalid'}:
                continue
            if error.code in {'evidence.page_limit', 'evidence.object_limit'}:
                complete = False
                break
            raise
        size = len(canonical_manifest_bytes(canonical_tree(record)))
        if size > remaining:
            complete = False
            break
        remaining -= size
        if request.product_id is None or record.slot.product_id == request.product_id:
            editions.append(record)
    return ProductImpactPage(impact, tuple(editions), complete, impact.cursor)


def plan_correction(provider, request):
    """Prepare finite explicit targets; no effect, automatic replacement or send."""
    if not isinstance(request, ProductCorrectionRequest):
        raise StratboxValueError('product.query_invalid')
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.identity import canonical_manifest_bytes
    budget = ProductReadBudget(provider, request.max_bytes, request.max_scan)
    work, complete, reasons = [], True, ()
    try:
        budget.record(request.evidence)
        for reference in request.editions:
            edition = _exact_edition(provider, reference, budget)
            token = provider.product_token(edition.slot, cut=request.knowledge_cut, max_bytes=budget.remaining)
            budget.charge(size=len(canonical_manifest_bytes(canonical_tree(token))), scanned=1)
            work.append({'edition': reference, 'slot': edition.slot,
                'expected_token': token, 'reason': request.reason, 'evidence': request.evidence,
                'requested_transition': 'withdraw' if request.withdraw else 'replace',
                'required_action': 'command.release.withdraw' if request.withdraw else 'operation.product.build'})
    except StratboxError as error:
        if error.code not in {'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit',
                'evidence.payload_unavailable'}:
            raise
        complete, reasons = False, (error.code,)
    return {'request': request, 'work': tuple(work), 'complete': complete,
            'next_offset': None if complete else len(work), 'reasons': reasons,
            'scanned': budget.scanned, 'bytes_used': budget.used,
            'effects_performed': False, 'delivery_requested': False}
