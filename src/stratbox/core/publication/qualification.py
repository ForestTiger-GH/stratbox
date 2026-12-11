"""Product eligibility from exact accepted evidence and independent duties."""
from __future__ import annotations

from datetime import datetime, timezone

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import QualificationFinding, QualificationRequirement, ScopeRef
from stratbox.shared.data.product_lifecycle import ProductAssessment, ProductCandidate, ProductEdition
from stratbox.shared.errors import StratboxError, StratboxValueError
from .authority import ProductReadBudget, accepted_input, dimensions, verify_artifact

_LIMITS = frozenset({'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit',
                    'evidence.payload_limit', 'evidence.payload_unavailable'})


def _target_matches(record, value, identifiers):
    if not identifiers:
        return True
    from stratbox.actions.model.targets import CalculationTarget, ProductTarget, SeriesTarget, FeedTarget
    identity = record.get('producer_target_identity')
    return (getattr(value, 'source_id', None) in identifiers or any(
        identity == fingerprint(kind(identifier)) for identifier in identifiers
        for kind in (CalculationTarget, ProductTarget, SeriesTarget, FeedTarget)))


def _requirements(rule, value, record, claims, assumptions):
    requirements = list(rule.qualifications)
    allowed_scopes = {*rule.target_ids, getattr(value, 'source_id', None)} - {None}
    for kind in rule.required_qualification_kinds:
        matches = tuple(claim for claim in claims if claim.kind == kind
            and claim.outcome in {'pass', 'conditional'}
            and (not allowed_scopes or claim.scope.key in allowed_scopes)
            and set(claim.assumptions) <= set(assumptions))
        if not matches:
            raise StratboxValueError('product.member_unqualified')
        claim = min(matches, key=lambda item: (item.outcome != 'pass', item.identity))
        requirements.append(QualificationRequirement(kind, claim.scope, claim.rule,
            allowed_outcomes=('pass', 'conditional') if assumptions else ('pass',),
            permitted_assumptions=assumptions))
    if any(not any(requirement.matches(claim) for claim in claims) for requirement in requirements):
        raise StratboxValueError('product.member_unqualified')
    return tuple(dict.fromkeys(requirements))


