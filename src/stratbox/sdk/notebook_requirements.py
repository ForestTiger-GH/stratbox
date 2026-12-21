"""Task-specific requirements for a notebook running in the selected kernel."""

from importlib.metadata import PackageNotFoundError, distribution
import json
import os
from pathlib import Path
import subprocess
import sys
import warnings

from stratbox.core.runtime.dependencies import MissingExtra, require_extra
from stratbox.sdk.analytical.catalog import EXTRA_MODULES, TASKS


def installation_extras(task, *, local=False, options=None, profile=None, reopen=False) -> tuple[str, ...]:
    """Project the request before installation and again before execution."""
    if type(local) is not bool:
        raise TypeError('local must be a boolean.')
    spec = TASKS[task]
    selected = spec.installation_extras(mode='offline' if local else 'update',
                                        profile=profile, options=options, reopen=reopen)
    return ('notebooks', *selected)


def _requirements(extras):
    from packaging.requirements import Requirement

    try:
        rows = distribution('stratbox').requires or ()
    except PackageNotFoundError as error:
        # Only an explicitly selected source checkout can use project metadata.
        source = Path(__file__).resolve().parent.parent
        project = source.parent.parent / 'pyproject.toml'
        if (os.environ.get('STRATBOX_DEVELOPMENT') != '1' or not project.is_file()
                or source != project.parent / 'src' / 'stratbox'):
            raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution') from error
        try:
            if sys.version_info >= (3, 11):
                import tomllib
            else:
                import tomli as tomllib
            with project.open('rb') as stream:
                metadata = tomllib.load(stream)['project']
            if metadata['name'] != 'stratbox':
                raise ValueError('Wrong project metadata.')
            return {extra: tuple(Requirement(row) for row in metadata['optional-dependencies'][extra])
                    for extra in extras}
        except (KeyError, OSError, TypeError, ValueError, ImportError) as invalid:
            raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution',
                               detail='invalid_source_metadata') from invalid
    try:
        requirements = tuple(Requirement(row) for row in rows)
    except (ValueError, TypeError) as error:
        raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution',
                           detail='invalid_requirement') from error
    return dict.fromkeys(extras, requirements)


def check_requirements(extras) -> dict[str, str]:
    """Check selected runtime imports and every applicable requirement in this kernel.

    Return only public module names and distribution versions. Compression
    support is a separate capability because some routes never read a RAR.
    """
    extras = tuple(dict.fromkeys(extras))
    if not extras or set(extras) - EXTRA_MODULES.keys():
        raise ValueError('Select known notebook extras.')
    require_extra('packaging', 'notebooks', distribution_name='packaging')
    from packaging.utils import canonicalize_name

    result = {}
    for extra, rows in _requirements(extras).items():
        for module in EXTRA_MODULES[extra]:
            matches = tuple(row for row in rows if canonicalize_name(row.name) == canonicalize_name(module))
            active = tuple(row for row in matches if row.marker is None or row.marker.evaluate({'extra': extra}))
            if not active:
                detail = 'inactive_marker' if matches else 'requirement_missing'
                raise MissingExtra(module, extra, reason='missing_distribution', detail=detail)
            for requirement in active:
                require_extra(module, extra, requirement=requirement)
            result[module] = distribution(active[0].name).version
    return result


def _probe_reader():
    from stratbox.core.formats.archives.members import ArchiveError, RarArchiveReader

    try:
        RarArchiveReader().verify_compressed_support()
    except MissingExtra as error:
        return error.detail
    except (PermissionError, ArchiveError) as error:
        if isinstance(error, PermissionError) or isinstance(error.__cause__, PermissionError):
            return 'process_denied'
        return error.code
    return None


# Keep the kernel's import roots, including user site, without rerunning its
# startup hooks. Pass paths through stdin and report only a controlled reason.
_PROBE = """
import json
from pathlib import Path
import sys
roots, expected = json.load(sys.stdin)
sys.path[:] = roots
import rarfile
import stratbox
if [str(Path(m.__file__).resolve()) for m in (stratbox, rarfile)] != expected:
    print('origin_mismatch')
else:
    from stratbox.sdk.notebook_requirements import _probe_reader
    print(_probe_reader() or 'ready')
"""


def rar_diagnostic() -> str | None:
    """Verify a known compressed RAR5 member and its digest under a timeout."""
    import stratbox

    try:
        reader = require_extra('rarfile', 'rar', distribution_name='rarfile')
    except MissingExtra as error:
        return error.detail
    origins = [Path(m.__file__).resolve() for m in (stratbox, reader)]
    roots = [str(origins[0].parents[1]), str(origins[1].parent), *map(str, sys.path)]
    try:
        attempt = subprocess.run(
            [sys.executable, '-I', '-S', '-c', _PROBE], timeout=20,
            input=json.dumps([roots, list(map(str, origins))]), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
    except PermissionError:
        return 'process_denied'
    except subprocess.TimeoutExpired:
        return 'timeout'
    except (OSError, subprocess.SubprocessError):
        return 'process_unavailable'
    status = attempt.stdout.strip()
    if attempt.returncode:
        return 'probe_failed'
    if status == 'ready':
        return None
    if status in ('archive.rar_extractor_unavailable', 'archive.invalid_rar', 'process_denied',
                  'origin_mismatch', 'missing_module', 'missing_dependency', 'import_failed'):
        return status
    return 'probe_failed'


def check_rar() -> bool:
    """Report unavailability without dropping the archive from a mixed selection."""
    reason = rar_diagnostic()
    if reason:
        warnings.warn(f'Compressed RAR is unavailable ({reason}). Choose a kernel with a working '
                      'RAR extractor for compressed members.', RuntimeWarning, stacklevel=2)
    return reason is None
