"""Immutable effect requests, receipts and bound occurrence ports."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
import re

from stratbox.shared.data.assessment import ASSESSMENT_STATUSES
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.codecs.isolation import isolate


@dataclass(frozen=True, slots=True)
class RetentionBasisRef:
    """Immutable basis of the first claim for one physical retention."""

    version: int
    sha256: str
    size: int
    assessment_status: str | None
    assessment_complete: bool

    def __post_init__(self):
        if (type(self.version) is not int or self.version != 1
                or not isinstance(self.sha256, str) or re.fullmatch(r'[0-9a-f]{64}', self.sha256) is None
                or type(self.size) is not int or self.size <= 0
                or self.assessment_status is not None and (
                    not isinstance(self.assessment_status, str) or self.assessment_status not in ASSESSMENT_STATUSES)
                or type(self.assessment_complete) is not bool
                or self.assessment_complete and self.assessment_status != 'complete'):
            raise StratboxValueError('effect.retention_basis_invalid')


@dataclass(frozen=True)
class EffectReceipt:
    effect_id: str
    kind: str
    status: str
    value: object = None
    resource: str | None = None
    finding: str | None = None
    intent: object = None
    revision: int = 0
    claim_id: str | None = None
    evidence: object = None
    diagnostic_refs: tuple[str, ...] = ()
    retention_basis: RetentionBasisRef | None = None

    def __post_init__(self):
        object.__setattr__(self, "value", immutable(isolate(self.value)))
        object.__setattr__(self, "intent", immutable(isolate(self.intent)))
        object.__setattr__(self, 'evidence', immutable(isolate(self.evidence)))
        if len(self.diagnostic_refs)>32 or any(not isinstance(ref,str) or len(ref)>128 for ref in self.diagnostic_refs):
            raise StratboxValueError('effect.invalid_diagnostic_refs')
        object.__setattr__(self,'diagnostic_refs',tuple(self.diagnostic_refs))
        if type(self.revision) is not int or self.revision < 0:
            raise StratboxValueError('effect.invalid_revision')
        if self.claim_id is not None and (not isinstance(self.claim_id, str) or not self.claim_id):
            raise StratboxValueError('effect.invalid_claim')
        if self.retention_basis is not None and not isinstance(self.retention_basis, RetentionBasisRef):
            raise StratboxValueError('effect.retention_basis_invalid')


@dataclass(frozen=True, slots=True)
class EffectAdmission:
    effect_id: str
    kind: str
    resource: str | None
    intent_identity: str
    operation: str | None = None
    policy: str | None = None
    expected_state_identity: str | None = None
    replacement: bool = False
    deletion: bool = False
    retention_basis_bytes: int = 0

    @classmethod
    def create(cls, effect_id, kind, resource, intent, *, retention_basis_bytes=0):
        def member(name):
            return intent.get(name) if isinstance(intent, Mapping) else getattr(intent, name, None)
        expected = tuple(member(name) for name in (
            'expected_source', 'expected_destination', 'expected_source_revision',
            'expected_destination_revision', 'expected_token'))
        operation, policy = member('operation'), member('policy')
        replacement = (policy in {'replace_if_matches', 'replace_expected_revision', 'replace'}
            or operation in {'replace', 'overwrite'}
            or any(member(name) is not None for name in (
                'expected_destination', 'expected_destination_revision', 'expected_token')))
        deletion = operation in {'delete', 'move', 'withdraw'} or kind.endswith(('.delete', '.remove', '.move'))
        return cls(effect_id, kind, resource, fingerprint(intent), operation, policy,
            fingerprint(expected) if any(value is not None for value in expected) else None,
            replacement, deletion, retention_basis_bytes)


@dataclass(frozen=True, slots=True)
class EffectGrant:
    """One live claim activation with its exact admitted resource and intent."""
    effect_id: str
    kind: str
    lease_id: str
    resource: str | None = field(compare=False, hash=False)
    intent: object = field(compare=False, hash=False)
    reconciliation: bool = False


@dataclass(frozen=True)
class EffectEvidence:
    effect_id: str
    effect_kind: str
    provider_scope: str | None
    intent_identity: str
    outcome: str
    evidence_kind: str
    evidence_identity: str
    observed_at: datetime
    payload: object
    acknowledgement_level: str | None = None


@dataclass(frozen=True)
class EvidenceAdmission:
    outcome: str
    value: object = None
    finding: str | None = None
    evidence: EffectEvidence | None = None


@dataclass(frozen=True, slots=True)
class EffectScope:
    """Bound occurrence capabilities; no execution state or provider registry.

    All callbacks run outside the effect state's lock. The execution owner
    supplies occurrence-local accounting, admission and mandatory fact ports.
    """
    scope_id: str
    checkpoint: Callable
    admit: Callable
    verify_providers: Callable
    record: Callable
    failure: Callable
    diagnostic: Callable
    retain: Callable
    pin: Callable
