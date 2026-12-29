"""Stable public filenames. Source identity and issue selection remain in the catalog."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
from hashlib import sha256
from pathlib import PurePosixPath
import re
from types import MappingProxyType

from stratbox.shared.data.space.layout import relative_path


_PRECISION = {"year": 4, "month": 7, "day": 10}
_PRESETS = frozenset({"original", *_PRECISION, *("prefix-" + p for p in _PRECISION)})


def _preset(value):
    if not isinstance(value, str) or value not in _PRESETS:
        raise ValueError(f"Unknown original naming method. Choose from {sorted(_PRESETS)}.")
    return value


def _prefix(value):
    if not isinstance(value, str) or "/" in relative_path(value) or value.startswith("."):
        raise ValueError("An original prefix must be one portable filename component.")
    return value


def _options(value, clean, targets):
    if not isinstance(value, Mapping):
        return clean(value)
    if set(value) - targets:
        raise ValueError("Unknown source in original naming options.")
    return MappingProxyType({key: clean(item) for key, item in value.items()})


def _choice(setting, route, fallback):
    if isinstance(setting, Mapping):
        return setting.get(route.target, setting.get(route.publication_id, fallback))
    return setting


def _period(issue, partition):
    """Use a declared calendar issue, never the download clock or the filesystem."""
    if partition == "capture":
        instant = datetime.fromisoformat(issue.replace("Z", "+00:00"))
        if instant.tzinfo is None:
            raise ValueError("A capture requires a UTC offset.")
        instant = instant.astimezone(timezone.utc)
        fraction = f"-{instant.microsecond:06d}" if instant.microsecond else ""
        return instant.date().isoformat() + instant.strftime("T%H%M%S") + fraction + "Z"
    if re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", issue):
        date.fromisoformat(issue + {4: "-01-01", 7: "-01", 10: ""}[len(issue)])
        return issue
    if re.fullmatch(r"[0-9]{4}-[Qq][1-4]", issue):
        return issue.upper()
    return ""


@dataclass(frozen=True)
class OriginalNaming:
    methods: str | Mapping
    prefixes: str | Mapping | None

    @classmethod
    def configure(cls, routes, methods, prefixes):
        targets = {key for route in (*routes.entries, *routes.numbered)
                   for key in (route.target, route.publication_id)}
        return cls(_options(methods, _preset, targets),
                   None if prefixes is None else _options(prefixes, _prefix, targets))

    def descriptor(self):
        return [dict(v) if isinstance(v, Mapping) else v for v in (self.methods, self.prefixes)]

    def carrier(self, route, issue, filename):
        """Return the public name and method. Extracted members keep their own names."""
        method = _choice(self.methods, route, "original")
        if method == "original":
            return filename, method
        period = _period(issue, route.partition)
        width = _PRECISION[method.removeprefix("prefix-")]
        if len(period) < width or (width > 4 and "-Q" in period):
            raise ValueError(f"Original naming {method!r} requires a sufficiently precise calendar issue "
                             f"for {route.target}. Use 'original' for undated sources.")
        stem = period[:width]
        if method.startswith("prefix-"):
            prefix = _choice(self.prefixes, route, None) or route.slot
            stem = f"{prefix}-{stem}"
        return stem + PurePosixPath(filename).suffix, method


def record_names(routes, route, issue, members, primary_table, *, profile=None, selection=None):
    """Use one calendar directory and a stable filename per series, table and part."""
    if route.asset_id in {"population_workbook", "population_operational"}:
        from stratbox.domains.russia.rosstat.common.population.compact import filename
        from stratbox.domains.russia.rosstat.common.population.records import MEMBERS
        roles = {value: key for key, value in MEMBERS.items()}
        if set(members) <= roles.keys():
            return {member: filename(route.target, issue, roles[member]) for member in members}
    period = _period(issue, route.partition)
    shared = len({entry.slot for entry in routes.by_prefix[route.prefix]}) > 1
    stem = [route.slot] if shared or not period else []
    if period:
        stem.append(period)
    elif issue:
        # Publisher IDs can contain colons, directory separators or very long labels.
        token = issue if re.fullmatch(r"[A-Za-z0-9_-]{1,64}", issue) else sha256(issue.encode()).hexdigest()[:16]
        stem.append(token)
    if profile is not None or selection is not None:
        if not profile or not selection:
            raise ValueError('records.selection_mismatch')
        label = re.sub('[^a-z0-9._-]+', '-', profile.lower()).strip('.-')[:48] or 'profile'
        token = sha256((profile + '\\0' + selection).encode()).hexdigest()[:20]
        stem.extend((label, token))
    result = {}
    for member in members:
        name = PurePosixPath(relative_path(member))
        details = list(name.parts[:-1])
        if len(members) == 1 and details == [primary_table]:
            details = []
        if name.stem != "part-0001":
            details.append(name.stem)
        leaf = "-".join((*stem, *details)) + name.suffix
        result[member] = relative_path(f"{period[:4]}/{leaf}" if period else leaf)
    return result


def _short_leaf(path, filename, *, disambiguate=False):
    """Keep enough space for the date, form code and preservation suffix."""
    from unicodedata import normalize

    leaf = normalize("NFC", filename)
    if disambiguate or len(leaf.encode("utf-8")) > 130:
        digest = sha256(normalize("NFC", path).encode("utf-8")).hexdigest()[:12]
        stem, suffix = PurePosixPath(leaf).stem, PurePosixPath(leaf).suffix
        if len(suffix.encode("utf-8")) > 20:
            raise ValueError("An exported extension is too long.")
        stem = stem.encode("utf-8")[:94].decode("utf-8", "ignore").rstrip(". ")
        leaf = f"{stem}__{digest}{suffix}"
    return leaf


def readable_names(route, issue, members, *, extracted=None, technical=False):
    """Assign one portable leaf to each table and the same leaf to its companion."""
    suffix = ".preservation.json"
    period = _period(issue, route.partition)
    form = re.fullmatch(r"form-0409([0-9]{3})", route.slot)
    label = form[1] if form else route.slot
    if not period and issue:
        label += "__" + sha256(issue.encode()).hexdigest()[:12]
    prefix = f"{period}__{label}__" if period else f"{label}__"
    folder = f"{period[:4]}/" if period and technical and extracted is None else ""
    files = {}
    groups = {}
    for member in members:
        base = member.removesuffix(suffix) if extracted is None else member
        if base in files:
            continue
        leaf = PurePosixPath(relative_path(base)).name
        if extracted is not None:
            leaf = extracted.get(base, leaf)
            if "/" in relative_path(leaf):
                raise ValueError("Expected an extracted filename.")
        files[base] = leaf
        groups.setdefault(_short_leaf(base, leaf).casefold(), []).append(base)
    names = {}
    for group in groups.values():
        for base in group:
            name = _short_leaf(base, files[base], disambiguate=len(group) > 1)
            names[base] = relative_path(folder + prefix + name)
    result = {}
    for member in members:
        base = member.removesuffix(suffix) if extracted is None else member
        result[member] = relative_path(names[base] + member[len(base):])
    if len({path.casefold() for path in result.values()}) != len(result):
        raise ValueError("Conflicting readable names in one publication.")
    return result


_HASHED = re.compile(r"(?:(.+)-[0-9a-f]{12}|selection-[0-9a-f]{20}|issue-[0-9a-f]{16})")


class ProductAliases:
    """Reserve each stable, short directory in the same catalog as its immutable scope."""

    def __init__(self, refs):
        self.profiles = {}
        self.used = {"partial"}
        for ref in refs:
            if not ref.display_name or ref.display_name.startswith("."):
                continue
            scope = ref.prefix.rsplit("/", 1)[-1].removesuffix("-partial")
            directory = ref.display_name.removeprefix("partial/").rpartition("/")[0]
            if directory and not _HASHED.fullmatch(directory):
                self.used.add(directory.casefold())
                self.profiles[scope] = directory

    def _label(self, scope, issue):
        if scope in self.profiles:
            return self.profiles[scope]
        digest = _HASHED.fullmatch(scope)
        if not digest:
            if scope in self.used:
                raise ValueError(f"Product directory already reserved: {scope}")
            label = scope
        else:
            label = digest[1]
            if scope.startswith("issue-") and re.fullmatch(r"[0-9]{4}(-[0-9]{2}){0,2}", issue or ""):
                label = issue
            if label in {None, "custom"}:
                label = "selection"
            label = re.sub(r"([0-9]{4}-[0-9]{2}-[0-9]{2})-\1$", r"\1", label)
            base = label if label == "selection" else label + "-selection"
            n = 1
            while label.casefold() in self.used:
                n += 1
                label = f"{base}-{n}"
        self.profiles[scope] = label
        self.used.add(label.casefold())
        return label

    def names(self, slug, scope, members, *, issue=None):
        """One default set, its partial counterpart, and one level for named selections."""
        regional = slug == "regional-mart"
        profile = scope.removesuffix("-partial")
        default = "ru-macro" if regional else "default"
        folder = "partial/" if scope.endswith("-partial") else ""
        if profile != default:
            folder += self._label(profile, issue) + "/"
        names = {}
        for member in members:
            if "/" in relative_path(member) or member.startswith("."):
                raise ValueError("A product output must be a single filename.")
            private = regional and not member.lower().endswith(".xlsx")
            names[member] = relative_path((".evidence/" if private else folder) + member)
        return names
