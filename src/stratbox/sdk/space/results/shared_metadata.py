"""Portable interpretation evidence for shared source editions.

A receipt from the writer's execution journal never grants access in the
receiving space. Its own readers still check the method, schema and payload.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import json
import re

from stratbox.shared.data.assessment import ASSESSMENT_STATUSES
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.observation_csv import MAX_COLUMNS, MAX_ROWS, SCHEMA, WRITER
from stratbox.shared.identity import canonical_manifest_bytes


LEGACY_FIELDS = frozenset("""
target issue issue_id publication_id asset_id table tables schema source_sha256
slot source_id edition_id extension source_name filename original_names record_names member_filenames format partition
method method_id method_version parser_version source_revision interpretation
publication_channel naming_method as_of release_date publication_date
dataset_id unit period date_basis encoding columns delimiter row_count
""".split())
_COMMON = LEGACY_FIELDS | {
    "received_at", "published_on", "source_date", "source_size", "schema_id", "media_type", "charset"}
_OBSERVATIONS = frozenset("""
writer types table_sha256 coverage dataset_identity method_identity dataset_shell
observation_count null_encoding identity period_selection selection_status forms_signature
""".split())
_STATEMENTS = frozenset({"minfin.nwf.volume", "minfin.nwf.preferred_shares", "minfin.nwf.veb_deposits"})
_CAPTURE = frozenset("observed_at captured_on official_as_of table_sha256 value_count".split())
_PAIR = frozenset("layout_id method_identity reader_identity findings source_kind".split())
_DBF = frozenset("policy include_deleted dbf_inventory".split())
_NAMES = {"record_names", "original_names", "member_filenames"}
_TABLE_FIELDS = frozenset("""
schema columns row_count observation_count nonempty_totals status_counts row_kinds findings
examples quality coverage average_available sha256 size
""".split())
_LISTS = {"columns", "period_selection", "findings", "operand_ids"}
_SHELL_TYPES = frozenset("""
data.source_dataset data.derived_dataset data.source_coordinate data.source_use data.assessment
data.processing_finding data.coverage_coordinate data.coverage_assessment
data.validation_certificate identity.byte_identity
""".split())
_PRIVATE = re.compile(
    r"(?:^|[^a-z0-9])(?:password|passwd|secret|credential[s]?|auth(?:orization)?|"
    r"access_token|token|api_key|cookie|headers?|private_key|local_path|run_id|space_id|"
    r"session_id|provider_scope|request_url)(?:$|[^a-z0-9])", re.I)
_HEX = re.compile("[0-9a-f]{64}")
_TAGS = frozenset("missing null bool decimal int float text date datetime json".split())


def portable(value, *, shell=False, depth=0):
    if depth > 80:
        return False
    if isinstance(value, dict):
        if shell and ("type" in value and value["type"] not in _SHELL_TYPES
                      or value.keys() & {"bytes", "ndarray", "numpy_scalar", "dataframe"}):
            return False
        return all(portable(k, shell=shell, depth=depth + 1)
                   and portable(v, shell=shell, depth=depth + 1) for k, v in value.items())
    if isinstance(value, list):
        return all(portable(v, shell=shell, depth=depth + 1) for v in value)
    if isinstance(value, str):
        return (value.isprintable() and not value.startswith("/") and "\\" not in value
                and ":/" not in value and ".." not in value.split("/")
                and (not shell or not _PRIVATE.search(value)))
    return value is None or type(value) in (bool, int)


def _shell(value, meta):
    """Only a bounded, rowless typed dataset can authorize reconstruction."""
    from stratbox.shared.data.codecs.portable import restore_tree
    from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset
    from stratbox.shared.errors.exceptions import StratboxError

    if type(value) is not str or len(value.encode()) > 1024**2:
        return False
    try:
        tree = json.loads(value)
        if (not portable(tree, shell=True)
                or json.dumps(tree, separators=(",", ":"), ensure_ascii=False, allow_nan=False) != value):
            return False
        item = restore_tree(tree, max_nodes=100_000, max_depth=64)
        expected = DerivedDataset if meta.get("schema") == "cbr.forms.calculated" else SourceDataset
        return (type(item) is expected and not item.rows and item.native is None
                and item.history_membership is None and item.source_id == meta["target"]
                and (not meta.get("issue") or item.issue_id == meta["issue"])
                and item.assessment.status == meta["coverage"]
                and (meta["target"] not in _STATEMENTS
                     or tuple(meta.get("findings", ())) == tuple(map(str, item.assessment.findings))))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError, OverflowError, StratboxError):
        return False


def _field(key, part, meta):
    if key == "dataset_shell":
        return _shell(part, meta)
    if not portable(part):
        return False
    if key in {"transcription", "review"}:
        return isinstance(part, dict) and portable(part, shell=True)
    if key in _NAMES:
        return isinstance(part, dict) and all(type(v) is str for v in part.values())
    if key == "tables":
        return (meta.get("publication_channel") in ("bulletin", "operational")
                and isinstance(part, dict) and all(isinstance(t, dict) and set(t) <= _TABLE_FIELDS
                                                   and portable(t, shell=True) for t in part.values()))
    if key == "types":
        return isinstance(part, dict)
    if key in _LISTS:
        return isinstance(part, list) and all(type(v) is str for v in part)
    return part is None or type(part) in (str, bool, int)


def _statistical(meta):
    """Transport only a sealed statistical descriptor. Never export writer capabilities."""
    from stratbox.shared.data.space.statistical_csv import coverage_proof, MAX_DESCRIPTOR
    d = meta['descriptor']
    _require(len(canonical_manifest_bytes(d)) <= MAX_DESCRIPTOR
             and fingerprint(d) == meta['group_identity'] and d['sha256'] == meta['table_sha256']
             and all(d[k] == meta[k] for k in ('writer', 'issue', 'target', 'schema', 'profile_id',
                                                'selection_id', 'table', 'edition', 'row_count')))
    proof = coverage_proof(d)
    _require(proof.complete == meta['coverage_complete'] and list(proof.controls) == meta['controls'])
    # Basis is canonical JSON with table metadata only. Inspect leaf strings, not escaped JSON syntax.
    def safe(tree):
        if isinstance(tree, dict):
            return all(safe(k) and safe(v) for k, v in tree.items())
        if isinstance(tree, list):
            return all(map(safe, tree))
        if isinstance(tree, str):
            return not (tree.startswith(('/', '\\')) or re.search(r'^[A-Za-z]:[\\/]', tree)
                        or '://' in tree or '..' in tree.split('/'))
        return True
    _require(safe(json.loads(d['basis'])) and safe({k: v for k, v in d.items() if k != 'basis'}))
    names = ('writer', 'issue', 'issue_id', 'target', 'asset_id', 'schema', 'profile_id', 'selection_id',
             'table', 'edition', 'descriptor', 'group_identity', 'row_count', 'table_sha256',
             'coverage_complete', 'controls', 'denominator_identity', 'record_names')
    result = {k: meta[k] for k in names}
    _require(safe({k: v for k, v in result.items() if k != 'descriptor'}))
    return result


def project(role, metadata):
    """Export a closed profile, including restrictions that prevent improper reuse."""
    meta = json.loads(canonical_manifest_bytes(metadata))
    if role == 'records' and meta.get('writer') == 'statistical_csv':
        return _statistical(meta)
    allowed = _COMMON
    if role in ("originals", "readables"):
        allowed = allowed | {"publication_mode"}
    if role == "originals":
        allowed |= {"observed_at", "captured_on", "official_as_of"}
    elif role == "records":
        if meta.get("schema") == "statistical.matrix":
            allowed |= {"writer", "table_sha256", "native_issue", "source_kind"}
        elif meta.get("schema") == "minfin.calculated":
            allowed |= {"calculation", "operand_ids", "derivation_id", "table_sha256", "coverage", "findings"}
        elif meta.get("schema") == "regional.office-density.annual.v1":
            allowed |= {"kind", "comparison_scope", "input_evidence", "table_sha256", "coverage"}
        elif meta.get("schema") == SCHEMA:
            allowed |= _OBSERVATIONS
            if meta.get("target") in _STATEMENTS:
                allowed |= {"findings"}
        elif meta.get("schema") == "cbr.forms.calculated":
            allowed |= _OBSERVATIONS | {"operand_identity", "operand_sha256"}
        elif meta.get("schema") == "cbr.bank-offices.wide.v1":
            allowed |= _CAPTURE
        elif meta.get("publication_channel") in ("bulletin", "operational"):
            allowed |= _PAIR
    elif role == "readables" and meta.get("schema") == "anchored-transcription":
        allowed |= {"transcription", "review"}
    elif role == "technical" and meta.get("schema") == "dbf-csv.v1":
        allowed |= _DBF
    result = {}
    for key in allowed & meta.keys():
        part = meta[key]
        if _field(key, part, meta):
            result[key] = part
        elif (key in ("forms_signature", "period_selection", "findings")
              or key == "tables" and meta.get("publication_channel") in ("bulletin", "operational")) and part:
            # Never turn a slice into the complete series or omit quality restrictions.
            raise ValueError("directory.invalid_evidence")
    return result


def _require(ok):
    if not ok:
        raise ValueError("directory.invalid_evidence")


def _hash(value):
    return type(value) is str and _HEX.fullmatch(value) is not None


def _observations(meta, members):
    _require(len(members) == 1 and meta["writer"] == WRITER
             and meta["coverage"] in ASSESSMENT_STATUSES
             and meta["null_encoding"] == "typed-empty" and meta["encoding"] == "utf-8"
             and meta["table_sha256"] == members[0]["sha256"]
             and _hash(meta["dataset_identity"]) and _hash(meta["method_identity"]))
    cols, types, count = meta["columns"], meta["types"], meta["row_count"]
    _require(isinstance(cols, list) and 0 < len(cols) <= MAX_COLUMNS
             and all(type(name) is str and name.strip() for name in cols)
             and len(set(cols)) == len(cols) and isinstance(types, dict) and set(cols) == types.keys()
             and type(count) is int and 0 <= count <= MAX_ROWS
             and count == meta["observation_count"] and (count or meta.get("forms_signature")))
    # A filtered table must remain filtered, even if a provider has a local
    # execution receipt. A remote receipt cannot be used to open that journal.
    for runs in types.values():
        _require(isinstance(runs, list))
        total = 0
        for tag, size in runs:
            _require(tag in _TAGS and type(size) is int and size > 0)
            total += size
        _require(total == count)


def _offices(meta, members):
    instant = datetime.fromisoformat(meta["observed_at"])
    _require(len(members) == 1 and meta["table_sha256"] == members[0]["sha256"]
             and instant.utcoffset() is not None and datetime.fromisoformat(meta["issue"]) == instant
             and instant.astimezone(timezone(timedelta(hours=3))).date() == date.fromisoformat(meta["captured_on"])
             and type(meta["row_count"]) is int and meta["row_count"] >= 0)
    if meta.get("official_as_of"):
        date.fromisoformat(meta["official_as_of"])


def _population(meta, members):
    from stratbox.domains.russia.rosstat.common.population.records import MEMBERS, SCHEMAS, COLUMNS

    _require(_hash(meta["method_identity"]) and bool(meta["reader_identity"])
             and meta["layout_id"] == meta["publication_channel"] + "-" + meta["issue"]
             and {i["name"] for i in members} == set(meta["tables"]) <= set(MEMBERS.values()))
    for item in members:
        role = item["name"].partition("/")[0]
        table = meta["tables"][item["name"]]
        _require(type(table["row_count"]) is int and table["row_count"] > 0
                 and type(table["observation_count"]) is int and table["observation_count"] > 0
                 and table["schema"] == SCHEMAS[role] and tuple(table["columns"]) == COLUMNS[role]
                 and table["coverage"] == "complete" and table["size"] == item["size"]
                 and table["sha256"] == item["sha256"])


def _dbf(meta, members):
    inventory = {item["name"]: item["sha256"] for item in members}
    names = {name for name in inventory if name.endswith(".csv")}
    _require(names and set(inventory) == names | {name + ".preservation.json" for name in names}
             and _hash(meta["policy"]) and meta["dbf_inventory"] == fingerprint(inventory))


def validate(group):
    role, meta, members = group["role"], group["metadata"], group["members"]
    _require(project(role, meta) == meta)
    schema = meta.get("schema")
    if meta.get('writer') == 'statistical_csv':
        _require(role == 'records' and len(members) == 1 and members[0]['sha256'] == meta['table_sha256']
                 and members[0]['name'] == 'table/part-0001.csv')
        return
    if "source_sha256" in meta:
        _require(_hash(meta["source_sha256"]))
    if role != "wiki" and meta.get("received_at"):
        _require(datetime.fromisoformat(meta["received_at"]).utcoffset() is not None)
    if role == "originals":
        for item in members:
            if "source_sha256" in meta and item["name"].startswith("source."):
                _require(meta["source_sha256"] == item["sha256"])
        return
    if role == "wiki":
        return
    if schema and meta.get("schema_id"):
        _require(schema == meta["schema_id"])
    if schema == "regional.office-density.annual.v1":
        from stratbox.sdk.space.execution.density import density_names
        _require(role == "records" and len(members) == 1 and members[0]["name"] == "office-density.csv"
                 and _hash(meta["comparison_scope"]) and _hash(meta["input_evidence"])
                 and group["parent"] is None)
        density_names(meta, group["prefix"], group["basis"], members[0]["sha256"])
        return
    if schema in ("statistical.matrix", "minfin.calculated"):
        _require(role == "records" and len(members) == 1 and meta["issue"] == meta["issue_id"]
                 and members[0]["name"] == meta["table"] + "/part-0001.csv"
                 and members[0]["sha256"] == meta["table_sha256"]
                 and group["prefix"].endswith("/" + meta["slot"]) and bool(meta["target"]))
        if schema == "statistical.matrix":
            _require(meta["writer"] == "compact_matrix" and meta["source_kind"] in ("publication", "detached")
                     and ("source_sha256" in meta) == (meta["source_kind"] == "publication")
                     and (meta["source_kind"] == "publication" or group["parent"] is None))
        else:
            from stratbox.domains.russia.minfin.derived_records import TABLES
            stem = TABLES[meta["calculation"]]
            _require(meta["target"].startswith("minfin.") and group["parent"] is None
                     and re.fullmatch(re.escape(stem) + "-[0-9a-f]{16}", meta["table"])
                     and _hash(meta["derivation_id"]) and isinstance(meta["operand_ids"], list)
                     and meta["coverage"] in ASSESSMENT_STATUSES and isinstance(meta["findings"], list))
        return
    if schema == SCHEMA:
        _require(role == "records")
        _observations(meta, members)
        if meta["target"] in _STATEMENTS:
            _require(meta["coverage"] == "partial" and bool(meta.get("dataset_shell"))
                     and meta["findings"] in (["minfin.document.anchored_grid_only"],
                                              ["minfin.document.reviewed_fields_only"]))
    elif schema == "cbr.forms.calculated":
        _require(role == "records" and meta.get("table") in ("form-model", "form-adjustments")
                 and _hash(meta["operand_identity"]) and _hash(meta["operand_sha256"])
                 and meta.get("dataset_shell") and meta["row_count"] > 0
                 and not meta.get("forms_signature"))
        _observations(meta, members)
        _require(members[0]["name"] == meta["table"] + "/part-0001.csv")
    elif schema == "cbr.bank-offices.wide.v1":
        _require(role == "records")
        _offices(meta, members)
    elif schema == "anchored-transcription":
        from stratbox.shared.data.transcription import validate_claim
        claim = meta["transcription"]
        validate_claim(claim)
        review = meta["review"]
        _require(role == "readables" and len(members) == 1
                 and set(review) == {"reviewer", "decision", "sha256"}
                 and review["decision"] == "accepted" and review["sha256"] == members[0]["sha256"]
                 and type(review["reviewer"]) is str and 0 < len(review["reviewer"].strip()) <= 256
                 and all(claim[k] == meta[k] for k in ("source_sha256", "target", "issue_id", "asset_id")))
    elif schema == "dbf-csv.v1":
        _require(role == "technical")
        _dbf(meta, members)
    elif meta.get("publication_channel") in ("bulletin", "operational") and role == "records":
        _require(not group["parent"] or group["parent"]["role"] == "originals")
        _population(meta, members)
    else:
        return
    _require(_hash(meta["source_sha256"]) and bool(meta["target"])
             and type(meta["issue"]) is str and meta["issue"] == meta["issue_id"]
             and group["prefix"].endswith("/" + meta["slot"]) and bool(meta["asset_id"]))


def check_routes(space, groups):
    """Apply the receiver's current routing rules before storing any source files."""
    from stratbox.sdk.space.intake.recognition import partition

    for group in groups:
        meta = group["metadata"]
        if 'publication_mode' in meta:
            from stratbox.shared.data.space.publication import mode
            route = space.routes.resolve(meta['target'], meta['asset_id'])
            _require(group['role'] in ('originals', 'readables')
                     and meta['publication_mode'] == mode(space.routes, route)
                     and group['prefix'] == '/'.join((route.prefix, partition(route, meta['issue']), route.slot)))
        if group['role'] == 'records' and meta.get('writer') == 'statistical_csv':
            from stratbox.actions.preparation.selection import service
            from stratbox.sdk.space.acquisition.groups import _profile
            target, issue = meta['target'], meta['issue']
            route = space.routes.resolve(target, meta['asset_id'])
            profile = _profile(space, target, meta['profile_id'])
            _require(profile.identity == meta['descriptor']['profile_identity'])
            scope = fingerprint((target, route.asset_id, issue, meta['table'], profile.identity, meta['selection_id']))
            if getattr(space._catalog.domains.get(target), 'statistical_service', None):
                owner = service(space._catalog, target)
                if hasattr(owner, 'filename'):
                    scope = fingerprint((scope, meta['edition']))
                    _require(meta['record_names'] == {'table/part-0001.csv': owner.filename(
                        target, issue, meta['table'], meta['selection_id'], meta['edition'])})
            _require(group['prefix'] == '/'.join((route.prefix, partition(route, issue), route.slot, 'profiles', scope)))
            continue
        if group["role"] not in ("records", "technical", "readables") or (
                meta.get("schema") not in (SCHEMA, "statistical.matrix", "minfin.calculated",
                                           "cbr.forms.calculated", "cbr.bank-offices.wide.v1", "dbf-csv.v1", "anchored-transcription")
                and "layout_id" not in meta):
            continue
        route = space.routes.resolve(meta["target"], meta["asset_id"])
        if meta.get("schema") == "statistical.matrix":
            from stratbox.actions.preparation.selection import service
            owner = service(space._catalog, meta["target"])
            _require(getattr(owner, "COMPACT", None) == "matrix"
                     and meta["table"] in owner.table_roles(meta["target"])
                     and meta["record_names"] == {group["members"][0]["name"]:
                         owner.filename(meta["target"], meta["issue"])})
        elif meta.get("schema") == "minfin.calculated":
            from stratbox.sdk.space.layout.naming import record_names
            from stratbox.shared.data.space.source_profiles import source_profile
            _require(meta["record_names"] == record_names(space.routes, route, meta["issue"],
                     [group["members"][0]["name"]], source_profile(route).table))
        expected = "/".join((route.prefix, partition(route, meta["issue"]), route.slot))
        _require(group["prefix"] == expected and meta["publication_id"] == route.publication_id
                 and meta["asset_id"] == route.asset_id)
