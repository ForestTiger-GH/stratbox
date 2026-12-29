"""Population observations. Visible tables carry only statistical fields."""
from __future__ import annotations

from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
import re

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS, LAYOUTS
from stratbox.shared.reference.geography.regional import BY_ID, ROWS


ROLES = ("regions", "municipalities", "averages", "localities")
MEMBERS = {role: role + "/part-0001.csv" for role in ROLES}
SCHEMAS = {role: f"rosstat.population.{role}.compact" for role in ROLES}
COMPONENTS = ("total", "urban", "rural")
MEANS = tuple("average_" + key for key in COMPONENTS)
COLUMNS = {
    "regions": ("region", *COMPONENTS),
    "averages": ("region", *COMPONENTS),
    "municipalities": ("region", "municipality", *COMPONENTS),
    "localities": ("region", "locality", *COMPONENTS),
}
MAX_BYTES = 96 * 1024**2
_QUALIFIED = {
    "with-nao": "Архангельская область включая Ненецкий автономный округ",
    "without-nao": "Архангельская область без Ненецкого автономного округа",
    "with-khmao-yanao": "Тюменская область включая автономные округа",
    "without-khmao-yanao": "Тюменская область без автономных округов",
}


def region_label(identity):
    row = BY_ID[identity]
    return _QUALIFIED.get(row.perimeter_id, row.display_ru)


