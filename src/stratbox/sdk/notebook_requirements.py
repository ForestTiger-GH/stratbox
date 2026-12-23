"""Task-specific requirements for a notebook running in the selected kernel."""

from dataclasses import dataclass, replace
from importlib.metadata import PackageNotFoundError, distribution
import json
from pathlib import Path
import re
import subprocess
import sys
import warnings

from stratbox.core.runtime.dependencies import MissingExtra, inspect_extra, require_extra
from stratbox.sdk.analytical.catalog import EXTRA_MODULES, TASKS


def installation_extras(task, *, local=False, options=None, profile=None, reopen=False) -> tuple[str, ...]:
    """Project the request before installation and again before execution."""
    if type(local) is not bool:
        raise TypeError('local must be a boolean.')
    spec = TASKS[task]
    selected = spec.installation_extras(mode='offline' if local else 'update',
                                        profile=profile, options=options, reopen=reopen)
    return ('notebooks', *selected)


def source_project() -> Path | None:
    """Locate metadata belonging to this SDK, independently of the working directory."""
    package = Path(__file__).resolve().parent.parent
    if package.name != 'stratbox' or package.parent.name != 'src':
        return None
    project = package.parent.parent / 'pyproject.toml'
    # Never silently combine a broken source tree with an unrelated distribution.
    if project.is_symlink() or not project.is_file() or not (package / '__init__.py').is_file():
        raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution',
                           detail='invalid_source_metadata')
    return project


def _requirements(extras):
    from packaging.requirements import Requirement

    project = source_project()
    if project is not None:
        import tomllib
        try:
            with project.open('rb') as stream:
                metadata = tomllib.load(stream)['project']
            if metadata['name'] != 'stratbox':
                raise ValueError('Wrong project metadata.')
            groups = metadata['optional-dependencies']
            return {extra: tuple(Requirement(row) for row in groups[extra]) for extra in extras}
        except (KeyError, OSError, TypeError, ValueError) as invalid:
            raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution',
                               detail='invalid_source_metadata') from invalid
    try:
        rows = distribution('stratbox').requires or ()
    except PackageNotFoundError as error:
        raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution') from error
    try:
        requirements = tuple(Requirement(row) for row in rows)
    except (ValueError, TypeError) as error:
        raise MissingExtra('stratbox', 'notebooks', reason='missing_distribution',
                           detail='invalid_requirement') from error
    return dict.fromkeys(extras, requirements)


# Verify prerequisites before importing packages that import them in turn.
_PREREQUISITE = {'requests': 'urllib3', 'pandas': 'numpy'}
_ACTION = {
    'missing_module': 'install', 'missing_distribution': 'metadata',
    'missing_dependency': 'dependencies', 'native_import_failed': 'native',
    'import_failed': 'repair', 'invalid_version': 'metadata',
    'version_incompatible': 'update', 'loaded_version_mismatch': 'restart',
    'module_version_mismatch': 'repair', 'loaded_origin_mismatch': 'restart',
    'shadowed_module': 'origin', 'invalid_source_metadata': 'project',
    'invalid_requirement': 'project', 'requirement_missing': 'project',
    'inactive_marker': 'project', 'blocked': 'prerequisite',
    'rar_reader_unavailable': 'reader',
}


def _version(value):
    # Local labels and malformed metadata may identify a private build or a path.
    if not isinstance(value, str):
        return None
    public = value.partition('+')[0]
    if len(public) <= 64 and re.fullmatch(r'(?:[0-9]+!)?[0-9]+(?:\.[0-9]+)*(?:(?:a|b|rc)[0-9]+)?'
                                          r'(?:\.post[0-9]+)?(?:\.dev[0-9]+)?', public):
        return public
    return None


@dataclass(frozen=True)
class DependencyCheck:
    """One selected module. Only catalog names and public values leave the check."""

    group: str
    module: str
    distribution: str
    required: str | None = None
    installed: str | None = None
    loaded: str | None = None
    status: str = 'ready'
    reason: str | None = None
    blocked_by: str | None = None
    purpose: str | None = None
    conditional: bool = False
    probe: str | None = None

    @property
    def action(self):
        return _ACTION.get(self.reason, 'none')

    def failure(self, error):
        detail = error.detail if error.detail in _ACTION else error.reason
        return replace(self, status='failed', reason=detail if detail in _ACTION else 'import_failed',
                       installed=_version(error.installed), loaded=_version(error.loaded))

    def blocked(self, cause):
        return replace(self, status='blocked', reason='blocked', blocked_by=cause)

    def exception(self):
        """Preserve the single-error contract of the public extension API."""
        detail = reason = self.reason
        if reason == 'version_incompatible':
            detail = f'version {self.installed}, required {self.required}'
        elif reason in ('loaded_version_mismatch', 'module_version_mismatch', 'invalid_version'):
            reason = 'version_incompatible'
        elif reason in ('invalid_source_metadata', 'requirement_missing', 'invalid_requirement', 'inactive_marker'):
            reason = 'missing_distribution'
        elif reason in ('native_import_failed', 'shadowed_module', 'loaded_origin_mismatch'):
            reason = 'import_failed'
        return MissingExtra(self.module, self.group, reason=reason, detail=detail,
                            installed=self.installed, loaded=self.loaded)


