"""Methods publications _shared."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from datetime import date
import re
from urllib.parse import urlsplit
from stratbox.domains.russia.cbr.common.access import CBR_ACCESS


def _parameters(context):
    return getattr(context, "parameters", {})


def _asset_matches(asset, settings):
    if asset.source_id == settings.series_id:
        return True
    return (getattr(settings, "feed_id", None) == asset.source_id
        and getattr(settings, "feed_asset_id", None) == asset.asset_id)


def _date(value):
    if type(value) is date:
        return value.isoformat()
    token = str(value or "")
    if re.fullmatch(r"\d{8}", token):
        token = f"{token[:4]}-{token[4:6]}-{token[6:]}"
    try:
        return date.fromisoformat(token).isoformat()
    except ValueError:
        return None


def _filename_issue(token, publication_kind):
    """Use the date convention of the actual publication, including DDMMYY."""
    if publication_kind == "territorial_index":
        return _date("20" + token[4:] + token[2:4] + token[:2])
    issue = _date(token)
    if issue is None and token and len(token) == 8:
        issue = _date(token[4:] + token[2:4] + token[:2])
    return issue


def _escrow_issue(path, fmt):
    if fmt == "xlsx":
        match = re.search(r"(?<!\d)(\d{2})(\d{2})(\d{4})(?!\d)", path)
        return _date(match[3] + match[2] + match[1]) if match else None
    match = re.search(r"/finansirovanie-dolevogo-stroitelstva/(\d{4}-\d{2}-\d{2})/?$", path)
    return _date(match[1]) if match else None


def _allowed(url):
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.hostname not in CBR_ACCESS.hosts
            or parts.username or parts.password or parts.fragment
            or parts.port not in (None, 443)
            or not parts.path.lower().startswith(CBR_ACCESS.source_roots)):
        raise StratboxValueError("cbr.source_url_invalid")
    return url
