"""Admit exact input reliance for one logical command at a canonical cut."""
from collections.abc import Mapping
from dataclasses import dataclass

from stratbox.shared.data.configuration import field_value
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxTypeError, StratboxValueError


RelianceObligation = tuple[AcceptedUseRef, QualificationRequirement, tuple[str, ...]]


@dataclass(frozen=True, slots=True)
class InputReliance:
    declared: tuple[RelianceObligation, ...]
    scientific: tuple[RelianceObligation, ...]

    @property
    def obligations(self) -> tuple[RelianceObligation, ...]:
        return tuple(dict.fromkeys((*self.declared, *self.scientific)))


class InputRelianceAdmission:
    def __init__(self, *, values, evidence):
        self._values = values
        self._evidence = evidence
        self._stream_id = evidence.stream_id

    def prepare(self, command, inputs, snapshot) -> InputReliance:
        """Select obligations from the sealed inputs and their exact accepted uses."""
        declared = []
        for name, port in command.inputs.items():
            if port.qualification_requirements and name in inputs:
                identity = self._values.identity(inputs[name])
                record = snapshot.single(name, identity, exact_qualification=True)
                declared.extend(qualified_input_obligations(port, record, identity))
        scientific = ()
        if field_value(command.settings, 'semantic_profile') == 'scientific':
            _, scientific = scientific_input_obligations(inputs, snapshot, self._values,
                permitted_assumptions=tuple(field_value(command.settings, 'permitted_assumptions', ())))
        return InputReliance(tuple(declared), scientific)

    def admit(self, reliance: InputReliance) -> KnowledgeCut:
        """Return the cut established by the check, or capture an ordinary cut."""
        obligations = reliance.obligations
        if obligations:
            return self._verify(obligations)
        return self._validate_cut(self._evidence.knowledge_cut())

    def admit_explicit(self, obligations: tuple[RelianceObligation, ...]) -> KnowledgeCut | None:
        """Check the graph's explicit positive requirements at one canonical cut."""
        if obligations:
            return self._verify(tuple(dict.fromkeys(obligations)))
        return None

    def recheck(self, obligations: tuple[RelianceObligation, ...]) -> None:
        """Confirm positive reliance afresh without replacing the admission cut."""
        if obligations:
            self._verify(obligations)

    def _verify(self, obligations):
        return self._validate_cut(self._evidence.verify_qualification_reliance(obligations))

    def _validate_cut(self, cut) -> KnowledgeCut:
        if not isinstance(cut, KnowledgeCut) or cut.stream_id != self._stream_id:
            raise StratboxTypeError('evidence.provider_unsupported')
        return cut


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
            if set(requirement.allowed_outcomes) <= {'pass', 'conditional'}:
                obligations.extend(exact_positive_obligations(reference, identity, (requirement,)))
            else:
                obligations.append((reference, requirement, requirement.permitted_assumptions))
    return tuple(obligations)


def exact_positive_obligations(reference, identity, requirements):
    """Bind positive requirements only to the exact accepted subject."""
    if not requirements:
        return ()
    if (not isinstance(reference, AcceptedUseRef) or reference.value_identity != identity
            or any(not set(item.allowed_outcomes) <= {'pass', 'conditional'} for item in requirements)):
        raise StratboxValueError('qualification.authority_required')
    return tuple((reference, requirement, requirement.permitted_assumptions)
        for requirement in requirements)


def scientific_input_obligations(inputs, accepted_inputs, values, *, permitted_assumptions=()):
    """Select exact witnesses consumed by a scientific derivation.

    Certificates describe validation work; a positive canonical qualification
    supplies the scientific reliance policy and its scoped revocation subject.
    Every actual scientific leaf and every contributing accepted occurrence
    needs such a witness before a producer can establish a new positive claim.
    """
    kinds = ('valid_observations', 'integrated_mapping', 'scientific_derivation', 'calculation_applicability')
    allowed_assumptions = frozenset(permitted_assumptions)
    observed, complete, obligations = False, True, []
    for identity, records in _bound_datasets(inputs, accepted_inputs.qualification_bindings, values):
        observed = True
        if not records:
            complete = False
        for record in records:
            claim = _scientific_claim(record, identity, kinds, allowed_assumptions)
            if claim is None:
                complete = False
                continue
            requirement = QualificationRequirement(claim.kind, claim.scope, claim.rule,
                allowed_outcomes=(claim.outcome,), permitted_assumptions=claim.assumptions)
            obligations.append((record['accepted_use_ref'], requirement, requirement.permitted_assumptions))
    return observed and complete, tuple(dict.fromkeys(obligations))


def _bound_datasets(inputs, bindings, values):
    """Keep equal scientific leaves in different input bindings independent."""
    from stratbox.core.execution.values.owned import MAX_INPUT_VALUE_NODES, input_values
    from stratbox.shared.data.datasets.models import SourceDataset
    scanned = 0
    for name, value in inputs.items():
        exact = bindings.get(name, {})
        prefixes = {path[:length] for path in exact for length in range(len(path))}
        pending = [((), value)]
        while pending:
            path, subtree = pending.pop()
            if path in prefixes:
                # Walk only as far as a branch can change the evidence scope.
                scanned += 1
                if scanned > MAX_INPUT_VALUE_NODES:
                    raise StratboxValueError('value.input_metadata_limit', context={
                        'dimension': 'nodes', 'current': scanned, 'limit': MAX_INPUT_VALUE_NODES,
                        'subject': 'input_values'})
                children = subtree.items() if isinstance(subtree, Mapping) else enumerate(subtree)
                pending.extend(((*path, key), child) for key, child in children)
                continue
            by_identity = {}
            for record in exact.get(path, ()):
                identity = record.get('component_identity', record['value_identity'])
                by_identity.setdefault(identity, []).append(record)
            for item in input_values((subtree,), scanned=scanned):
                scanned += 1
                if isinstance(item, SourceDataset):
                    identity = values.identity(item)
                    yield identity, by_identity.get(identity, ())


def _scientific_claim(record, identity, kinds, allowed_assumptions):
    reference = record.get('accepted_use_ref')
    if not isinstance(reference, AcceptedUseRef) or reference.value_identity != identity:
        return None
    matches = (claim for claim in record.get('qualification_claims', ())
        if claim.kind in kinds and claim.outcome in {'pass', 'conditional'}
        and claim.subject.accepted_use == reference and claim.subject.value_identity == identity
        and set(claim.assumptions) <= allowed_assumptions)
    # Prefer the source validator's exact rule when an intermediate carries
    # multiple adequate scientific witnesses.
    return min(matches, key=lambda claim: kinds.index(claim.kind), default=None)
