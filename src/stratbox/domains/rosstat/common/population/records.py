"""Deterministic wide records and a strict, streaming inverse projection."""
from __future__ import annotations

from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
import re

from stratbox.domains.rosstat.common.population.editions import ASSETS, CHANNELS, LAYOUTS, COLLECTION, carrier_name

ROLES = ("regions", "municipalities")
MUNICIPAL_KINDS = frozenset({"subject", "district", "borough", "settlement", "city",
                             "subtotal", "section", "unknown"})
MEMBERS = {role: role + "/part-0001.csv" for role in ROLES}
SCHEMAS = {role: f"rosstat.population.{role}.v1" for role in ROLES}
COMPONENTS = ("total", "urban", "rural")
MEANS = tuple("average_" + key for key in COMPONENTS)
STATUSES = {"reported", "missing", "blank", "dash", "unparsed", "withheld", "not_applicable"}
IDENTITY = ("publication_channel", "publication_id", "asset_id", "issue_id", "layout_id",
            "source_path", "source_sha256", "member_path", "member_sha256", "source_sheet")
COMMON = (*IDENTITY, "source_table", "source_row", "source_label", "row_id", "row_kind",
          "region_id", "perimeter", "as_of_date", *COMPONENTS, *(key + "_status" for key in COMPONENTS))
DETAILS = ("census_basis", "release_status", "notes", "quality_flags", "cell_evidence")
COLUMNS = {
    "regions": (*COMMON, "average_start", "average_end", *MEANS,
                *(key + "_status" for key in MEANS), *DETAILS),
    "municipalities": (*COMMON, "code_system", "source_code", "region_source_row",
                       "parent_source_row", "section_label", *DETAILS),
}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def row_key(row):
    values = (row["source_sha256"], row["member_path"], row["source_sheet"], int(row["source_row"]))
    return sha256(canonical(values).encode()).hexdigest()


def fields(role, edition, kind):
    if kind == "section":
        return ()
    return COMPONENTS + (MEANS if role == "regions" and edition.annual else ())