def _member(candidate, member, rule, budget, cut, *, policy, assumptions, context, physical,
            verify_representation=True):
    manifest = candidate.manifest
    record = budget.record(member.content)
    value = budget.value(member.content)
    type_id = getattr(type(value), '__semantic_type_id__', type(value).__module__ + ':' + type(value).__qualname__)
    if (type_id not in rule.allowed_types
            or rule.producer_ids and record.get('producer_action_id') not in rule.producer_ids
                and record.get('producer_method_identity') not in {fingerprint(item) for item in rule.producer_ids}
            or not _target_matches(record, value, rule.target_ids)):
        raise StratboxValueError('product.member_unqualified')
    semantics = getattr(value, 'semantics', {})
    if (any(semantics.get(key) != expected for key, expected in rule.required_semantics)
            or rule.native_type_id is not None and getattr(type(getattr(value, 'native', None)),
                '__semantic_type_id__', None) != rule.native_type_id):
        raise StratboxValueError('product.member_unqualified')
    from stratbox.shared.data.datasets.models import SourceDataset, DerivedDataset, IntegratedDataset
    assessment = getattr(value, 'assessment', None)
    if isinstance(value, SourceDataset) and not isinstance(value, (DerivedDataset, IntegratedDataset)) and assessment is not None:
        if assessment.status not in {'complete', 'partial'}:
            raise StratboxValueError('product.member_unqualified')
        if assessment.status == 'partial' and (rule.completeness == 'complete'
                or not manifest.requirements.policy.allow_known_partial):
            raise StratboxValueError('product.member_unqualified')
    page = budget.provider.qualifications(member.content, limit=min(10000, budget.scans_left),
        scan_limit=budget.scans_left, max_bytes=budget.remaining, cut=cut)
    budget.charge(size=page.bytes_used, scanned=page.scanned)
    if not page.complete:
        raise StratboxValueError('evidence.scan_limit')
    claims = tuple(claim for claim in page.claims if claim.subject.accepted_use == member.content)
    obligations = _requirements(rule, value, record, claims, assumptions)
    scopes = tuple(dict.fromkeys(requirement.scope for requirement in obligations))
    # A finite originals-only contract can intentionally require physical
    # retention without asserting scientific interpretation or latest science.
    if not scopes and manifest.requirements.policy.require_current:
        scopes = tuple(dict.fromkeys(claim.scope for claim in claims
            if claim.outcome in {'pass', 'conditional'}))
        if not scopes:
            raise StratboxValueError('product.member_unqualified')
    evaluated = manifest.scope.evaluated_at or datetime.now(timezone.utc)
    for scope in scopes:
        required = tuple(requirement for requirement in obligations if requirement.scope == scope)
        current = budget.provider.currentness(CurrentnessRequest(member.content, scope, cut, evaluated,
            policy=policy, max_scan=budget.scans_left, max_bytes=budget.remaining,
            qualification_only=not manifest.requirements.policy.require_current,
            required_qualifications=required, permitted_assumptions=assumptions))
        budget.charge(size=current.bytes_used, scanned=current.scanned)
        if not current.complete or current.status not in ({'current'} if policy == 'latest' else {'current', 'historical'}):
            raise StratboxValueError('product.member_unqualified')
    needs_dimensions = bool(rule.required_metrics or rule.required_perimeter or manifest.scope.measurement_window
        or any(relation.kind not in {'same_content', 'distinct_content'}
               for relation in manifest.requirements.cross_member_rules))
    coordinates = dimensions(value, budget) if needs_dimensions else {}
    if rule.required_metrics and not {fingerprint(metric) for metric in rule.required_metrics} <= coordinates['metric']:
        raise StratboxValueError('product.member_unqualified')
    if rule.required_perimeter is not None and coordinates['perimeter'] != {fingerprint(rule.required_perimeter)}:
        raise StratboxValueError('product.member_unqualified')
    period = manifest.scope.measurement_window
    if period is not None:
        # A domain-authored interval has exact typed endpoints. Date labels
        # alone cannot certify an interval or a different measurement kind.
        candidates = {fingerprint(period)}
        if period.as_of is not None:
            candidates.update((fingerprint(period.as_of), fingerprint(period.as_of.isoformat())))
        if not coordinates['period'] or not coordinates['period'] <= candidates:
            raise StratboxValueError('product.member_unqualified')
    if verify_representation and rule.representation_profile_id is not None:
        profile = next(profile for profile in manifest.requirements.profiles
            if profile.profile_id == rule.representation_profile_id)
        if member.artifact is None or member.representation is None:
            raise StratboxValueError('product.artifact_binding_invalid')
        represented = verify_artifact(member.artifact, content=member.content, budget=budget,
            profile=profile, context=context, physical=physical)
        producer = budget.record(member.representation)
        if profile.renderer_id not in {producer.get('producer_action_id'), producer.get('value_kind')} and (
                producer.get('producer_method_identity') != fingerprint(profile.renderer_id)):
            raise StratboxValueError('product.artifact_binding_invalid')
        if profile.required_sheets:
            from io import BytesIO
            from zipfile import ZipFile, BadZipFile
            from xml.etree import ElementTree
            try:
                with ZipFile(BytesIO(represented.data)) as archive:
                    info = archive.getinfo('xl/workbook.xml')
                    if info.file_size > min(budget.remaining, 1024**2):
                        raise StratboxValueError('evidence.page_limit')
                    xml = archive.read(info)
                    budget.charge(size=len(xml))
                    root = ElementTree.fromstring(xml)
                    names = {node.attrib.get('name') for node in root.iter()
                        if node.tag.endswith('}sheet')}
                    if not set(profile.required_sheets) <= names:
                        raise StratboxValueError('product.artifact_binding_invalid')
            except (BadZipFile, KeyError, AttributeError, ElementTree.ParseError) as error:
                raise StratboxValueError('product.artifact_binding_invalid') from error
    elif verify_representation and member.artifact is not None:
        verify_artifact(member.artifact, content=member.content, budget=budget,
                        context=context, physical=physical)
    return coordinates, obligations, tuple(claim for claim in claims
        if any(requirement.matches(claim) for requirement in obligations))


