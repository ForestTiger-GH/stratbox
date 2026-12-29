"""Read and stage delivered publication workbooks."""
from hashlib import sha256
from pathlib import Path
from stratbox.sdk.space.intake.managed import _heads, intake


def _frank_check(payload, fmt):
    """Use the package admission limits and an actual decoder, without running macros."""
    from stratbox.core.formats.spreadsheets.workbook_input import preview_workbook
    from stratbox.shared.errors import StratboxError

    try:
        preview = preview_workbook(payload, max_rows=1, max_columns=1)
    except (StratboxError, OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
        if getattr(error, 'outcome', None) == 'cancelled':
            raise
        return getattr(error, 'code', 'workbook.decoder_rejected')
    if preview.kind != fmt:
        return 'frank_rg.workbook_format_mismatch'


def frank_inventory(space, options, *, directory=None):
    """Share one read-only inventory and admission policy between review and staging."""
    from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize
    from stratbox.sdk.analytical.frank_directory import _families
    targets = _families(options.get('expected_families'))
    prefixes = {space.routes.resolve(target).prefix for target in targets}
    max_files = options.get('max_files', 1000)
    if type(max_files) is not int or not 1 <= max_files <= 10000:
        raise ValueError('max_files must be between 1 and 10000.')
    limit = int(options.get('max_archive_gib', 16) * 1024**3)
    member_limit = options.get('max_member_bytes') or limit
    unpacked_limit = options.get('max_unpacked_bytes') or limit
    known, deliveries, rejected = {}, [], []
    exceeded = (), (), (), {'code': 'frank_rg.inventory_limit'}
    for target, refs in _heads(space, prefixes).items():
        if target in targets:
            for ref in refs:
                if name := ref.metadata.get('filename'):
                    known[name.casefold()] = ref
    staged, total = {}, 0
    if space.mode != 'rebuild':
        for prefix in sorted(prefixes):
            try:
                rows = space._scan_collection(prefix, max_files=max_files)
            except ValueError as error:
                if not str(error).startswith('intake.limit'):
                    raise
                return exceeded
            for item in rows:
                if item.size > member_limit:
                    return exceeded
                source = item.bytes(limit=member_limit)
                filename = item.path.name
                key, digest = filename.casefold(), sha256(source).hexdigest()
                if key in staged:
                    if staged[key] != digest:
                        return (), (), (), {'code': 'frank_rg.delivery_conflict', 'filename': filename}
                    continue
                total += len(source)
                if total > unpacked_limit or len(staged) >= max_files:
                    return exceeded
                staged[key] = digest
                if key in known and known[key].sha256 == digest:
                    continue
                path = item.path.relative_to(space.root).as_posix()
                rule, period, fmt, problem = recognize(filename)
                if not problem and rule.source_id in targets and (error := _frank_check(source, fmt)):
                    rejected.append({'code': error, 'target': rule.source_id, 'issue': period.text,
                                     'path': path, 'sha256': digest})
                    continue
                # A failed same-name replacement must leave its confirmed predecessor available.
                known.pop(key, None)
                deliveries.append({'path': path, 'filename': filename, 'size': item.size, 'sha256': digest})
                if directory is not None:
                    (directory / filename).write_bytes(source)
    if len(set(known) | set(staged)) > max_files:
        return exceeded
    registered = []
    for ref in known.values():
        if ref.size > member_limit:
            return exceeded
        meta = ref.metadata
        state = space.store.probe(ref)
        error = None
        if state not in {'ready', 'restorable'}:
            error = 'frank_rg.member_' + state
        elif meta.get('workbook_validation') != 'container_and_preview.v1':
            error = _frank_check(space.store.read(ref, fallback=True), Path(meta['filename']).suffix[1:].lower())
        if error:
            rejected.append({'code': error, 'target': meta['target'], 'issue': meta['issue'],
                             'path': ref.relative_path, 'sha256': ref.sha256})
            continue
        registered.append(ref)
        deliveries.append({'path': ref.key, 'filename': meta['filename'], 'size': ref.size, 'sha256': ref.sha256})
    return tuple(deliveries), tuple(registered), tuple(rejected), None


def frank(space, directory, options):
    """Stage only new or changed files. Inventory limits apply across all families."""
    directory.mkdir()
    _, registered, rejected, problem = frank_inventory(space, options, directory=directory)
    options.update(input_dir=directory, registered_reports=registered, rejected_reports=rejected,
                   inventory_problem=problem)