class RecordWriter:
    """Bound each completed CSV independently of the size of the workbook object graph."""

    def __init__(self, role, edition):
        self.role, self.edition = role, edition
        self.buffer = BytesIO()
        self.stream = TextIOWrapper(self.buffer, encoding="utf-8", newline="", write_through=True)
        self.writer = csv.DictWriter(self.stream, COLUMNS[role], lineterminator="\n")
        self.writer.writeheader()
        self.count = self.observations = self.totals = 0
        self.statuses, self.findings, self.kinds = Counter(), Counter(), Counter()
        self.examples = []

    def add(self, row):
        keys = fields(self.role, self.edition, row["row_kind"])
        self.count += 1
        self.observations += len(keys)
        self.kinds[row["row_kind"]] += 1
        self.statuses.update(row[key + "_status"] for key in keys)
        self.totals += int(row.get("total_status") in {"reported", "unparsed"})
        flags = json.loads(row["quality_flags"])
        self.findings.update(flags)
        if flags and len(self.examples) < 20:
            self.examples.append([row["source_sheet"], row["source_row"], flags])
        self.writer.writerow(row)
        if self.buffer.tell() > 96 * 1024**2:
            raise ValueError("population.record_size_limit")

    def finish(self):
        self.stream.detach()
        data = self.buffer.getvalue()
        self.buffer.close()
        return data, dict(schema=SCHEMAS[self.role], columns=list(COLUMNS[self.role]),
            row_count=self.count, observation_count=self.observations, nonempty_totals=self.totals,
            status_counts=dict(self.statuses), row_kinds=dict(self.kinds), findings=dict(self.findings),
            examples=self.examples, quality="partial" if self.findings else "complete",
            coverage="complete", average_available=self.role == "regions" and self.edition.annual,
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
    """Check all coordinates and statuses, including rows with no numeric components."""
    edition = LAYOUTS[target, issue]
    physical = "regions" if role == "regions" and edition.regional else "municipalities"
    sheet = edition.regional if physical == "regions" else edition.sheet
    first = edition.start if physical == "regions" else edition.first
    start = 2 if physical == "regions" or not edition.codes else 3
    path = edition.members[-1 if physical == "municipalities" else 0] if edition.members else ""
    if metadata and sha256(data).hexdigest() != metadata["sha256"]:
        raise ValueError("population.record_digest_invalid")
    allowed_paths = {COLLECTION + "/" + carrier_name(target, issue, fmt)
                     for fmt in (("zip", "rar") if edition.members else ("xlsx",))}
    previous = count = observations = 0
    known, subjects, origins = {}, set(), set()
    with TextIOWrapper(BytesIO(data), encoding="utf-8", newline="") as stream:
        parsed = csv.reader(stream, strict=True)
        if tuple(next(parsed, ())) != COLUMNS[role]:
            raise ValueError("population.header_invalid")
        for record in parsed:
            if len(record) != len(COLUMNS[role]):
                raise ValueError("population.record_width_invalid")
            row = dict(zip(COLUMNS[role], record))
            number = int(row["source_row"])
            origins.add((row["source_sha256"], row["source_path"], row["member_sha256"]))
            if (len(origins) != 1 or row["source_path"] not in allowed_paths
                    or row["layout_id"] != f"{CHANNELS[target]}-{issue}"
                    or edition.members and not re.fullmatch("[0-9a-f]{64}", row["member_sha256"])
                    or not edition.members and row["member_sha256"]
                    or row["row_kind"] not in MUNICIPAL_KINDS
                    or (row["row_kind"] == "subject") != bool(row["region_id"] and row["perimeter"])
                    or number <= previous or number < first or row["row_id"] != row_key(row)
                    or row["source_sheet"] != sheet or row["source_table"] != physical
                    or row["member_path"] != path or row["publication_id"] != target + ".publications"
                    or row["asset_id"] != ASSETS[target] or row["issue_id"] != issue
                    or row["publication_channel"] != CHANNELS[target]
                    or row["as_of_date"] != issue + "-01-01"
                    or not re.fullmatch("[0-9a-f]{64}", row["source_sha256"])
                    or source_hash and row["source_sha256"] != source_hash
                    or role == "regions" and (row["row_kind"] != "subject" or not row["region_id"])):
                raise ValueError("population.record_identity_invalid")
            if row["row_kind"] == "subject":
                subjects.add(row["region_id"])
            if role == "municipalities":
                for key, parents in (("region_source_row", {"subject"}),
                                     ("parent_source_row", {"district", "borough"})):
                    if row[key] and known.get(int(row[key])) not in parents:
                        raise ValueError("population.invalid_parent")
                if (edition.codes and row["code_system"] != "TERSON-MO"
                        or not edition.codes and (row["code_system"] or row["source_code"])):
                    raise ValueError("population.unexpected_code")
            else:
                year = int(issue) - 1
                expected = (f"{year}-01-01", f"{year}-12-31") if edition.annual else ("", "")
                if (row["average_start"], row["average_end"]) != expected:
                    raise ValueError("population.invalid_interval")
            keys = fields(role, edition, row["row_kind"])
            evidence = json.loads(row["cell_evidence"])
            flags = json.loads(row["quality_flags"])
            if not isinstance(flags, list) or set(evidence) != set(keys):
                raise ValueError("population.invalid_evidence")
            for offset, key in enumerate(COMPONENTS + (MEANS if role == "regions" else ())):
                status, value = row[key + "_status"], row[key]
                if key not in keys:
                    if value or status:
                        raise ValueError("population.unexpected_value")
                    continue
                balance = physical == "regions" and edition.balance_sheets
                address = ("G" if balance else chr(64 + start + offset)) + str(number)
                if balance and evidence[key].get("sheet") != balance[offset]:
                    raise ValueError("population.invalid_evidence")
                if (status not in STATUSES or (status == "reported") != bool(value)
                        or value and not re.fullmatch(r"0|[1-9][0-9]*", value)
                        or evidence[key]["cell"] != address or evidence[key]["status"] != status
                        or evidence[key]["value"] != value):
                    raise ValueError("population.invalid_value")
            previous = number
            for group, flag in ((COMPONENTS, "component_mismatch"), (MEANS, "mean_component_mismatch")):
                check = all(row.get(key + "_status") == "reported" for key in group)
                if check:
                    total, urban, rural = (int(row[key]) for key in group)
                    if (total != urban + rural) != (flag in flags):
                        raise ValueError("population.invalid_balance_flag")
            known[number] = row["row_kind"]
            count += 1
            observations += len(keys)
            yield row
    expected_rows = edition.subject_rows - (len(edition.regional_only) if role == "municipalities" else 0)
    if len(subjects) != expected_rows or (role == "regions" and count != expected_rows):
        raise ValueError("population.regional_coverage_invalid")
    if not count or metadata and (count != metadata["row_count"] or observations != metadata["observation_count"]):
        raise ValueError("population.record_count_invalid")


def observations(row, role, target):
    """Keep provenance outside the semantic dimensions used to group facts."""
    flags = json.loads(row["quality_flags"])
    evidence = json.loads(row["cell_evidence"])
    subject = row["row_kind"] == "subject"
    edition = LAYOUTS[target, row["issue_id"]]
    for key in fields(role, edition, row["row_kind"]):
        sheet = evidence[key].get("sheet", row["source_sheet"])
        mean = key in MEANS
        field = key.removeprefix("average_")
        reason = ""
        if subject and role == "municipalities":
            reason = "subject_owned_by_regions"
        elif not subject and row["row_kind"] not in {"district", "borough", "settlement", "city"}:
            reason = "unqualified_municipal_role"
        elif ("mean_component_mismatch" if mean else "component_mismatch") in flags:
            reason = "component_mismatch"
        yield dict(metric=("population_mean." if mean else "population.") + field,
            subject_namespace="stratbox.regional" if subject else "rosstat.population.row",
            subject=row["region_id"] if subject else row["row_id"],
            period_kind="interval" if mean else "as_of", period="" if mean else row["as_of_date"],
            period_start=row["average_start"] if mean else "", period_end=row["average_end"] if mean else "",
            dimensions={"statistic": "annual_mean"} if mean else {}, frequency="annual",
            unit="person", scale="1", measure_kind="count", perimeter=row["perimeter"],
            value_status=row[key + "_status"], value=row[key] or None, source_row=row["source_row"],
            source_label=row["source_label"], source_code=row.get("source_code", ""),
            source_sheet=sheet, member_path=row["member_path"], row_id=row["row_id"],
            source_locator=sheet + "!" + evidence[key]["cell"],
            evidence_ref=(row["member_sha256"] or row["source_sha256"]) + "#" + (sheet + "!" if edition.balance_sheets and role == "regions" else "") + evidence[key]["cell"],
            source_sha256=row["source_sha256"], cell_evidence=evidence[key],
            publication_channel=row["publication_channel"], release_status=row["release_status"],
            census_basis=row["census_basis"], quality_flags=flags, projection_restriction=reason)
