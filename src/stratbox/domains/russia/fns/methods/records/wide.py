"""Read supplied archives without claiming that the original file was seen."""
from hashlib import sha256

from stratbox.domains.russia.fns.common.bindings import columns
from stratbox.domains.russia.fns.common.calendars import day
from stratbox.domains.russia.fns.common.indicators import LEGAL, SME
from stratbox.domains.russia.fns.methods.records.native import _build
from stratbox.shared.data.space.observation_csv import decoded_csv
from stratbox.shared.errors import StratboxValueError


def read_wide(series, issue, data, profile, selection=None):
    issue = day(issue).isoformat()
    roles = {alias: key for key, (_, alias) in columns(series, issue, profile).items()}
    reader = decoded_csv(data, max_rows=10000)
    names = next(reader)
    axes = {'region_code', 'region_name', 'source_date', 'level'}
    if not {'region_code', 'region_name'} <= set(names) or not roles:
        raise StratboxValueError('statistics.profile_invalid')
    historical = 'source_date' not in names and 'level' not in names
    if ((not historical and not axes <= set(names)) or historical and profile in ('R1', 'R3')
            or profile == 'R4' and not historical):
        raise StratboxValueError('statistics.profile_invalid')
    unavailable = 'le_bankruptcy_proceedings__all'
    aliases = [name for name in names if name not in axes]
    allowed_empty = {unavailable} if series == LEGAL and issue < '2021-02-01' else set()
    if not aliases or set(aliases) - roles.keys() - allowed_empty:
        raise StratboxValueError('statistics.profile_invalid')
    identity = sha256(data).hexdigest()
    rows, seen = [], set()
    for number, tokens in enumerate(reader, 2):
        fields = dict(zip(names, tokens, strict=True))
        code, label = fields['region_code'], fields['region_name']
        level = fields.get('level', '0' if code else '2' if label.strip().casefold() == '\u0440\u043e\u0441\u0441\u0438\u0439\u0441\u043a\u0430\u044f \u0444\u0435\u0434\u0435\u0440\u0430\u0446\u0438\u044f' else '1')
        if (fields.get('source_date', issue) != issue or level not in ('0', '1', '2')
                or profile == 'R4' and level != '0' or (level, code, label if not code or series == LEGAL and code == '50' else '') in seen):
            raise StratboxValueError('statistics.invalid_row')
        seen.add((level, code, label if not code or series == LEGAL and code == '50' else ''))
        perimeter = ('published_territory' if series == LEGAL else 'published_subject',
                     'published_district' if series == LEGAL else 'published_federal_district',
                     'published_national')[int(level)]
        for alias in aliases:
            token = fields[alias]
            if alias not in roles and not token:
                continue
            if alias not in roles or token and token not in ('*', '…') and not (token.isascii() and token.isdecimal()):
                raise StratboxValueError('statistics.invalid_quantity')
            status = 'missing' if not token else 'withheld' if token in ('*', '…') else 'reported'
            rows.append(dict(period=issue, unit='count', scale=1, metric=roles[alias], level=int(level),
                region_code=code, region_name=label, perimeter=perimeter, value_status=status,
                value=int(token) if status == 'reported' else None, raw_token=token,
                evidence_ref=f'sha256:{identity}#row={number}&column={alias}'))
    available = tuple(roles[alias] for alias in aliases if alias in roles)
    table = _build(series, issue, identity, rows, profile, available,
                   origin=identity, method=series + '.archive.v1')
    if selection:
        from stratbox.domains.russia.fns.methods.records.native import project
        return project(table, selection, profile=profile)
    return table
