"""Bounded qualification reliance at an actual canonical use boundary."""
from datetime import datetime, timezone

from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


def verify_qualification_reliance(journal, obligations, *, max_scan=10000, max_bytes=4*1024**2):
    """Require positive scientific suitability at one locked latest cut.

    This checks scoped negative knowledge, independently of freshness policy.
    Method revisions and newer source releases alone do not revoke a historical
    input's scientific qualification. The caller supplies command-derived exact
    occurrences and requirements, never projected currentness labels.
    """
    if (not isinstance(obligations, tuple) or len(obligations) > 1000
            or type(max_scan) is not int or not 1 <= max_scan <= 1000000
            or type(max_bytes) is not int or not 1 <= max_bytes <= 1024**3):
        raise StratboxValueError('qualification.authority_required')
    unique = []
    for item in obligations:
        if (not isinstance(item, tuple) or len(item) != 3
                or not isinstance(item[0], AcceptedUseRef)
                or not isinstance(item[1], QualificationRequirement)
                or item[2] != item[1].permitted_assumptions):
            raise StratboxValueError('qualification.authority_required')
        if item not in unique:
            unique.append(item)
    if not unique:
        return
    with journal._lock:
        cut = journal.knowledge_cut()
        evaluated_at = datetime.now(timezone.utc)
        for reference, requirement, assumptions in unique:
            if max_scan <= 0 or max_bytes <= 0:
                raise StratboxValueError('qualification.authority_required')
            result = journal.currentness(CurrentnessRequest(reference, requirement.scope, cut,
                evaluated_at, qualification_only=True, required_qualifications=(requirement,),
                permitted_assumptions=assumptions, max_scan=max_scan, max_bytes=max_bytes))
            max_scan -= result.scanned
            max_bytes -= result.bytes_used
            if not result.complete or result.status != 'current':
                raise StratboxValueError('qualification.authority_required')