_REGIONS = {region_label(r.row_id): r for r in ROWS if r.kind == "subject"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def row_key(row):
    values = (row["source_sha256"], row["member_path"], row["source_sheet"], int(row["source_row"]))
    return sha256(canonical(values).encode()).hexdigest()


def selection(target, issue, roles=None):
    if (target, issue) not in LAYOUTS:
        raise ValueError("population.unsupported_layout")
    available = tuple(role for role in ROLES if role != "averages" or LAYOUTS[target, issue].annual)
    if roles is None:
        return available
    if isinstance(roles, str):
        roles = (roles,)
    if not roles or len(set(roles)) != len(roles) or not set(roles) <= set(available):
        raise ValueError("population.unavailable_table")
    return tuple(role for role in available if role in roles)


class RecordWriter:
    """One bounded RFC-style table. Exceptions stay in the assessment."""

    def __init__(self, role, edition):
        self.role, self.edition = role, edition
        self.buffer = BytesIO()
        self.stream = TextIOWrapper(self.buffer, encoding="utf-8", newline="", write_through=True)
        self.writer = csv.writer(self.stream, lineterminator="\n")
        self.writer.writerow(COLUMNS[role])
        self.count = self.totals = 0
        self.statuses, self.findings, self.kinds = Counter(), Counter(), Counter()
        self.examples, self.seen = [], set()

    def add(self, row):
        mean = self.role == "averages"
        keys = MEANS if mean else COMPONENTS
        label = region_label(row["region_id"])
        name = (label,) if self.role in ("regions", "averages") else (label, row["qualified_name"])
        if name in self.seen:
            raise ValueError("population.duplicate_territory")
        self.seen.add(name)
        self.count += 1
        self.kinds[row["row_kind"]] += 1
        self.statuses.update(row[key + "_status"] for key in keys)
        self.totals += int(row.get(keys[0] + "_status") in {"reported", "unparsed"})
        flags = [code for code in json.loads(row["quality_flags"])
                 if code not in {"component_mismatch", "mean_component_mismatch"}
                 or code.startswith("mean_") == mean]
        if row["row_kind"] == "unknown":
            flags.append("unqualified_municipal_role")
        self.findings.update(flags)
        if flags and len(self.examples) < 20:
            proof = json.loads(row["cell_evidence"])
            rejected = {key: [proof[key].get("cell"), str(proof[key].get("decoded", ""))[:100]]
                        for key in keys if proof[key]["status"] == "unparsed"}
            self.examples.append([row["source_sheet"], row["source_row"], flags, rejected])
        self.writer.writerow((*name, *(row[k] for k in keys)))
        if self.buffer.tell() > MAX_BYTES:
            raise ValueError("population.record_size_limit")

    def finish(self):
        self.stream.detach()
        data = self.buffer.getvalue()
        self.buffer.close()
        return data, dict(schema=SCHEMAS[self.role], columns=list(COLUMNS[self.role]),
            row_count=self.count, observation_count=self.count * 3, nonempty_totals=self.totals,
            status_counts=dict(self.statuses), row_kinds=dict(self.kinds), findings=dict(self.findings),
            examples=self.examples, quality="partial" if self.findings else "complete",
            coverage="complete", average_available=self.role == "averages",
            sha256=sha256(data).hexdigest(), size=len(data))


def table_metadata(ref):
    if ref.metadata.get("target") not in CHANNELS or ref.role != "records":
        raise ValueError("population.record_source_invalid")
    role = ref.member.partition("/")[0]
    meta = ref.metadata.get("tables", {}).get(ref.member, {})
    if (MEMBERS.get(role) != ref.member or meta.get("schema") != SCHEMAS[role]
            or tuple(meta.get("columns", ())) != COLUMNS[role] or meta.get("sha256") != ref.sha256
            or meta.get("size") != ref.size or meta.get("coverage") != "complete"
            or ref.metadata.get("publication_channel") != CHANNELS[ref.metadata["target"]]):
        raise ValueError("population.record_metadata_invalid")
    return meta


def rows(data, role, target, issue, *, source_hash=None, metadata=None):
    """Validate compact bytes and reconstruct scope from the bound collection and filename."""
    selection(target, issue, (role,))
    if type(data) is not bytes or not 0 < len(data) <= MAX_BYTES:
        raise ValueError("population.record_size_limit")
    edition = LAYOUTS[target, issue]
    digest = sha256(data).hexdigest()
    if metadata and digest != metadata["sha256"]:
        raise ValueError("population.record_digest_invalid")
    subject = role in ("regions", "averages")
    seen, count = set(), 0
    with TextIOWrapper(BytesIO(data), encoding="utf-8", newline="") as stream:
        parsed = csv.reader(stream, strict=True)
        if tuple(next(parsed, ())) != COLUMNS[role]:
            raise ValueError("population.header_invalid")
        for count, values in enumerate(parsed, 1):
            if count > 500_000 or len(values) != len(COLUMNS[role]):
                raise ValueError("population.record_width_invalid")
            key = tuple(values[:-3])
            region = _REGIONS.get(key[0])
            if (not region or key in seen or any(not s or len(s) > 2048 or not s.isprintable()
                    or s != " ".join(s.split()) for s in key)):
                raise ValueError("population.record_identity_invalid")
            seen.add(key)
            row = dict(zip(COLUMNS[role], values))
            if subject and (not row["total"] or not row["urban"]):
                raise ValueError("population.incomplete_subject")
            flags = []
            for name in COMPONENTS:
                if row[name] and not re.fullmatch(r"0|[1-9][0-9]{0,12}", row[name]):
                    raise ValueError("population.invalid_value")
                row[name + "_status"] = "reported" if row[name] else "missing"
            if all(values[-3:]) and int(row["total"]) != int(row["urban"]) + int(row["rural"]):
                flags.append("mean_component_mismatch" if role == "averages" else "component_mismatch")
            identity = sha256(canonical((target, issue, role, key)).encode()).hexdigest()
            yield dict(row, row_id=identity, source_row=count + 1, source_label=key[-1],
                       region_id=region.row_id, perimeter=region.perimeter_id,
                       publication_channel=CHANNELS[target], issue_id=issue,
                       source_sha256=source_hash or digest, table_sha256=digest, quality_flags=flags)
    if subject and count != edition.subject_rows:
        raise ValueError("population.regional_coverage_invalid")
    if not count or metadata and (count != metadata["row_count"] or 3 * count != metadata["observation_count"]):
        raise ValueError("population.record_count_invalid")


def observations(row, role, target):
    """Project the compact table to annual observations without pretending to have original cells."""
    mean = role == "averages"
    subject = role in ("regions", "averages")
    year = int(row["issue_id"]) - int(mean)
    for offset, field in enumerate(COMPONENTS):
        cell = chr(65 + len(COLUMNS[role]) - 3 + offset) + str(row["source_row"])
        reason = "component_mismatch" if row["quality_flags"] else ""
        if not subject:
            reason = "unqualified_municipal_role"
        yield dict(metric=("population_mean." if mean else "population.") + field,
            subject_namespace="stratbox.regional" if subject else "rosstat.population.row",
            subject=row["region_id"] if subject else row["row_id"],
            period_kind="interval" if mean else "as_of", period="" if mean else f"{year}-01-01",
            period_start=f"{year}-01-01" if mean else "", period_end=f"{year}-12-31" if mean else "",
            dimensions={"statistic": "annual_mean"} if mean else {}, frequency="annual",
            unit="person", scale="1", measure_kind="count", perimeter=row["perimeter"],
            value_status=row[field + "_status"], value=row[field] or None, source_row=row["source_row"],
            source_label=row["source_label"], source_code="", source_sheet=role,
            member_path=MEMBERS[role], row_id=row["row_id"], source_locator=role + "!" + cell,
            evidence_ref=row["table_sha256"] + "#" + cell, source_sha256=row["source_sha256"],
            cell_evidence=dict(cell=cell, fidelity="statistical_csv", value=row[field]),
            publication_channel=CHANNELS[target], release_status="unspecified", census_basis="unknown",
            quality_flags=row["quality_flags"], projection_restriction=reason)
