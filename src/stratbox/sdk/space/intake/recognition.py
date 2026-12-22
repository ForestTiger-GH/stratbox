"""Bounded discovery of declared incoming files and source-specific issue checks."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat

from stratbox.shared.data.space.layout import coordinate, relative_path


def issue_key(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if value is not None and not isinstance(value, str):
        raise ValueError('Expected an issue identifier or a date.')
    return value


def partition(route, issue):
    """Render the physical partition without losing the exact discovery key."""
    value = issue_key(issue) or ''
    kind = route.partition
    if kind == 'rolling':
        return 'rolling'
    if not value:
        raise ValueError(f'An issue is required for {route.target}.')
    if kind == 'capture':
        instant = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if instant.tzinfo is None:
            raise ValueError('Captures require an explicit UTC offset.')
        day = instant.astimezone(timezone.utc)
        fraction = f'-{day.microsecond:06d}' if day.microsecond else ''
        return day.strftime('%Y/c%Y%m%dt%H%M%S') + fraction + 'z'
    if kind in {'native', 'delivery'}:
        tag = sha256(value.encode()).hexdigest()[:32]
        return ('issues/i' if kind == 'native' else 'deliveries/d') + tag
    if kind == 'day':
        d = date.fromisoformat(value)
        if d.isoformat() != value or (route.target == 'fns.1yur' and d.day != 1):
            raise ValueError(f'Invalid daily issue for {route.target}.')
    elif kind == 'month':
        if date.fromisoformat(value + '-01').isoformat()[:-3] != value:
            raise ValueError('Invalid monthly issue.')
    elif kind == 'year':
        date.fromisoformat(value + '-01-01')
    elif kind == 'quarter':
        value = value.lower()
        if not re.fullmatch(r'[0-9]{4}-q[1-4]', value):
            raise ValueError('Invalid quarter.')
    else:
        raise ValueError(f'Unsupported partition {kind}.')
    return coordinate(value[:4] + '/' + value)


def _stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@dataclass(frozen=True)
class Incoming:
    path: Path
    declared: str | None
    size: int
    stamp: tuple
    year: str | None = None

    def conflicts(self, issue):
        """Test the exact delivery date and the optional year independently."""
        return (self.declared is not None and self.declared != issue
                or self.year is not None and self.year != issue[:4])

    def bytes(self, *, limit=256 * 1024**2):
        """Read one bounded, stable copy for both recognition and publication."""
        if self.size > limit:
            raise ValueError(f'intake.limit: {self.path.name}')
        if self.path.resolve(strict=True) != self.path or self.path.is_symlink():
            raise ValueError('intake.path_changed')
        with self.path.open('rb') as stream:
            if _stamp(os.fstat(stream.fileno())) != self.stamp:
                raise ValueError('intake.pending')
            data = stream.read(self.size + 1)
            if (len(data) != self.size or _stamp(os.fstat(stream.fileno())) != self.stamp
                    or _stamp(self.path.lstat()) != self.stamp or self.path.resolve() != self.path):
                raise ValueError('intake.pending')
        return data


def scan(incoming, *, max_files=10000, issue=None):
    """Inspect flat files, one year, declared issues and older dated deliveries."""
    # The first four address components belong to the route. Below those, a
    # year and an issue may be traversed. Asset and revision directories are
    # excluded by construction, including pending publications after a crash.
    todo = [(incoming, None, None)]
    result = []
    visited = 0
    while todo:
        path, year, declared = todo.pop()
        if path.resolve(strict=True) != path:
            raise ValueError('intake.unsafe_directory')
        with os.scandir(path) as entries:
            for entry in entries:
                visited += 1
                if visited > max_files:
                    raise ValueError('intake.limit: incomplete inventory')
                name = entry.name
                if name.startswith(('.', '~$')) or name.lower().endswith(('.part', '.crdownload', '.tmp')):
                    continue
                relative_path(name)
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    if declared is not None:
                        continue
                    if year is None:
                        if name in {'rolling', 'issues', 'deliveries', 'incoming'} or re.fullmatch('[reb][0-9]{6,}', name):
                            continue
                        if re.fullmatch('[0-9]{4}', name):
                            if issue is None or issue.removeprefix('c').startswith(name):
                                todo.append((Path(entry.path), name, None))
                            continue
                        if not re.fullmatch('[a-z0-9][a-z0-9._-]*', name):
                            continue
                    elif not re.fullmatch(year + r'(?:-[0-9]{2}(?:-[0-9]{2})?|-q[1-4])?|c' +
                                          year + r'[0-9]{4}t[0-9]{6}(?:-[0-9]+)?z', name):
                        continue
                    if issue is None or issue == name:
                        todo.append((Path(entry.path), year, name))
                elif stat.S_ISREG(info.st_mode):
                    result.append(Incoming(Path(entry.path), declared, info.st_size, _stamp(info), year))
                else:
                    raise ValueError(f'intake.unsafe_member: {name}')
    return tuple(sorted(result, key=lambda x: x.path.as_posix()))


def sme_date(data):
    from stratbox.shared.data.physical import JsonEvidence
    from stratbox.domains.fns.common.publications import SME_PUBLICATION

    def unique(pairs):
        row = dict(pairs)
        if len(row) != len(pairs):
            raise ValueError('intake.invalid_sme')
        return row

    # O-only inspection does not allocate numeric lexeme paths. A combined request
    # already owns this evidence and must not parse the response a second time.
    entries = (data.value if isinstance(data, JsonEvidence) else
               json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique))
    if (not isinstance(entries, (tuple, list)) or not entries
            or not all(isinstance(item, Mapping) for item in entries)):
        raise ValueError('intake.invalid_sme')
    if any(not isinstance(row.get('stat_date'), str) for row in entries):
        raise ValueError('intake.invalid_sme_date')
    days = {row.get('stat_date') for row in entries}
    if len(days) != 1 or not isinstance(next(iter(days)), str):
        raise ValueError('intake.issue_conflict')
    value = next(iter(days))
    try:
        actual = datetime.strptime(value, '%d.%m.%Y 00:00:00').date()
        if actual.strftime('%d.%m.%Y 00:00:00') != value or not SME_PUBLICATION.accepts(actual):
            raise ValueError('intake.invalid_sme_date')
        return actual.isoformat()
    except ValueError as exc:
        raise ValueError('intake.invalid_sme_date') from exc


def historical_rar(target, issue, suffix, data):
    """The one recorded ZIP suffix on a signed RAR. Archive decoding is still required."""
    return (target == 'fns.1yur' and issue == '2016-09-01' and suffix == 'zip'
            and data.startswith((b'Rar!\x1a\x07\x00', b'Rar!\x1a\x07\x01\x00')))


def check_carrier(target, suffix, data, *, issue=None):
    if not data:
        raise ValueError('intake.pending')
    if target == 'fns.sme' and suffix != 'json':
        raise ValueError('Expected an SME JSON response.')
    if target == 'fns.1yur' and suffix not in ('xls', 'xlsx', 'zip', 'rar'):
        raise ValueError('Expected an XLS, XLSX, ZIP or RAR publication.')
    if historical_rar(target, issue, suffix, data):
        suffix = 'rar'
    if suffix in ('zip', 'xlsx', 'xlsb', 'xlsm', 'docx', 'pptx'):
        from zipfile import ZipFile, is_zipfile
        from io import BytesIO
        if not is_zipfile(BytesIO(data)):
            raise ValueError('intake.incomplete_zip')
        if suffix == 'xlsx':
            with ZipFile(BytesIO(data)) as book:
                if 'xl/workbook.xml' not in book.namelist():
                    raise ValueError('intake.invalid_workbook')
    elif suffix == 'rar' and not data.startswith(b'Rar!\x1a\x07'):
        raise ValueError('intake.invalid_rar')
    elif suffix == 'xls' and not data.startswith(b'\xd0\xcf\x11\xe0'):
        raise ValueError('intake.invalid_xls')


FORM_FILE = re.compile(r'([0-9]{3})-([0-9]{4})([0-9]{2})([0-9]{2})\.(rar|zip|dbf)', re.I)


def native_issue(route, name):
    if route.asset_id in ('population_workbook', 'population_operational'):
        from stratbox.domains.rosstat.common.population.editions import native
        return native(route, name)
    rule = {
        'cbr.corporate_lending.debt_0105a': (r'01_05_A_Debt_corp_([0-9]{8})[.]xlsx', '%Y%m%d'),
        'cbr.corporate_lending.issuance_0104a': (r'01_04_A_New_loans_corp_([0-9]{8})[.]xlsx', '%Y%m%d'),
        'cbr.service_network.territorial_offices': (r'DivisionsPerRegion_([0-9]{6})[.]xlsx', '%d%m%y'),
        'cbr.project_finance.escrow': (r'(?:escrow[_-])?([0-9]{8})[.](?:xlsx|html?)', '%d%m%Y'),
    }.get(route.target)
    if rule and (match := re.fullmatch(rule[0], name, re.I)):
        return datetime.strptime(match[1], rule[1]).date().isoformat()
    # The issue is useful only when the publisher's name also identifies
    # a specific asset. A dated annex must not become the main report.
    rosstat = {
        ('rosstat.socioeconomic_russia', 'report'):
            (r'osn-([0-9]{1,2}-[0-9]{4})[.]pdf', '%m-%Y', '%Y-%m'),
        ('rosstat.socioeconomic_regions', 'regional_archive'):
            (r'info-stat-([0-9]{1,2}-[0-9]{4})[.](?:zip|rar)', '%m-%Y', '%Y-%m'),
    }.get((route.publication_id, route.asset_id))
    if rosstat and (match := re.fullmatch(rosstat[0], name, re.I)):
        return datetime.strptime(match[1], rosstat[1]).strftime(rosstat[2])
    return None


def attachment_rule(catalog, route, name):
    """Match an indexed rolling attachment using the publisher's reviewed naming rules."""
    if route.partition != 'rolling':
        return None
    record = catalog.domains.get(route.target, kind='series')
    settings = getattr(record.publication, 'settings', None)
    if getattr(settings, 'asset', None) is None:
        return None
    matches = [rule for rule in settings.siblings
               if name.casefold().startswith(rule.prefix.casefold()) and
               name.casefold().endswith(rule.suffix.casefold())]
    if len(matches) > 1:
        raise ValueError(f'intake.ambiguous_attachment: {name}')
    if matches:
        return matches[0]
    return None


