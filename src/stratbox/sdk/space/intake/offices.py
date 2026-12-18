"""Recognize UTC observations independently of publication and calendar dates."""
from datetime import datetime, timezone
from hashlib import sha256
import re

from stratbox.sdk.space.acquisition.sources import as_text, utc_instant


_STAMP = re.compile(r"c?([0-9]{8}t[0-9]{6})(?:-([0-9]{6}))?z", re.I)


def _capture_time(value):
    """Recognize the same portable UTC timestamp in a filename or issue directory."""
    match = _STAMP.fullmatch(value)
    if match:
        stamp = datetime.strptime(match.group(1).lower(), "%Y%m%dt%H%M%S")
        return stamp.replace(tzinfo=timezone.utc, microsecond=int(match.group(2) or 0))
    return utc_instant(value)


def requested_capture(options):
    """Normalize explicit observations without reading a folder or inferring the current time."""
    requested = {_capture_time(as_text(options[key])) for key in ('observed_at', 'issue') if options.get(key)}
    if len(requested) > 1:
        raise ValueError("The office issue and observation time disagree.")
    return next(iter(requested)).isoformat() if requested else None


def select_capture(inspected, issue):
    """Return a timestamp and stable file locator. Read only to resolve ties."""
    stamp = _capture_time(issue) if issue else None
    captures = {}
    for item in inspected:
        if item.path.name.upper().endswith(("_OFFICES.CSV", "_OFFICES-REG.CSV")):
            continue  # Dated archive deliveries have their own date basis.
        if item.path.suffix.lower() not in {".htm", ".html", ".csv"}:
            continue
        moment = _capture_time(item.declared) if item.declared else None
        if _STAMP.fullmatch(item.path.stem):
            named = _capture_time(item.path.stem)
            if moment and moment != named:
                raise ValueError("intake.issue_conflict")
            moment = named
        if moment and stamp and moment != stamp:
            continue
        if moment is None and stamp is None:
            raise ValueError("A manual bank office capture requires observed_at or a UTC timestamp.")
        captures.setdefault(moment or stamp, []).append(item)
    if not captures:
        return None
    moment = max(captures)
    choices = captures[moment]
    digest = None
    if len(choices) > 1:
        digest = sha256(choices[0].bytes()).hexdigest()
        if any(sha256(other.bytes()).hexdigest() != digest for other in choices[1:]):
            raise ValueError("selection.ambiguous_revision: bank office capture")
    return moment.isoformat(), choices[0], digest