def evaluate_candidate(provider, candidate, candidate_ref, *, cut=None, policy=None,
                       permitted_assumptions=(), context=None, verify_availability=False, budget=None):
    if not isinstance(candidate, ProductCandidate):
        raise StratboxValueError('product.candidate_invalid')
    manifest, coverage = candidate.manifest, candidate.coverage
    requirements = manifest.requirements
    cut = cut or provider.knowledge_cut()
    if candidate_ref.stream_id != cut.stream_id:
        raise StratboxValueError('product.candidate_invalid')
    if context is not None:
        context.product_requirements(requirements)
    if set(permitted_assumptions) - set(requirements.policy.permitted_assumptions):
        raise StratboxValueError('product.candidate_unqualified')
    budget = budget or ProductReadBudget(provider, requirements.limits.max_proof_bytes, requirements.limits.max_scan)
    findings, coordinates, obligations, relied_assumptions = [], {}, [], set()
    complete = True
    actual = {member.key for member in manifest.members}
    hard_missing = any(rule.hard_required and rule.key in requirements.expectation.required
                       and rule.key not in actual for rule in requirements.member_rules)
    if coverage.status == 'conflicted':
        findings.append(QualificationFinding('composition', 'conflicted', 'product.candidate_unqualified'))
    elif coverage.status == 'unknown':
        complete = False
        findings.append(QualificationFinding('composition', 'unknown', 'product.candidate_unqualified'))
    elif (coverage.counts.unexpected or coverage.counts.unsatisfied_groups or hard_missing
            or coverage.status == 'partial' and not requirements.policy.allow_known_partial
            or not manifest.members and not requirements.policy.allow_empty):
        findings.append(QualificationFinding('composition', 'fail', 'product.candidate_unqualified'))
    rules = {rule.key: rule for rule in requirements.member_rules}
    represented_profiles = {rules[member.key].representation_profile_id for member in manifest.members
        if member.key in rules and member.artifact is not None}
    if not set(requirements.policy.required_profiles) <= represented_profiles:
        findings.append(QualificationFinding('representation', 'fail', 'product.artifact_binding_invalid'))
    try:
        for member in manifest.members:
            if context is not None:
                context.checkpoint()
            rule = rules.get(member.key)
            if rule is None:
                continue
            try:
                member_dimensions, member_obligations, claims = _member(candidate, member, rule, budget, cut,
                    policy=policy or manifest.scope.knowledge_policy,
                    assumptions=permitted_assumptions, context=context, physical=verify_availability)
                coordinates[rule.role] = member_dimensions
                obligations.extend((member.content, requirement, requirement.permitted_assumptions)
                                   for requirement in member_obligations)
                for claim in claims:
                    relied_assumptions.update(claim.assumptions)
            except StratboxError as error:
                if error.code in _LIMITS:
                    raise
                if error.code not in {'product.member_unqualified', 'product.artifact_binding_invalid',
                        'product.retention_required', 'evidence.accepted_use_missing', 'evidence.accepted_use_invalid'}:
                    raise
                findings.append(QualificationFinding('member', 'fail', error.code))
            if len(findings) >= 999:
                raise StratboxValueError('evidence.scan_limit')
        for rule in requirements.cross_member_rules:
            selected = [coordinates.get(role) for role in rule.roles]
            if any(value is None for value in selected):
                findings.append(QualificationFinding('relationship', 'unknown', 'product.member_unqualified'))
                continue
            if rule.kind in {'same_content', 'distinct_content'}:
                refs = [member.content for member in manifest.members if rules[member.key].role in rule.roles]
                valid = len(set(refs)) == (1 if rule.kind == 'same_content' else len(refs))
            else:
                dimension = rule.kind.removeprefix('same_')
                values = [value.get(dimension) for value in selected]
                valid = bool(values[0]) and all(value == values[0] for value in values)
            if not valid:
                findings.append(QualificationFinding('relationship', 'fail', 'product.member_unqualified'))
    except StratboxError as error:
        if error.code not in _LIMITS:
            raise
        complete = False
        findings.append(QualificationFinding('budget', 'unknown', error.code))
    outcomes = {finding.outcome for finding in findings}
    outcome = ('conflicted' if 'conflicted' in outcomes else 'fail' if 'fail' in outcomes
        else 'unknown' if 'unknown' in outcomes or not complete
        else 'conditional' if relied_assumptions else 'pass')
    if outcome == 'conditional' and not requirements.policy.allow_conditional:
        outcome = 'fail'
        findings.append(QualificationFinding('assumptions', 'fail', 'product.member_unqualified'))
    return ProductAssessment(candidate_ref, requirements.policy.identity, coverage, outcome, cut,
        tuple(findings), (), tuple(sorted(relied_assumptions)) if outcome == 'conditional' else (), complete)