def kep_workbook(route, stem):
    return (route.publication_id == 'rosstat.short_term_indicators.publications'
            and route.asset_id == 'main_workbook'
            and re.fullmatch(r'(?:kep|кэп)[ _-]?2?', stem, re.I) is not None)


def identify(route, item, data, requested=None, *, attachment=None):
    name = item.path.name
    suffix = item.path.suffix[1:].lower()
    target = route.target
    inferred = native_issue(route, name)
    if route.asset_id in ('population_workbook', 'population_operational') and not inferred:
        return None
    if target == 'fns.sme':
        inferred = sme_date(data)
    elif route.slot.startswith('form-0409'):
        match = FORM_FILE.fullmatch(name)
        if match:
            if route.slot != 'form-0409' + match[1]:
                return None
            inferred = '-'.join(match.groups()[1:4])
        else:
            return None
    elif route.partition in ('day', 'month', 'year'):
        pattern = {'day': r'[0-9]{4}-[0-9]{2}-[0-9]{2}', 'month': r'[0-9]{4}-[0-9]{2}',
                   'year': r'[0-9]{4}'}[route.partition]
        if re.fullmatch(pattern, item.path.stem):
            inferred = item.path.stem
    if item.year and route.partition == "year":
        if inferred and item.year != inferred:
            raise ValueError(f'intake.issue_conflict: {name} is outside year {item.year}')
        inferred = item.year
    if item.declared and inferred and inferred != item.declared:
        raise ValueError(f'intake.issue_conflict: {name}: {item.declared} != {inferred}')
    # A query is not evidence that an unlabelled file covers the requested issue.
    if attachment is not None and attachment.source_id != target:
        return None
    day = inferred or item.declared or (attachment.document_id if attachment is not None else '')
    # For a KEP workbook with a fixed native name the operator declares the month.
    if not day and requested and kep_workbook(route, item.path.stem):
        day = requested
    if (item.year and day and route.partition in {'year', 'day', 'month', 'quarter'}
            and day[:4] != item.year):
        raise ValueError(f'intake.issue_conflict: {name} is outside year {item.year}')
    if requested is not None and day != requested and (day or route.partition != 'rolling'):
        if not day:
            raise ValueError(f'intake.issue_required: put {name} under its declared issue folder')
        return None
    partition(route, day)
    check_carrier(target, suffix, data, issue=day)
    return day
