"""Public population table roles and reversible filenames."""
from pathlib import Path
import re

from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, OPERATIONAL, CHANNELS, COLLECTION, LAYOUTS, carrier_name
from stratbox.domains.russia.rosstat.common.population.records import COLUMNS, MAX_BYTES, ROLES, rows, selection
from stratbox.domains.russia.rosstat.common.population.indicators import candidate, codes, plan_fields, synonym
from stratbox.shared.data.materials.carriers import Material

COMPACT = "group"
_SUFFIX = {"regions": "", "municipalities": "-MUN", "localities": "-LOC"}
_STOCK = re.compile(r"([0-9]{4})-01-01_POPULATION(-MUN|-LOC)?(-OP)?\.csv")
_AVERAGE = re.compile(r"([0-9]{4})_POPULATION-AVG\.csv")


def table_roles(target):
    if target not in CHANNELS:
        raise ValueError("population.channel_required")
    return ROLES if target == BULLETIN else tuple(r for r in ROLES if r != "averages")


def supplied_filename(target, issue):
    """Infer only an unambiguous single-workbook edition. Archives need the actual name."""
    edition = LAYOUTS.get((target, str(issue)))
    return carrier_name(target, issue, "xlsx") if edition and not edition.members else None


def filename(target, issue, table):
    issue = str(issue)
    selection(target, issue, (table,))
    if table == "averages":
        return f"{int(issue) - 1}_POPULATION-AVG.csv"
    channel = "-OP" if target == OPERATIONAL else ""
    return f"{issue}-01-01_POPULATION{_SUFFIX[table]}{channel}.csv"


def identify(name):
    """Return the publisher channel, issue year and role, including the mean's next-year issue."""
    if match := _AVERAGE.fullmatch(name):
        key = BULLETIN, str(int(match[1]) + 1), "averages"
    elif match := _STOCK.fullmatch(name):
        role = {marker: role for role, marker in _SUFFIX.items()}[match[2] or ""]
        key = OPERATIONAL if match[3] else BULLETIN, match[1], role
    else:
        raise ValueError("population.filename_invalid")
    if filename(*key) != name:
        raise ValueError("population.filename_invalid")
    return key


def decode(target, data, *, issue, table):
    columns = COLUMNS[table]
    return tuple({key: row[key] for key in columns}
                 for row in rows(data, table, target, str(issue)))


def bound_file(path):
    path = Path(path)
    if (path.parent.parts[-4:] != tuple(COLLECTION.split("/")) or path.is_symlink()
            or any(parent.is_symlink() for parent in path.parents)
            or not path.is_file() or path.stat().st_size > MAX_BYTES):
        raise ValueError("population.path_invalid")
    identity = identify(path.name)
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("population.record_size_limit")
    return identity, raw


def read_file(path):
    (target, issue, role), raw = bound_file(path)
    return decode(target, raw, issue=issue, table=role)


def extract(target, data, *, issue, roles=("regions",), box):
    """Execute the same registered grouped operation used by managed extraction."""
    issue = str(issue)
    selected = selection(target, issue, roles)
    material = Material(data, source_id=target, metadata={"issue_id": issue})
    inputs = {"material": material, "issue": {"issue_id": issue, "roles": selected}}
    with box.invoke("operation.records.extract_group", target=target, inputs=inputs,
                    parameters={"issue_id": issue}) as result:
        result.require()
        return dict(result.output("tables"))


def align(target, data, *, issue, table, metrics=(), regions=()):
    """Attach the published geography and calendar without altering native bytes."""
    from stratbox.domains.russia.rosstat.common.population.indicators import INDICATORS
    from stratbox.domains.russia.rosstat.common.population.records import observations
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.datasets.models import IntegratedDataset
    prefix = "population_mean." if table == "averages" else "population."
    names = (name.removeprefix(CHANNELS[target] + ".") for name in metrics)
    wanted = {name if "." in name else prefix + name for name in names}
    indicators = {i.id: i for i in INDICATORS if i.id.startswith(prefix)}
    if wanted - indicators.keys():
        raise ValueError("records.unknown_population_indicator")
    values, flags, found = [], set(), set()
    issue = str(issue)
    for row in rows(data, table, target, issue):
        if regions and row["region"] not in regions:
            continue
        found.add(row["region"])
        for item in observations(row, table, target):
            if wanted and item["metric"] not in wanted:
                continue
            if reason := item["projection_restriction"]:
                flags.add(reason)
            mean = table == "averages"
            item.update(value=int(item["value"]) if item["value"] is not None else None,
                        scale=1, measure_kind="mean" if mean else "stock",
                        dimensions={"channel": CHANNELS[target]},
                        period=(item["period_start"], item["period_end"]) if mean else item["period"])
            values.append(item)
    if not values or set(regions) - found:
        raise ValueError("records.region_missing")
    meta = {"role": table, "publication_channel": CHANNELS[target], "unit": "person",
            "bindings": {key: dict(indicators[key].titles) for key in sorted(wanted or indicators)}}
    return IntegratedDataset(target, tuple(values), meta, issue,
        assessment=Assessment("partial" if flags else "complete", tuple(sorted(flags))))
