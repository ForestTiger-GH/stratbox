"""Pin immutable input inventories before opening their assets."""

from dataclasses import dataclass
from datetime import date
import json

from stratbox.shared.data.prepared_inputs.layout import DataLayout, identifier
from stratbox.shared.identity import ByteIdentity


def read_document(data: bytes) -> dict:
    def unique(pairs):
        document = dict(pairs)
        if len(document) != len(pairs):
            raise ValueError('Duplicate field in prepared-input metadata.')
        return document

    value = json.loads(data, object_pairs_hook=unique)
    if not isinstance(value, dict):
        raise ValueError('Prepared-input metadata requires an object.')
    return value


@dataclass(frozen=True, slots=True)
class AssetManifest:
    asset_id: str
    series_id: str
    issue_id: str
    revision: str
    representation: str
    relative_path: str
    identity: ByteIdentity
    format: str
    schema_id: str
    source_date: date
    date_basis: str
    source: str
    perimeter_id: str
    completeness: str
    selected: bool

    @classmethod
    def from_document(cls, document):
        fields = dict(document)
        fields['identity'] = ByteIdentity(fields.pop('sha256'), fields.pop('size'))
        token = fields['source_date']
        fields['source_date'] = date.fromisoformat(token)
        if fields['source_date'].isoformat() != token:
            raise ValueError('Asset source date must use YYYY-MM-DD.')
        return cls(**fields)

    def __post_init__(self):
        for value in (self.asset_id, self.series_id, self.issue_id, self.revision,
                      self.format, self.schema_id, self.perimeter_id):
            identifier(value)
        DataLayout.asset_path(self.representation, self.relative_path)
        if (type(self.selected) is not bool or not isinstance(self.source, str)
                or not self.source.strip() or len(self.source) > 512
                or self.completeness not in {'complete', 'partial', 'unknown'}
                or self.date_basis not in {'month_end', 'next_month_start', 'same_month_tenth', 'snapshot'}):
            raise ValueError('Invalid asset metadata.')


@dataclass(frozen=True, slots=True)
class InputSnapshot:
    snapshot_id: str
    identity: ByteIdentity
    assets: tuple[AssetManifest, ...]

    @classmethod
    def from_bytes(cls, data: bytes, *, snapshot_id: str, expected: ByteIdentity | None = None):
        identity = ByteIdentity.of(data)
        if expected is not None and identity != expected:
            raise ValueError('Selected snapshot bytes differ from the current pointer.')
        doc = read_document(data)
        records = doc.get('assets')
        if (doc.get('status') != 'completed' or type(doc.get('schema_version')) is not int
                or doc['schema_version'] != 1 or type(doc.get('layout_version')) is not int
                or doc['layout_version'] != DataLayout.version or doc.get('snapshot_id') != identifier(snapshot_id)
                or not isinstance(records, list) or not 1 <= len(records) <= 10000):
            raise ValueError('Snapshot is incomplete or has an unsupported identity or format.')
        assets = tuple(AssetManifest.from_document(value) for value in records)
        cls._require_unique((asset.asset_id for asset in assets), 'asset ID')
        cls._require_unique((asset.relative_path for asset in assets), 'asset path')
        cls._require_unique(((asset.series_id, asset.issue_id, asset.representation)
                             for asset in assets if asset.selected), 'selected issue representation')
        if not any(asset.selected for asset in assets):
            raise ValueError('Snapshot contains no selected assets.')
        return cls(snapshot_id, identity, assets)

    @staticmethod
    def _require_unique(values, field):
        seen = set()
        for value in values:
            if value in seen:
                raise ValueError(f'Conflicting {field}: {value!r}.')
            seen.add(value)
