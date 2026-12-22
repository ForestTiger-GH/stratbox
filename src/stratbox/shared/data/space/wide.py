"""Lossless pivot for declared count tables. The CSV holds values, the descriptor holds cell evidence."""
import csv
from io import StringIO

from stratbox.shared.data.space.observation_csv import MAX_COLUMNS, MAX_FIELD, MAX_ROWS, decoded_csv


def _index(row, keys):
    return tuple(str(row['period' if key == 'source_date' else key]) for key in keys)


def admit(table, profile):
    target, keys, layouts, checks = profile.wide
    if table.series != target or table.semantics.get('profile') != profile.id or not table.rows:
        raise ValueError('records.profile_mismatch')
    matches = [items for start, end, items in layouts if start <= table.issue <= end]
    if len(matches) != 1:
        raise ValueError('records.profile_mismatch')
    allowed = {role: (member, alias) for role, member, alias in matches[0]}
    groups = {}
    for row in (*table.rows, *table.semantics.get('control_rows', ())):
        if (row['period'] != table.issue or row['unit'] != 'count' or row['scale'] != 1
                or allowed.get(row['metric']) != (row['member'], row['alias'])
                or 'level' not in keys and row['level'] != 0
                or row['value'] is not None and (type(row['value']) is not int or row['value'] < 0)):
            raise ValueError('records.profile_mismatch')
        cells = groups.setdefault(_index(row, keys), {})
        if row['member'] in cells:
            raise ValueError('records.coordinate_mismatch')
        cells[row['member']] = row['value']
    for cells in groups.values():
        for code, (total, *parts) in checks:
            if all(cells.get(k) is not None for k in (total, *parts)):
                if cells[total] != sum(cells[k] for k in parts):
                    raise ValueError('records.control_conflict')
            elif code in table.coverage.controls:
                raise ValueError('records.missing_control')


def pivot(table, profile, limit):
    _, keys, layouts, _ = profile.wide
    included = {row['alias'] for row in table.rows}
    aliases = tuple(alias for start, end, items in layouts if start <= table.issue <= end
                    for _, _, alias in items if alias in included)
    header = keys + aliases
    if len(header) > MAX_COLUMNS or len(header) != len(set(header)):
        raise ValueError('records.header_mismatch')
    locations, groups, cells = {}, [], []
    side = tuple(name for name in profile.order if name != 'value')
    for row in table.rows:
        index = _index(row, keys)
        if index not in locations:
            locations[index] = len(groups)
            groups.append({})
        position = locations[index]
        groups[position][row['alias']] = '' if row['value'] is None else str(row['value'])
        cells.append([position, *(row[name] for name in side)])
    stream = StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(header)
    for index, position in locations.items():
        values = index + tuple(groups[position].get(key, '') for key in aliases)
        if any(len(value) > MAX_FIELD for value in values):
            raise ValueError('records.field_limit')
        writer.writerow(values)
        if stream.tell() > limit:
            raise ValueError('records.size_limit')
    return stream.getvalue().encode('utf-8'), dict(index=keys, header=header, side=side, cells=cells)


def unpivot(data, descriptor):
    wide = descriptor['wide']
    reader = decoded_csv(data, max_rows=MAX_ROWS)
    header = next(reader)
    keys, side = tuple(wide['index']), tuple(wide['side'])
    if (header != tuple(wide['header']) or header[:len(keys)] != keys
            or side != tuple(k for k in descriptor['columns'] if k != 'value')
            or len(wide['cells']) != descriptor['row_count']):
        raise ValueError('records.header_mismatch')
    grid = [dict(zip(header, values)) for values in reader]
    rows, seen, used = [], set(), set()
    for position, *details in wide['cells']:
        row = dict(zip(side, details, strict=True))
        alias = row['alias']
        if (type(position) is not int or not 0 <= position < len(grid) or (position, alias) in seen
                or tuple(grid[position][k] for k in keys) != _index(row, keys) or alias in keys):
            raise ValueError('records.coordinate_mismatch')
        seen.add((position, alias))
        used.add(position)
        token = grid[position][alias]
        if token and (not token.isascii() or not token.isdecimal() or str(int(token)) != token):
            raise ValueError('records.invalid_quantity')
        rows.append(dict(row, value=int(token) if token else None))
    if (len(used) != len(grid) or set(header) != set(keys) | {alias for _, alias in seen}
            or any(token and key not in keys and (i, key) not in seen
                   for i, record in enumerate(grid) for key, token in record.items())):
        raise ValueError('records.row_count_mismatch')
    return tuple(rows)
