"""Build the independently specified monthly matrix from verified inputs."""

from bisect import bisect_left
from collections import defaultdict
from collections.abc import Callable, Iterable
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO

from stratbox.actions.products.regional_mart.profile import PREPARED_SCHEMA, PRODUCT_ID, PROFILE_ID, SHEETS
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import ExpectationSet, MemberKey, evaluate_coverage
from stratbox.shared.data.expectations.fulfillment import CoverageObservation
from stratbox.shared.data.prepared_inputs.models import AssetManifest, InputSnapshot
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.reference.geography.display_profile import display_rows
from stratbox.shared.reference.geography.registry import read_territories
from stratbox.shared.time.reporting_dates import reporting_axes, reporting_date

_FIELDS = {'geo_id', 'metric_id', 'unit', 'perimeter_id', 'value', 'status', 'source_coordinate'}
_PRESENT = {'observed', 'structural_zero'}
_ABSENT = {'suppressed', 'unavailable', 'not_applicable', 'unresolved_geography', 'parse_error'}
_MAX_MONTHS = 240
_MAX_ROWS = 100_000


def _read_rows(asset: AssetManifest, data: bytes, sheet, geography):
    source = csv.DictReader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    if source.fieldnames is None or len(source.fieldnames) != len(_FIELDS) or set(source.fieldnames) != _FIELDS:
        raise ValueError(f'Unsupported CSV schema for {asset.asset_id}.')
    for row in source:
        if None in row or not all(isinstance(value, str) for value in row.values()):
            raise ValueError(f'Invalid CSV row in {asset.asset_id} at {source.line_num}.')
        geo_id = row['geo_id']
        if row['metric_id'] != sheet.metric_id or geo_id not in geography:
            continue
        status = row['status']
        if (row['unit'] != sheet.unit or row['perimeter_id'] != asset.perimeter_id
                or row['perimeter_id'] != geography[geo_id].perimeter_id
                or not row['source_coordinate'].strip() or len(row['source_coordinate']) > 1024
                or status not in _PRESENT | _ABSENT):
            raise ValueError(f'Incompatible observation in {asset.asset_id} at {source.line_num}.')
        raw = row['value']
        if status in _PRESENT:
            try:
                value = Decimal(raw)
            except InvalidOperation:
                raise ValueError(f'Invalid number in {asset.asset_id} at {source.line_num}.') from None
            if (len(raw) > 80 or not value.is_finite() or value < 0 or value.adjusted() > 99
                    or value and value.adjusted() < -99
                    or sheet.unit == 'count' and value != value.to_integral_value()
                    or status == 'structural_zero' and value != 0):
                raise ValueError(f'Invalid number in {asset.asset_id} at {source.line_num}.')
        elif raw:
            raise ValueError(f'A nonnumeric status has a value in {asset.asset_id} at {source.line_num}.')
        else:
            value = None
        yield geo_id, {'value': value, 'raw': raw, 'status': status,
                       'source_coordinate': row['source_coordinate'], 'input_row': source.line_num}


def _office_dates(values, display_date, periods):
    """Select from dated snapshots with one qualified administrative assignment."""
    if not periods:
        return None
    index = bisect_left(periods, display_date)
    if index < len(periods) and periods[index] == display_date:
        return values[display_date], 'direct'
    if index:
        return values[periods[index - 1]], 'previous_snapshot'
    if (periods[0] - display_date).days <= 7:
        return values[periods[0]], 'following_snapshot'
    return None


def _selection(lower, upper, members):
    if (upper.year - lower.year) * 12 + upper.month - lower.month >= _MAX_MONTHS:
        raise ValueError('The pilot supports at most 240 months per edition.')
    axes = reporting_axes(lower, upper)
    if not axes['monthly']:
        raise ValueError('The requested interval contains no month end.')
    dataset = read_territories()
    selected = tuple(tuple(value.split(':', 1)) for value in members)
    if not 1 <= len(selected) <= 32 or any(len(value) != 2 for value in selected):
        raise ValueError('Select between one and 32 reviewed territory IDs.')
    geography = display_rows(dataset, as_of=axes['monthly'][-1], members=selected)
    by_id = {row.geo_id: row for row in geography}
    # Validate selected IDs against the dated hierarchy rather than inferring a region from a label.
    if any(row.order != 0 and row.parent_id is not None and row.parent_id in by_id
           and by_id[row.parent_id].order >= row.order for row in geography):
        raise ValueError('Display territories must follow their selected ancestors.')
    scope = f'{PRODUCT_ID}.{PROFILE_ID}'
    identity = fingerprint((PROFILE_ID, dataset.identity, geography_rows(geography), axes['monthly']))
    required = []
    applicable = {}
    for region in geography:
        namespace, code = region.geo_id.split(':', 1)
        for day in axes['monthly']:
            unit = dataset.resolve(namespace, code, as_of=day)
            applicable[region.geo_id, day] = unit
            if unit is not None:
                required.extend(_coordinate(scope, sheet.metric_id, region.geo_id, day) for sheet in SHEETS)
    return dataset, geography, by_id, axes, applicable, ExpectationSet(scope, identity, tuple(required), closed=True)


def _coordinate(scope, metric, geography, day):
    return MemberKey('coordinate', scope, (('metric', metric), ('geography', geography), ('period', day.isoformat())))


