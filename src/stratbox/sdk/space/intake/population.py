"""Explicit import of old wide exports into an independent destination data space."""
from stratbox.domains.russia.rosstat.methods.population.legacy import convert
from stratbox.sdk.space.acquisition.population import retain_tables


def migrate_records(space, target, issue, files, *, expected=None):
    """Validate all supplied old CSVs before committing any output. Never change the inputs."""
    tables, report = convert(target, issue, files, expected=expected)
    metadata = dict(report, source_kind="legacy_export")
    refs = retain_tables(space, target, str(issue), tables, metadata=metadata,
                         source_hash=report["source_sha256"])
    return refs, report
