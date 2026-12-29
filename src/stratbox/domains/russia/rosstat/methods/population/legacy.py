"""One-time, strict import of pre-compact exports. Never used by normal readers."""
from __future__ import annotations

import csv
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
import re

from stratbox.domains.russia.rosstat.common.population.editions import ASSETS, CHANNELS, LAYOUTS, COLLECTION, carrier_name

from stratbox.domains.russia.rosstat.common.population.records import (
    COMPONENTS, MEANS, MAX_BYTES, MEMBERS, RecordWriter, row_key, rows, region_label,
)
from stratbox.domains.russia.rosstat.methods.population.values import Hierarchy, municipal_kind, territory


ROLES = ("regions", "municipalities")
MUNICIPAL_KINDS = frozenset({"subject", "district", "borough", "settlement", "city",
                             "subtotal", "section", "unknown"})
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


def fields(role, edition, kind):
    if kind == "section":
        return ()
    return COMPONENTS + (MEANS if role == "regions" and edition.annual else ())


def _legacy_rows(data, role, target, issue, *, source_hash=None, metadata=None):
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
            if count >= 500_000 or len(record) != len(COLUMNS[role]):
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
                match = territory(row["source_label"], issue, regional=physical == "regions")
                if not match or (match.row_id, match.perimeter_id) != (row["region_id"], row["perimeter"]):
                    raise ValueError("population.record_identity_invalid")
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


class _Compared(RecordWriter):
    """Match the ordered semantic keys and values again after the compact inverse."""

    def __init__(self, role, edition):
        super().__init__(role, edition)
        self.evidence = sha256()

    def add(self, row):
        keys = MEANS if self.role == "averages" else COMPONENTS
        _observe(self.evidence, region_label(row["region_id"]), row.get("qualified_name", ""),
                 (row[key] for key in keys))
        super().add(row)


def _observe(digest, region, detail, values):
    digest.update(json.dumps([region, detail, *values], ensure_ascii=False).encode("utf-8") + b"\n")


def convert(target, issue, files, *, expected=None):
    """Return all checked CSVs and a reconciliation report, without writing anything."""
    issue = str(issue)
    if ((target, issue) not in LAYOUTS or not files or set(files) - set(ROLES)
            or expected is not None and set(expected) != set(files)):
        raise ValueError("population.invalid_legacy_export")
    edition = LAYOUTS[target, issue]
    tables, descriptions, writers = {}, {}, {}
    report = dict(inputs={}, compared={}, findings=[])
    digest = None
    regional, differences = {}, []
    for role in ROLES:
        if role not in files:
            continue
        data = files[role]
        if type(data) is not bytes or not 0 < len(data) <= MAX_BYTES:
            raise ValueError("population.record_size_limit")
        actual = sha256(data).hexdigest()
        if expected is not None and expected[role] != actual:
            raise ValueError("population.record_digest_invalid")
        report["inputs"][role] = actual
        if role == "regions":
            writers[role] = _Compared(role, edition)
            if edition.annual:
                writers["averages"] = _Compared("averages", edition)
        else:
            local = {key: _Compared(key, edition) for key in ("municipalities", "localities")}
            writers.update(local)
            hierarchy = Hierarchy(local, issue)
        for row in _legacy_rows(data, role, target, issue, source_hash=digest):
            digest = row["source_sha256"]
            if role == "regions":
                regional[row["region_id"]] = (row["source_row"], tuple(row[k] for k in COMPONENTS))
                writers[role].add(row)
                if edition.annual:
                    writers["averages"].add(row)
            else:
                if row["row_kind"] == "subject" and regional:
                    reference = regional.get(row["region_id"])
                    if not reference or reference[1] != tuple(row[k] for k in COMPONENTS):
                        differences.append(dict(region=row["region_id"], regions=reference and reference[0],
                                                municipalities=row["source_row"]))
                if row["row_kind"] not in ("subject", "section"):
                    empty = not any(row[k + "_status"] in ("reported", "unparsed") for k in COMPONENTS)
                    row["row_kind"] = municipal_kind(row["source_label"], empty)
                hierarchy.add(row, row["source_code"])
        if role == "municipalities":
            report["hierarchy"] = hierarchy.finish()
    for role, writer in writers.items():
        data, description = writer.finish()
        if not writer.count:
            continue
        reopened = sha256()
        for row in rows(data, role, target, issue, metadata=description):
            _observe(reopened, row["region"], row.get("municipality", row.get("locality", "")),
                     (row[k] for k in COMPONENTS))
        if writer.evidence.digest() != reopened.digest():
            raise ValueError("population.conversion_mismatch")
        if writer.findings["invalid_person_count"] or (role in ("regions", "averages")
                                                      and writer.statuses["unparsed"]):
            raise ValueError("population.invalid_value")
        report["compared"][role] = {"rows": writer.count, "semantic_sha256": reopened.hexdigest()}
        report["findings"].extend(role + "." + code for code in sorted(writer.findings))
        if writer.statuses["unparsed"]:
            report["findings"].append(role + ".unparsed")
        tables[role] = data
        descriptions[MEMBERS[role]] = description
    if not tables:
        raise ValueError("population.empty_export")
    if differences:
        report["findings"].append("published_subject_disagreement")
    report.update(tables=descriptions, source_sha256=digest, regional_differences=differences)
    return tables, report
