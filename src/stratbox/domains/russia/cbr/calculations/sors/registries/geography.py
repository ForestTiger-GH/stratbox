from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

import pandas as pd

from stratbox.domains.russia.cbr.calculations.sors.schema import FD_NAME_TO_CODE
from stratbox.domains.russia.cbr.calculations.sors.schema import FD_ORDER

_PARENT_MEMBERS = {
    'Архангельская область': (
        'в том числе Ненецкий автономный округ',
        'Архангельская область без данных по Ненецкому автономному округу',
    ),
    'Тюменская область': (
        'в том числе Ханты-Мансийский автономный округ - Югра',
        'в том числе Ямало-Ненецкий автономный округ',
        'Тюменская область без данных по Ханты-Мансийскому автономному округу - Югре и Ямало-Ненецкому автономному округу',
    ),
}


def build_geography_registry(region_specs) -> tuple[pd.DataFrame, pd.DataFrame]:
    parent_names = set(_PARENT_MEMBERS)
    atomic_rows: list[dict[str, object]] = []
    for spec in region_specs:
        if spec.region_kind in {'country_total', 'federal_district_total'}:
            continue
        if spec.canonical_name in parent_names:
            continue
        fd_name = str(spec.federal_district_name or '')
        fd_code = FD_NAME_TO_CODE.get(fd_name)
        if not fd_code:
            raise StratboxValueError('sors.geography_district_unknown', context=diagnostic_context(references={'region_ref': spec.canonical_name, 'district_ref': fd_name}))
        atomic_rows.append(
            {
                'region_code': str(spec.code),
                'region_name': str(spec.canonical_name),
                'region_kind': str(spec.region_kind),
                'region_order': int(spec.order),
                'federal_district_code': fd_code,
                'federal_district_name': fd_name,
                'federal_district_order': FD_ORDER[fd_code],
            }
        )
    atomic = pd.DataFrame(atomic_rows).sort_values('region_order').reset_index(drop=True)
    if len(atomic) != 85:
        raise StratboxValueError('sors.geography_atomic_count', context=diagnostic_context(numbers={'expected_count': 85, 'actual_count': len(atomic)}))
    if atomic['region_code'].duplicated().any() or atomic['region_name'].duplicated().any():
        raise StratboxValueError('sors.geography_atomic_duplicate')

    by_name = atomic.set_index('region_name')['region_code'].astype(str).to_dict()
    all_codes = tuple(atomic['region_code'].astype(str))
    node_rows: list[dict[str, object]] = []
    for spec in region_specs:
        fd_name = str(spec.federal_district_name or '') or None
        fd_code = FD_NAME_TO_CODE.get(fd_name or '')
        if spec.region_kind == 'country_total':
            members = all_codes
        elif spec.region_kind == 'federal_district_total':
            members = tuple(
                atomic.loc[
                    atomic['federal_district_name'].eq(fd_name), 'region_code'
                ].astype(str)
            )
        elif spec.canonical_name in _PARENT_MEMBERS:
            members = tuple(by_name[name] for name in _PARENT_MEMBERS[spec.canonical_name])
        else:
            members = (by_name[str(spec.canonical_name)],)
        node_rows.append(
            {
                'geography_node_id': str(spec.code),
                'geography_name': str(spec.canonical_name),
                'geography_kind': str(spec.region_kind),
                'geography_order': int(spec.order),
                'federal_district_code': fd_code,
                'federal_district_name': fd_name,
                'federal_district_order': None if fd_code is None else FD_ORDER[fd_code],
                'atomic_region_codes': members,
            }
        )
    nodes = pd.DataFrame(node_rows).sort_values('geography_order').reset_index(drop=True)
    if len(nodes) != 96:
        raise StratboxValueError('sors.geography_published_count', context=diagnostic_context(numbers={'expected_count': 96, 'actual_count': len(nodes)}))
    if nodes['geography_node_id'].duplicated().any():
        raise StratboxValueError('sors.geography_node_duplicate')

    seen: set[str] = set()
    for fd_code, group in atomic.groupby('federal_district_code', sort=False):
        current = set(group['region_code'].astype(str))
        if seen & current:
            raise StratboxValueError('sors.geography_district_overlap', context=diagnostic_context(references={'district_ref': fd_code}))
        seen.update(current)
    if seen != set(all_codes):
        raise StratboxValueError('sors.geography_partition_incomplete')
    return nodes, atomic
