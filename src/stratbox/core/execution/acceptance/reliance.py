"""Exact command input obligations, independent of immutable claim witnesses."""
from stratbox.shared.data.state_evidence import AcceptedUseRef


def qualified_input_obligations(port, record, identity):
    """Validate the declared witnesses and select positive reliance obligations.

    A port explicitly accepting a negative finding can inspect that finding.
    Positive requirements additionally need canonical suitability at use time.
    """
    reference = None if record is None else record.get('accepted_use_ref')
    claims = () if record is None else record.get('qualification_claims', ())
    def authority(claim):
        return (isinstance(reference, AcceptedUseRef) and reference.value_identity == identity
            and claim.subject.accepted_use == reference and claim.subject.value_identity == identity)
    port.validate_qualifications(claims, authority=authority)
    obligations = []
    for requirement in port.qualification_requirements:
        matches = tuple(claim for claim in claims if requirement.matches(claim) and authority(claim))
        if not any(claim.outcome not in {'pass', 'conditional'} for claim in matches):
            obligations.append((reference, requirement, requirement.permitted_assumptions))
    return tuple(obligations)


def scientific_input_obligations(inputs, accepted_inputs, values, *, permitted_assumptions=()):
    """Select exact witnesses consumed by a scientific derivation.

    Certificates describe validation work; a positive canonical qualification
    supplies the scientific reliance policy and its scoped revocation subject.
    Every actual scientific leaf and every contributing accepted occurrence
    needs such a witness before a producer can establish a new positive claim.
    """
    from stratbox.core.execution.values.owned import input_values
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.qualifications import QualificationRequirement
    kinds = ('valid_observations', 'integrated_mapping', 'scientific_derivation', 'calculation_applicability')
    by_identity = {}
    for previous in accepted_inputs.evidence.records:
        by_identity.setdefault(previous.get('component_identity', previous['value_identity']), []).append(previous)
    observed, qualified, obligations = False, True, []
    for item in input_values(inputs.values()):
        if not isinstance(item, SourceDataset):
            continue
        observed = True
        identity = values.identity(item)
        related = by_identity.get(identity, ())
        if not related:
            qualified = False
        for previous in related:
            reference = previous.get('accepted_use_ref')
            matches = tuple(claim for claim in previous.get('qualification_claims', ())
                if claim.kind in kinds and claim.outcome in {'pass', 'conditional'}
                and isinstance(reference, AcceptedUseRef) and reference.value_identity == identity
                and claim.subject.accepted_use == reference and claim.subject.value_identity == identity
                and set(claim.assumptions) <= set(permitted_assumptions))
            if not matches:
                qualified = False
                continue
            # Prefer the source validator's exact rule when an intermediate
            # carries more than one adequate scientific witness.
            claim = min(matches, key=lambda value: kinds.index(value.kind))
            requirement = QualificationRequirement(claim.kind, claim.scope, claim.rule,
                allowed_outcomes=(claim.outcome,), permitted_assumptions=claim.assumptions)
            obligations.append((reference, requirement, requirement.permitted_assumptions))
    return observed and qualified, tuple(dict.fromkeys(obligations))
