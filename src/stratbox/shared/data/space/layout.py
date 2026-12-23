"""Portable, provider-independent addresses in a versioned data space."""
from __future__ import annotations

from datetime import date, datetime, timezone
import re
from unicodedata import normalize

SOURCE_ROLES = ("originals", "readables", "technical", "records")
DATA_ROLES = (*SOURCE_ROLES, "wiki")
ROOTS = ("_registry", "originals", "readables", "records", "universe", "wiki", ".stratbox")
LAYOUT_VERSION = 1

_RESERVED = re.compile(r"(?:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[0-9¹²³])", re.I)


def relative_path(value: str) -> str:
    """Check unnormalized input before any OS or PurePath normalization."""
    if not isinstance(value, str) or not value or len(value) > 2048 or normalize("NFC", value) != value:
        raise ValueError("Invalid data space path")
    for part in value.split("/"):
        if (not part or part != part.strip() or part.endswith(".")
                or _RESERVED.fullmatch(part.split(".", 1)[0].rstrip())
                or len(part.encode("utf-8")) > 255
                or any(ord(ch) < 32 or ch in '<>:"\\|?*' for ch in part)):
            raise ValueError(f"Invalid data space component: {part!r}")
    return value


def coordinate(value: str) -> str:
    if any(not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", part)
           for part in relative_path(value).split("/")):
        raise ValueError("Expected registered lower-case data space keys")
    return value


def check_members(names) -> None:
    """Reject collisions also when the writer uses a case-sensitive filesystem."""
    aliases = {}
    files = set()
    for name in names:
        parts = relative_path(name).split("/")
        for i in range(len(parts)):
            path = "/".join(parts[:i + 1])
            alias = path.casefold()
            if alias in files or aliases.setdefault(alias, path) != path:
                raise ValueError("Colliding publication member paths")
        files.add(alias)
    if not files or any(path.rpartition("/")[0] in files for path in aliases):
        raise ValueError("Empty or overlapping publication members")


class SpaceLayout:
    """Rendering only. The store allocates all version numbers."""

    @staticmethod
    def incoming(prefix: str, *, issue: str | None = None) -> str:
        """Manual deliveries start at the collection or a declared issue beside its slots."""
        root = f"originals/{coordinate(prefix)}"
        if issue is None or issue == "":
            return root
        if not isinstance(issue, str):
            raise ValueError("Expected an issue token")
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt ].+", issue):
            instant = datetime.fromisoformat(issue.replace("Z", "+00:00"))
            if instant.tzinfo is None:
                raise ValueError("Captures require an explicit UTC offset")
            utc = instant.astimezone(timezone.utc)
            fraction = f"-{utc.microsecond:06d}" if utc.microsecond else ""
            issue = utc.strftime("c%Y%m%dt%H%M%S") + fraction + "z"
        if re.fullmatch(r"[0-9]{4}-[Qq][0-9]", issue):
            issue = issue.lower()
        if ("/" in coordinate(issue) or issue in {"incoming", "rolling", "issues", "deliveries"}
                or re.fullmatch(r"[reb][0-9]{6,}", issue)):
            raise ValueError("Expected a single declared issue outside managed slots")
        if re.fullmatch(r"c[0-9]{8}t[0-9]{6}(?:-[0-9]{6})?z", issue):
            datetime.strptime(issue[:16], "c%Y%m%dt%H%M%S")
            return f"{root}/{issue}"
        if re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", issue):
            date.fromisoformat(issue + {4: "-01-01", 7: "-01", 10: ""}[len(issue)])
        elif re.fullmatch(r"[0-9]{4}-q[0-9]", issue):
            if issue[-1] not in "1234" or issue[:4] == "0000":
                raise ValueError("Invalid quarterly issue")
        return f"{root}/{issue}"

    @staticmethod
    def edition(role: str, prefix: str, revision: str, build: str) -> str:
        coordinate(prefix)
        if role == "wiki":
            if revision or not re.fullmatch(r"e[0-9]{6,}", build):
                raise ValueError("Expected a product edition")
            return f"wiki/{prefix}/{build}"
        if (role not in SOURCE_ROLES or "incoming" in prefix.split("/")
                or not re.fullmatch(r"r[0-9]{6,}", revision)):
            raise ValueError("Invalid source revision")
        source = f"{role}/{prefix}/{revision}"
        if role == "originals":
            if build:
                raise ValueError("An original cannot have a representation build")
            return source
        if not re.fullmatch(r"b[0-9]{6,}", build):
            raise ValueError("Expected a representation build")
        return f"{source}/{build}"
