"""frank rg / methods / publications / inventory."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import replace
from pathlib import PurePosixPath
from collections.abc import Mapping
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.domains.russia.frank_rg.common.naming import canonical_filename
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize


def scan(inputs, settings: DeliverySettings, context):
    inventory = inputs["index"]
    entries = inventory.entries if hasattr(inventory, "entries") else inventory.get("entries", ()) if isinstance(inventory, Mapping) else inventory
    if not isinstance(entries, (tuple, list)):
        raise StratboxTypeError("frg.material_inventory_required")
    limit = context.parameters.get("max_items", 10000)
    if type(limit) is not int or limit < 1 or len(entries) > limit:
        raise StratboxValueError("frg.inventory_limit")
    assets, findings = [], []
    observed_inventory = []
    seen = set()
    for entry in entries:
        context.checkpoint()
        if isinstance(entry, Mapping):
            path = str(entry.get("path", entry.get("location", "")))
            name = str(entry.get("filename", PurePosixPath(path).name))
            size, mtime = entry.get("size", entry.get("size_bytes")), entry.get("mtime")
        elif isinstance(entry, str):
            path, name, size, mtime = entry, PurePosixPath(entry).name, None, None
        else:
            path = str(getattr(entry, "path", ""))
            name = str(getattr(entry, "filename", PurePosixPath(path).name))
            size, mtime = getattr(entry, "size", None), getattr(entry, "mtime", None)
        if not path or path in seen:
            raise StratboxValueError("frg.inventory_path_invalid")
        seen.add(path)
        observed_inventory.append((path, name, size, mtime))
        rule, period, format, diagnostic = recognize(name)
        if diagnostic:
            findings.append(diagnostic + ":" + path)
            continue
        if settings.source_id and rule.source_id != settings.source_id:
            continue
        assets.append(PublicationAsset(rule.source_id, period.text, "main", path, format,
            {"filename": name, "size": size, "mtime": mtime, "delivery": "filestore",
             "canonical_filename": canonical_filename(period, rule, format),
             "filename_date": period.snapshot_date.isoformat() if period.week_no is None else None,
             "publication_period": period.text, "week_number": period.week_no,
             "issue_order": (period.snapshot_date.year, period.snapshot_date.month,
                 period.week_no or 0, period.snapshot_date.day),
             "economic_period": "requires_table_interpretation"}))
    assessment = Assessment("partial" if findings else "complete", tuple(findings),
        observed=tuple(entry.source_id + ":" + entry.issue_id for entry in assets),
        qualifications=frozenset({"delivered_inventory_scope", "filename_attribution"}))
    inventory_identity = fingerprint(tuple(observed_inventory))
    assets = tuple(replace(asset, metadata={**asset.metadata, "inventory_identity": inventory_identity}) for asset in assets)
    listing = PublicationListing("frank_rg", assets, assessment, (inventory_identity,))
    return {"listing": listing, "coverage": assessment}
