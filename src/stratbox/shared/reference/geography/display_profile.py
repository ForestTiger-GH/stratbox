"""A display geography pins order separately from historical parentage."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from stratbox.shared.reference.geography.territories import TerritoryDataset


@dataclass(frozen=True, slots=True)
class DisplayTerritory:
    geo_id: str
    name_ru: str
    level: str
    parent_id: str | None
    order: int
    perimeter_id: str


def display_rows(dataset: TerritoryDataset, *, as_of: date,
                 members: Iterable[tuple[str, str]]) -> tuple[DisplayTerritory, ...]:
    rows = []
    for namespace, code in members:
        unit = dataset.resolve(namespace, code, as_of=as_of)
        if unit is None:
            raise ValueError(f'Territory {namespace}:{code} is unavailable on {as_of}.')
        parent = f'{unit.parent_namespace}:{unit.parent_code}' if unit.parent_code is not None else None
        rows.append(DisplayTerritory(f'{namespace}:{code}', unit.name, unit.kind, parent,
                                     len(rows), unit.perimeter_id))
    if not rows or len({row.geo_id for row in rows}) != len(rows):
        raise ValueError('Display territories must be nonempty and unique.')
    return tuple(rows)
