"""Bounded qualification reliance at an actual canonical use boundary."""
from datetime import datetime, timezone

from stratbox.shared.data.cuts import KnowledgeCut
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.shared.data.state_evidence import AcceptedUseRef, MAX_RELIANCE_OBLIGATIONS
from stratbox.shared.errors import StratboxValueError


def verify_qualification_reliance(
        journal, obligations, *, max_scan=10_000, max_bytes=4 * 1024**2) -> KnowledgeCut | None:
    """Require positive scientific suitability at one locked latest cut.

    This checks scoped negative knowledge, independently of freshness policy.
    Method revisions and newer source releases alone do not revoke a historical
    input's scientific qualification. The caller supplies command-derived exact
    occurrences and requirements, never projected currentness labels. A
    successful nonempty batch returns its exact cut.
    """
    if (not isinstance(obligations, tuple) or len(obligations) > MAX_RELIANCE_OBLIGATIONS
            or type(max_scan) is not int or not 1 <= max_scan <= 1_000_000
            or type(max_bytes) is not int or not 1 <= max_bytes <= 1024**3):
        raise StratboxValueError('qualification.authority_required')
    if not obligations:
        return None
    for item in obligations:
        if (not isinstance(item, tuple) or len(item) != 3
                or not isinstance(item[0], AcceptedUseRef)
                or not isinstance(item[1], QualificationRequirement)
                or not isinstance(item[2], tuple)
                or item[2] != item[1].permitted_assumptions):
            raise StratboxValueError('qualification.authority_required')
    unique = dict.fromkeys(obligations)
    with journal._lock:
        journal._require_confirmed_cut()
        cut = journal.knowledge_cut()
        evaluated_at = datetime.now(timezone.utc)
        for reference, requirement, assumptions in unique:
            if max_scan <= 0 or max_bytes <= 0:
                raise StratboxValueError('qualification.authority_required')
            result = journal.currentness(CurrentnessRequest(
                reference, requirement.scope, cut, evaluated_at,
                qualification_only=True, required_qualifications=(requirement,),
                permitted_assumptions=assumptions, max_scan=min(max_scan, 100_000), max_bytes=max_bytes,
            ))
            max_scan -= result.scanned
            max_bytes -= result.bytes_used
            if not result.complete or result.status != 'current':
                raise StratboxValueError('qualification.authority_required')
        return cut