def declared_expectation(lower: date, upper: date, members: Iterable[str]) -> ExpectationSet:
    return _selection(lower, upper, members)[-1]


def assemble(snapshot: InputSnapshot, *, lower: date, upper: date, members: Iterable[str],
             expectation: ExpectationSet, read: Callable[[AssetManifest], bytes],
             checkpoint: Callable[[], None], native_rows) -> tuple[SourceDataset, CoverageObservation]:
    dataset, geography, by_id, axes, applicable, expected = _selection(lower, upper, members)
    if expectation != expected:
        raise ValueError('The declared expected coordinates differ from the selected profile and geography.')
    sheets = {sheet.series_id: sheet for sheet in SHEETS}
    index = defaultdict(dict)
    consumed = {}
    observation_count = 0
    for asset in snapshot.assets:
        checkpoint()
        sheet = sheets.get(asset.series_id)
        if not asset.selected or sheet is None:
            continue
        prepared = asset.representation == 'dataset' and asset.format == 'csv' and asset.schema_id == PREPARED_SCHEMA
        if asset.date_basis != sheet.date_basis or not (prepared or asset.representation == 'original'):
            raise ValueError(f'Unsupported representation of {asset.series_id}: {asset.relative_path}.')
        display_date = reporting_date(asset.source_date, sheet.date_basis)
        if sheet.date_basis != 'snapshot' and display_date not in axes['monthly']:
            continue
        data = read(asset)
        consumed[asset.asset_id] = asset
        observations = _read_rows(asset, data, sheet, by_id) if prepared else native_rows(asset, data, by_id)
        for geo_id, value in observations:
            checkpoint()
            key = sheet.metric_id, geo_id
            if display_date in index[key]:
                raise ValueError(f'Conflicting selected observations at {key!r} / {display_date}.')
            index[key][display_date] = {**value, 'source_date': asset.source_date,
                'asset_id': asset.asset_id, 'asset_sha256': asset.identity.sha256,
                'asset_path': asset.relative_path, 'issue_id': asset.issue_id,
                'revision': asset.revision, 'source': asset.source, 'asset_completeness': asset.completeness}
            observation_count += 1
            if observation_count > _MAX_ROWS:
                raise ValueError('The pilot observation budget was exceeded.')
    rows, present = [], []
    open_series = set()
    for sheet in SHEETS:
        for region in geography:
            key = sheet.metric_id, region.geo_id
            candidates = index[key]
            candidate_dates = tuple(sorted(candidates))
            namespace, code = region.geo_id.split(':', 1)

            def assignment(day):
                return dataset.resolve(namespace, code, as_of=day)

            periods_by_assignment = defaultdict(list)
            if sheet.date_basis == 'snapshot':
                for day in candidate_dates:
                    periods_by_assignment[assignment(day)].append(day)
            for day in axes['monthly']:
                checkpoint()
                current_assignment = applicable[key[1], day]
                if current_assignment is None:
                    value, kind = {'value': None, 'status': 'not_applicable'}, 'none'
                elif sheet.date_basis == 'snapshot':
                    selected_value = _office_dates(candidates, day, periods_by_assignment[current_assignment])
                    value, kind = selected_value or ({'value': None, 'status': 'unavailable'}, 'none')
                else:
                    value = candidates.get(day, {'value': None, 'status': 'unavailable'})
                    kind = 'direct' if day in candidates else 'none'
                row = {'metric': sheet.metric_id, 'geo_id': region.geo_id, 'period': day,
                       'unit': sheet.unit, 'perimeter': region.perimeter_id, 'alignment': kind, **value}
                if 'source_date' in row:
                    row['distance_days'] = (row['source_date'] - day).days
                    if row['asset_completeness'] != 'complete':
                        open_series.add(sheet.series_id)
                if current_assignment is not None and value['status'] in _PRESENT:
                    present.append(_coordinate(expected.scope, sheet.metric_id, region.geo_id, day))
                rows.append(row)
    observation = CoverageObservation(tuple(present), closed=not open_series)
    coverage = evaluate_coverage(expected, observation.members, phase='accepted', observation_closed=observation.closed)
    uses = tuple(SourceUse(SourceCoordinate(source_id=asset.series_id, issue_id=asset.issue_id,
        asset_id=asset.asset_id, material_identity=asset.identity, layout_identity=asset.schema_id,
        semantic_identity=PROFILE_ID), 'regional_observations', 'identity_checked', f'sha256:{asset.identity.sha256}')
        for _, asset in sorted(consumed.items()))
    matrix = SourceDataset(PRODUCT_ID, tuple(rows), {
        'profile_id': PROFILE_ID, 'snapshot_id': snapshot.snapshot_id,
        'snapshot_sha256': snapshot.identity.sha256, 'geography_sha256': dataset.identity.sha256,
        'geography': geography_rows(geography), 'axes': axes, 'coverage': coverage,
        'asset_ids': tuple(sorted(consumed)), 'open_series': tuple(sorted(open_series)),
    }, issue_id=snapshot.snapshot_id, lineage=dataset.lineage, source_uses=uses,
        assessment=Assessment(coverage.status, expected=tuple(item.identity for item in expected.required),
                              observed=tuple(item.identity for item in present), coverage=coverage))
    return matrix, observation


def geography_rows(rows):
    return tuple((row.geo_id, row.name_ru, row.level, row.parent_id, row.order, row.perimeter_id) for row in rows)
