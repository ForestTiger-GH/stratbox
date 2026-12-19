"""Bank of Russia reporting publications at exact form and issue coordinates."""
from collections.abc import Mapping
from contextlib import contextmanager
from datetime import date
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.selection import publication_key

from stratbox.sdk.space.intake.recognition import FORM_FILE as _ORIGINAL
from stratbox.actions.operations.originals.material.retain_local import RETAIN_FILE
from stratbox.sdk.analytical._publication_index import observed_publications


FEED = FeedTarget('cbr.reporting_forms.publications')
FORMATS = ('rar', 'zip', 'dbf')
# Only failures before admission of publisher bytes can qualify as source gaps.
# Policy violations, malformed responses, digest mismatches and local failures are separate.
_UNAVAILABLE_HTTP = frozenset({
    'http.unauthorized', 'http.forbidden', 'http.origin_suspended', 'http.not_found',
    'http.server_error', 'http.rate_limited', 'http.connection_failed', 'http.timeout',
})


def publisher_gap(codes):
    """Dependency failures may accompany a denial. Other causes require investigation."""
    causes = set(codes) - {'execution.dependency_failed', 'acceptance.required_obligation_failed'}
    return bool(causes) and causes <= _UNAVAILABLE_HTTP


def manual_forms(inspected, formats, requested):
    """Keep ambiguous coordinates in the plan while withholding their carriers."""
    manual, conflicts = {}, {}
    for item in inspected:
        match = _ORIGINAL.fullmatch(item.path.name)
        if not match:
            continue
        code, y, m, d, fmt = match.groups()
        issue = date(int(y), int(m), int(d)).isoformat()
        if fmt.lower() not in formats or not requested(code, issue):
            continue
        key = code, issue
        if key in manual:
            conflicts[key] = f'selection.ambiguous_revision: {code} {issue}'
        elif item.conflicts(issue):
            conflicts[key] = f'intake.issue_conflict: {item.path.name}'
        manual[key] = item
    return manual, conflicts


@contextmanager
def stage_form_files(files, directory):
    """Expose the feed's checked locator grammar without renaming stored objects."""
    if not isinstance(files, Mapping) or len(files) > 10_000:
        raise ValueError('Expected at most 10,000 managed form candidates.')
    staged = {}
    with TemporaryDirectory(prefix='form-locators-', dir=directory) as staging:
        for (code, issue), value in files.items():
            path = Path(value)
            fmt = path.suffix.lower().removeprefix('.')
            if (not re.fullmatch('[0-9]{3}', code) or fmt not in FORMATS
                    or date.fromisoformat(issue).isoformat() != issue or path.is_symlink() or not path.is_file()):
                raise ValueError('Invalid managed reporting form coordinate.')
            canonical = f"{code}-{issue.replace('-', '')}.{fmt}"
            if _ORIGINAL.fullmatch(path.name):
                if path.name.lower() != canonical:
                    raise ValueError('The delivered filename contradicts the registered form coordinate.')
            else:
                path = shutil.copyfile(path, Path(staging) / canonical)
            staged[code, issue] = path
        yield staged


def local_publications(context, directory):
    if isinstance(directory, Mapping):
        entries = [PublicationAsset(FEED.id, issue, 'form-0409' + code,
            context.relative(path), path.suffix[1:].lower(), {'discovery': 'caller_local'})
            for (code, issue), path in directory.items()]
        return PublicationListing('cbr', tuple(entries))
    root = Path(directory).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f'Originals directory is required: {root}')
    entries = []
    for path in sorted(root.rglob('*')):
        match = _ORIGINAL.fullmatch(path.name)
        if match is None or path.is_symlink() or not path.is_file():
            continue
        form, year, month, day, fmt = match.groups()
        issue = date(int(year), int(month), int(day)).isoformat()
        entries.append(PublicationAsset(FEED.id, issue, 'form-0409' + form, context.relative(path),
            fmt.lower(), {'discovery': 'caller_local'}))
        if len(entries) > 10_000:
            raise ValueError('The local RAR/ZIP/DBF index exceeds 10,000 candidates.')
    return PublicationListing('cbr', tuple(entries))


def select_originals(context, query, *, originals_dir, index):
    listing = local_publications(context, originals_dir) if originals_dir is not None else None
    selection, report, listing = observed_publications(context, FEED, query, index=index, listing=listing)
    ambiguous_keys = set(report.ambiguous)
    ambiguous = {(asset.asset_id[-3:], asset.issue_id) for asset in listing.entries
                 if publication_key(asset) in ambiguous_keys}
    return selection.entries, ambiguous, report


def source_key(code, issue):
    return SourceStateKey(FEED.id, issue, 'form-0409' + code)


def direct_asset(context, code, issue, fmt):
    with context.invoke('command.request.prepare', target=FEED,
            inputs={'query': {'role': 'asset', 'form_code': code, 'issue_id': issue, 'format': fmt}}) as result:
        request = result.require().output('request')
    return PublicationAsset(FEED.id, issue, 'form-0409' + code, request.url, fmt,
        {'discovery': 'explicit_locator'})


def receive_original(context, asset, retained, destination, *, snapshot=None, target=None):
    key = SourceStateKey(asset.source_id, asset.issue_id, asset.asset_id)
    inputs = {'locator': asset, 'destination': context.relative(destination / fingerprint(key))}
    if asset.metadata.get('discovery') == 'caller_local':
        return RETAIN_FILE.id, {'target': target or FEED, 'inputs': inputs, 'snapshot': snapshot}
    if context.mode == 'update' and retained is not None and retained.baseline is not None:
        baseline = retained.baseline
        saved_format = retained.reference.metadata.get('format')
        # The HTTP owner validates the complete representation identity,
        # including the URL, before applying validators.
        if saved_format in {None, asset.format}:
            inputs['retained'] = baseline
    return 'operation.material.receive', {'target': FEED, 'inputs': inputs}


def reopen_original(context, retained, asset):
    with context.invoke('command.request.prepare', target=FEED, inputs={'locator': asset}) as result:
        request = result.require().output('request')
    with context.invoke('command.material.inspect', inputs={'material': retained.reference}) as result:
        inspection = result.require().output('inspection')
    if inspection.format != asset.format:
        raise ValueError(f'The retained original format differs from the selected {asset.format} publication.')
    with context.invoke('command.material.identify', target=FEED, inputs={
            'material': retained.reference, 'retained': retained.acquisition, 'inspection': inspection,
            'asset': asset, 'request': request}) as result:
        material = result.require().output('material')
    if material.claim.attribution != 'verified':
        raise ValueError('The retained original lacks verified acquisition evidence for the selected publication.')
    return material