def _check_module(check, rows, blocked_by, *, deferred=False):
    from packaging.utils import canonicalize_name
    from packaging.specifiers import SpecifierSet

    name = canonicalize_name(check.module)
    matches = [row for row in rows if canonicalize_name(row.name) == name]
    active = [row for row in matches if row.marker is None or row.marker.evaluate({'extra': check.group})]
    if not active:
        return replace(check, status='failed', reason='inactive_marker' if matches else 'requirement_missing')
    constraint = SpecifierSet(','.join(str(row.specifier) for row in active))
    # Never render an arbitrary equality string, URL, marker or local version.
    spec = str(constraint)
    if len(spec) <= 128 and re.fullmatch(r'[0-9<>=!~*.,]+', spec):
        check = replace(check, required=spec)
    try:
        extra = inspect_extra(check.module, check.group, check.distribution, specifier=constraint,
                              load=blocked_by is None and not deferred)
    except MissingExtra as error:
        return check.failure(error)
    checked = replace(check, installed=_version(extra.installed), loaded=_version(extra.loaded))
    if blocked_by:
        return checked.blocked(blocked_by)
    return replace(checked, status='deferred') if deferred else checked


def inspect_requirements(extras, *, rar_required=None) -> tuple[DependencyCheck, ...]:
    """Collect independent results. Only notebook admission requests a RAR reader probe."""
    extras = tuple(dict.fromkeys(extras))
    if not extras or set(extras) - EXTRA_MODULES.keys():
        raise ValueError('Select known notebook extras.')
    selected = [DependencyCheck(group, module, module)
                for group in sorted(extras, key=lambda group: group != 'notebooks')
                for module in sorted(EXTRA_MODULES[group], key=lambda name: name in _PREREQUISITE)]
    return _inspect_modules(selected, rar_required=rar_required)


def inspect_task(task, *, local=False, options=None, profile=None, reopen=False):
    """Check only the modules used by this task, with one optional archive probe."""
    if type(local) is not bool:
        raise TypeError('local must be a boolean.')
    modules = TASKS[task].runtime_requirements(mode='offline' if local else 'update',
                                              options=options, profile=profile, reopen=reopen)
    selected = [DependencyCheck(item.group, item.module, item.module, purpose=item.purpose,
                                conditional=item.conditional) for item in modules]
    # Even RAR-only download preferences may be satisfied by verified local evidence.
    # The regional inventory may be all records. Leave input opening to the selected parser.
    return _inspect_modules(selected, rar_required=False, defer_readers=task == 'regional_mart')


def _inspect_modules(selected, *, rar_required, defer_readers=False):
    extras = tuple(dict.fromkeys(row.group for row in selected))
    if not selected or any(row.module not in EXTRA_MODULES.get(row.group, ()) for row in selected):
        raise ValueError('Select known notebook modules.')
    selected = sorted(selected, key=lambda row: (row.group != 'notebooks', row.module in _PREREQUISITE))
    try:
        require_extra('packaging', 'notebooks', distribution_name='packaging')
        groups = _requirements(extras)
    except (MissingExtra, ImportError) as error:
        cause = 'stratbox' if isinstance(error, MissingExtra) and error.module == 'stratbox' else 'packaging'
        failure = DependencyCheck('notebooks', cause, cause)
        if isinstance(error, MissingExtra):
            failure = failure.failure(error)
        else:
            failure = replace(failure, status='failed', reason='import_failed')
        return (failure, *(row.blocked(cause) for row in selected if row.module != cause))

    results = {}
    for row in selected:
        prerequisite = _PREREQUISITE.get(row.module)
        if 'packaging' in results and results['packaging'].status != 'ready':
            checked = row.blocked('packaging')
        else:
            blocked = prerequisite if prerequisite in results and results[prerequisite].status != 'ready' else None
            try:
                checked = _check_module(row, groups[row.group], blocked,
                                        deferred=defer_readers and row.conditional)
            except (ImportError, OSError, TypeError, ValueError, AttributeError, RuntimeError):
                checked = replace(row, status='failed', reason='import_failed')
        if row.group == 'rar' and rar_required is not None:
            if checked.status == 'ready':
                problem = rar_diagnostic()
                if problem is not None:
                    checked = replace(checked, status='failed', reason='rar_reader_unavailable',
                                      probe=problem if problem in _PROBE_REASONS else 'probe_failed')
        if checked.status == 'failed' and (row.conditional or
                                           (row.group == 'rar' and rar_required is False)):
            checked = replace(checked, status='optional')
        results[row.module] = checked
    return tuple(results.values())


def check_requirements(extras) -> dict[str, str]:
    """Return checked versions, raising the first failure for direct callers."""
    checks = inspect_requirements(extras)
    for check in checks:
        if check.status == 'failed':
            raise check.exception()
    return {check.module: check.installed for check in checks}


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


_PROBE_REASONS = frozenset({
    'process_denied', 'process_unavailable', 'timeout', 'archive.rar_extractor_unavailable',
    'archive.invalid_rar', 'origin_mismatch', 'missing_module', 'missing_dependency',
    'import_failed', 'probe_failed',
})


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