def product_qualify(inputs, settings, parameters, context):
    candidate = inputs['candidate']
    requirements = context.product_requirements(candidate.manifest.requirements)
    provider = context.provider('products')
    budget = ProductReadBudget(provider, requirements.limits.max_proof_bytes, requirements.limits.max_scan)
    reference = accepted_input(context, 'candidate', candidate, budget)
    assessment = evaluate_candidate(provider, candidate, reference, context=context,
        permitted_assumptions=parameter(parameters, settings, 'permitted_assumptions', ()),
        verify_availability=requirements.policy.require_available, budget=budget)
    for use in candidate.manifest.basis.uses:
        context.use(use)
    return {'assessment': assessment}


def validate_product_edition(provider, edition, *, cut=None, policy=None, verify_availability=False, budget=None,
                             context=None):
    """Recheck canonical reliance at sealing/publication, including revocation."""
    if not isinstance(edition, ProductEdition):
        raise StratboxValueError('product.edition_invalid')
    requirements = edition.manifest.requirements
    budget = budget or ProductReadBudget(provider, requirements.limits.max_proof_bytes, requirements.limits.max_scan)
    candidate = budget.value(edition.candidate)
    assessment = budget.value(edition.assessment)
    if (not isinstance(candidate, ProductCandidate) or candidate.manifest != edition.manifest
            or assessment != edition.qualification
            or budget.record(edition.candidate).get('producer_action_id') != 'command.release.assemble'
            or budget.record(edition.candidate).get('output_name') != 'candidate'
            or budget.record(edition.assessment).get('producer_action_id') != 'command.product.qualify'
            or budget.record(edition.assessment).get('output_name') != 'assessment'):
        raise StratboxValueError('product.edition_unqualified')
    current = evaluate_candidate(provider, candidate, edition.candidate, cut=cut, policy=policy,
        permitted_assumptions=assessment.permitted_assumptions,
        verify_availability=verify_availability, budget=budget, context=context)
    if not current.eligible:
        raise StratboxValueError('product.edition_unqualified')
    return current


def product_seal(inputs, settings, parameters, context):
    candidate, assessment = inputs['candidate'], inputs['assessment']
    requirements = context.product_requirements(candidate.manifest.requirements)
    provider = context.provider('products')
    budget = ProductReadBudget(provider, requirements.limits.max_proof_bytes, requirements.limits.max_scan)
    candidate_ref = accepted_input(context, 'candidate', candidate, budget)
    assessment_ref = accepted_input(context, 'assessment', assessment, budget)
    if not isinstance(assessment, ProductAssessment) or assessment.candidate != candidate_ref or not assessment.eligible:
        raise StratboxValueError('product.candidate_unqualified')
    edition = ProductEdition(candidate.manifest, candidate_ref, assessment_ref, assessment,
                             datetime.now(timezone.utc))
    validate_product_edition(provider, edition, verify_availability=requirements.policy.require_available,
        budget=budget, context=context)
    for use in edition.manifest.basis.uses:
        context.use(use)
    return {'edition': edition}
