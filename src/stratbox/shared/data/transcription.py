"""Bounded text renditions, tied to their source and exact transcription request."""
from __future__ import annotations

from collections.abc import Mapping
from hashlib import sha256
import json
import re

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import canonical_manifest_bytes

SCHEMA = 'anchored-transcription'
MEDIA = 'application/vnd.stratbox.transcription+json'
_LIMIT = 32 * 1024**2
_PROFILE = {'profile', 'provider', 'model', 'minimum_confidence'}
_CLAIM = {'target', 'asset_id', 'issue_id', 'source_sha256', 'source_size', *_PROFILE}


def _require(ok):
    if not ok:
        raise StratboxValueError('statistics.profile_invalid')


def validate_profile(profile):
    _require(isinstance(profile, Mapping) and set(profile) == _PROFILE)
    for name in ('profile', 'provider', 'model'):
        token = profile[name]
        _require(type(token) is str and 0 < len(token) <= 256 and token.strip() == token and token.isprintable())
    _require(type(profile['minimum_confidence']) is int and 0 <= profile['minimum_confidence'] <= 10000)


def request(material, profile):
    """The host explicitly chooses a local provider, model and confidence threshold."""
    validate_profile(profile)
    claim = dict(profile, target=material.source_id, asset_id=material.metadata.get('asset_id'),
                 issue_id=material.metadata.get('issue_id') or '', source_sha256=material.identity.sha256,
                 source_size=material.identity.size)
    validate_claim(claim)
    return claim


def validate_claim(claim):
    _require(isinstance(claim, Mapping) and set(claim) == _CLAIM)
    validate_profile({key: claim[key] for key in _PROFILE})
    for name in ('target', 'asset_id', 'issue_id'):
        token = claim[name]
        _require(type(token) is str and len(token) <= 256 and token.strip() == token
                 and token.isprintable() and (name == 'issue_id' or bool(token)))
    _require(type(claim['source_sha256']) is str and re.fullmatch('[a-f0-9]{64}', claim['source_sha256']))
    _require(type(claim['source_size']) is int and 0 < claim['source_size'] <= 128 * 1024**2)


def _check(response, claim):
    """Anchors are non-overlapping byte ranges, in source order. Confidence is in basis points."""
    validate_claim(claim)
    _require(isinstance(response, Mapping) and set(response) == {'claim', 'blocks'})
    if response['claim'] != claim:
        raise StratboxValueError('source.context_conflict')
    blocks = response['blocks']
    _require(isinstance(blocks, (list, tuple)) and 0 < len(blocks) <= 100000)
    end = size = 0
    low = []
    for index, block in enumerate(blocks):
        _require(isinstance(block, Mapping) and set(block) == {'start', 'stop', 'text', 'confidence'})
        left, right, score = block['start'], block['stop'], block['confidence']
        _require(all(type(i) is int for i in (left, right, score)) and end <= left < right <= claim['source_size']
                 and 0 <= score <= 10000)
        body = block['text']
        _require(type(body) is str and 0 < len(body) <= 1024**2 and body.strip() and '\x00' not in body)
        end = right
        size += len(body.encode('utf-8'))
        _require(size <= _LIMIT)
        if score < claim['minimum_confidence']:
            low.append(index)
    return tuple(low)


def encode(response, claim):
    """Return a reviewable transcription. A provider cannot sign its own review."""
    low = _check(response, claim)
    data = canonical_manifest_bytes(dict(schema=SCHEMA, **response))
    _require(len(data) <= _LIMIT)
    material = Material(data, MEDIA, claim['target'], 'utf-8',
                        {'issue_id': claim['issue_id'], 'asset_id': claim['asset_id']})
    return {'publication': material, 'evidence': {**claim, 'sha256': material.identity.sha256,
            'review': 'pending', 'below_threshold': low, 'blocks': len(response['blocks'])}}


def open_rendition(publication, claim, review=None):
    """Verify a detached or managed rendition. Never require a generation provider here."""
    validate_claim(claim)
    _require(isinstance(publication, Material) and publication.media_type == MEDIA
             and len(publication.data) <= _LIMIT and publication.source_id == claim['target'])
    try:
        doc = json.loads(publication.data.decode('utf-8'))
        _require(isinstance(doc, dict) and doc.pop('schema', '') == SCHEMA)
        result = encode(doc, claim)
    except (UnicodeError, RecursionError, ValueError, TypeError) as error:
        raise StratboxValueError('statistics.profile_invalid') from error
    if result['publication'].data != publication.data:
        raise StratboxValueError('source.context_conflict')
    if review is not None:
        _require(isinstance(review, Mapping) and set(review) == {'sha256', 'reviewer', 'decision'}
                 and review['decision'] in ('accepted', 'rejected')
                 and type(review['reviewer']) is str and 0 < len(review['reviewer'].strip()) <= 256)
        if review['sha256'] != sha256(publication.data).hexdigest():
            raise StratboxValueError('source.context_conflict')
        result['evidence'].update(review=review['decision'], reviewer=review['reviewer'])
    return result
