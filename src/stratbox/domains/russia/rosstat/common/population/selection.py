"""One publication per period. Publisher chronology and delivery time are separate."""
from dataclasses import dataclass
from datetime import date, datetime, timezone

from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, OPERATIONAL, LAYOUTS


@dataclass(frozen=True)
class Decision:
    issue: str
    target: str
    digest: str
    reason: str
    alternatives: tuple
    restriction: str = ""


def _instant(value):
    if isinstance(value, datetime):
        if value.tzinfo is None:
            raise ValueError("population.timezone_required")
        return value.astimezone(timezone.utc)
    if type(value) is date:
        return datetime.combine(value, datetime.max.time(), timezone.utc)
    if isinstance(value, str):
        if len(value) == 10:
            return _instant(date.fromisoformat(value))
        return _instant(datetime.fromisoformat(value.replace("Z", "+00:00")))
    raise ValueError("population.invalid_cutoff")


def choose(issue, candidates, *, known_at=None, published_by=None, preferred=None):
    """Candidates are (series, source SHA, receipt time, publication date) tuples."""
    available = {}
    unknown = set()
    for target, digest, received, published in candidates:
        if known_at is not None:
            if not received:
                unknown.add(target)
                continue
            if _instant(received) > _instant(known_at):
                continue
        if published_by is not None:
            if not published:
                unknown.add(target)
                continue
            if _instant(published) > _instant(published_by):
                continue
        available.setdefault(target, set()).add(digest)
    alternatives = tuple((target, digest) for target in sorted(available) for digest in sorted(available[target]))
    for target in (BULLETIN, OPERATIONAL):
        hashes = available.get(target, set())
        if preferred and preferred not in hashes:
            continue
        if target in unknown and not preferred:
            return Decision(issue, target, "", "", alternatives, "availability_unknown")
        if not hashes:
            continue
        if len(hashes) != 1 and not preferred:
            return Decision(issue, target, "", "", alternatives, "revision_conflict")
        reason = "explicit_revision" if preferred else (
            "bulletin_preferred" if target == BULLETIN else "bulletin_absent")
        return Decision(issue, target, preferred or next(iter(hashes)), reason, alternatives,
                        "" if (target, issue) in LAYOUTS else "unsupported_layout")
    return Decision(issue, "", "", "", alternatives, "pin_unavailable" if preferred else "missing")
