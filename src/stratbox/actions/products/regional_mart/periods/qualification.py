"""Factual regional coverage is independent of permission to release partial results."""
from dataclasses import asdict, dataclass
from typing import Mapping

from ..contracts import ROLES
from .catalog import sheets_for


@dataclass(frozen=True, slots=True)
class RegionalAssessment:
    profile: str
    input_snapshot: str
    required_sources: tuple[str, ...]
    missing_sources: tuple[str, ...]
    unavailable_sources: tuple[str, ...]
    required: int
    satisfied: int
    missing: int
    values: int
    rejected: tuple[Mapping, ...]
    coverage: str
    reasons: tuple[str, ...]

    def document(self):
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PublicationDecision:
    execution: str
    coverage: str
    scope: str | None

    @property
    def outcome(self):
        return {'execution': self.execution, 'coverage': self.coverage}


def assess_coverage(profile, snapshot, coverage, totals, targets, rejected, acquisition):
    if not snapshot or set(coverage) != set(ROLES):
        raise ValueError('Regional coverage requires one input snapshot and all frequencies.')
    required_sources = set()
    required = satisfied = values = 0
    for role in ROLES:
        sheets = sheets_for(profile, role)
        counts = coverage[role]
        if set(counts) != {sheet.metric_id for sheet in sheets}:
            raise ValueError('Regional coverage differs from the active sheet plan.')
        for sheet in sheets:
            fact = counts[sheet.metric_id]
            need, confirmed = fact['required'], fact['satisfied']
            available = fact['observed'] + fact['calculated']
            if (not all(type(fact[key]) is int and fact[key] >= 0 for key in
                        ('required', 'satisfied', 'missing', 'observed', 'calculated', 'supplementary'))
                    or need != confirmed + fact['missing'] or available != confirmed + fact['supplementary']):
                raise ValueError('Inconsistent regional counts.')
            if need:
                required_sources.update(sheet.targets)
            required += need
            satisfied += confirmed
            values += available
    if (required, satisfied, values, len(rejected)) != (
            totals['required'], totals['satisfied'], totals['values'], totals['rejected']):
        raise ValueError('Regional totals differ from the qualified positions.')
    missing = required_sources.difference(targets)
    unavailable = required_sources.intersection(acquisition.get('failed_targets', {}))
    reasons = tuple(code for condition, code in (
        (not values, 'empty'), (not required, 'no_required_positions'),
        (required > satisfied, 'missing_positions'), (missing, 'missing_sources'),
        (unavailable, 'acquisition_failed'), (rejected, 'rejected_materials'),
    ) if condition)
    level = 'empty' if not values else 'partial' if reasons else 'complete'
    return RegionalAssessment(profile, snapshot, tuple(sorted(required_sources)), tuple(sorted(missing)),
                              tuple(sorted(unavailable)), required, satisfied, required - satisfied, values,
                              tuple(dict(row) for row in rejected), level, reasons)


def assess_edition(matrix, totals, acquisition):
    if matrix.plans != {role: sheets_for(matrix.profile, role) for role in ROLES}:
        raise ValueError('Regional edition uses an unexpected sheet plan.')
    return assess_coverage(matrix.profile, matrix.snapshot_id, matrix.coverage, totals,
                           {item.target for item in matrix.sources}, matrix.rejected, acquisition)


def decide_publication(assessment: RegionalAssessment, allow_partial: bool) -> PublicationDecision:
    if type(allow_partial) is not bool:
        raise ValueError('allow_partial must be boolean.')
    if assessment.coverage == 'complete':
        return PublicationDecision('succeeded', 'complete', assessment.profile)
    if assessment.coverage == 'partial' and allow_partial:
        return PublicationDecision('partial', 'partial', assessment.profile + '-partial')
    return PublicationDecision('failed', assessment.coverage, None)
