"""Verify group evidence without consuming unselected table bodies."""

def member_proofs(store, members, budget, *, migration=False):
    from stratbox.sdk.space.acquisition.records import record_profile
    from stratbox.sdk.space.acquisition.population import eligible_pair, qualified
    from stratbox.domains.russia.rosstat.common.population.records import MEMBERS, SCHEMAS
    if sum(m.size for m in members) > budget.limits.max_input_bytes:
        raise ValueError("universe.total_input_limit")
    if store.check_receipts(members):
        raise ValueError("universe.receipt_invalid")
    proofs = []
    for item in members:
        budget.check()
        if store.probe(item) not in ("ready", "restorable"):
            raise ValueError("universe.member_changed")
        profile = record_profile(item)
        meta = item.metadata
        if profile == "legacy.source-observations.v1":
            raise ValueError("universe.unreviewed_profile")
        if migration and profile == "source-observations.v1" and "writer" not in meta and "types" not in meta:
            # This lexical reader is reached only from a verified five-table migration.
            profile = "legacy.source-observations.v1"
        if profile in SCHEMAS.values():
            root = item.key.removesuffix(item.member)
            pair = tuple(store.member(root + member) for member in meta["tables"])
            if not (qualified if migration else eligible_pair)(pair) or not store.check_members(pair):
                raise ValueError("universe.incomplete_release")
            if item.parent_path:
                parent = store.member(item.parent_path)
                if (parent.role != "originals" or parent.sha256 != meta["source_sha256"]
                        or parent.revision != item.revision or parent.prefix != item.prefix):
                    raise ValueError("universe.parent_changed")
        proofs.append([item.key, profile, meta.get("reader_identity", profile + "/1"),
                       meta.get("method_identity", item.basis), meta.get("source_sha256", item.sha256),
                       meta["target"], meta.get("issue", meta.get("issue_id", ""))])
    return proofs


def contributions(store, item, profile, max_rows, box):
    from stratbox.sdk.space.acquisition.records import iter_records
    from stratbox.domains.russia.rosstat.common.population.records import SCHEMAS
    if profile == "legacy.source-observations.v1":
        from stratbox.shared.data.space.observation_csv import decoded_csv
        stream = decoded_csv(store.read(item), max_rows=max_rows)
        columns = next(stream)
        if tuple(item.metadata["columns"]) != columns:
            raise ValueError("universe.header_invalid")
        count = 0
        for count, values in enumerate(stream, 1):
            yield dict(zip(columns, values)), ""
        if item.metadata["row_count"] != count:
            raise ValueError("universe.observation_count_mismatch")
        return
    for row in iter_records(store, item, use="universe", max_rows=max_rows, box=box):
        # A user-authored column is never a projection restriction.
        blocked = row.get("projection_restriction", "") if profile in SCHEMAS.values() else ""
        yield row, blocked

