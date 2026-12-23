"""Pure action handlers. Only the SDK may commit a whole approved edition."""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
import logging

from . import national, regional as territory
from .snapshot import horizon, unpack, validate


def _edition(records, identity, books, audit, evidence=None):
    missing = sum(item['missing'] for group in audit['coverage'].values() for item in group.values())
    manifest = [dict((k, v) for k, v in item.items() if k not in ('data', 'descriptor')) for item in records['tables']]
    audit.update(snapshot=identity, through=records['through'][:7], as_of=records['as_of'],
                 records=manifest, missing=missing,
                 workbooks={key: sha256(value).hexdigest() for key, value in books.items()})
    return dict(snapshot=identity, complete=not (missing or audit.get('rejected') or audit.get('unresolved')),
                workbooks=books, audit=json.dumps(audit, ensure_ascii=False, sort_keys=True, default=str).encode(),
                evidence=evidence or {})


def _render(renderer, *args):
    try:
        return renderer(*args)
    except Exception:
        logging.getLogger(__name__).exception('Failed to project records in %s', renderer.__module__)
        raise


def macro(inputs, settings, context):
    records = unpack(inputs['records'])
    identity = validate(records)
    books, audit = _render(national.render, records['tables'], horizon(records), context.checkpoint)
    return dict(macro=_edition(records, identity, books, audit), proof=identity)


def regional(inputs, settings, context):
    records = unpack(inputs['records'])
    identity = validate(records)
    if inputs.get('proof', identity) != identity:
        raise ValueError('The two scenarios refer to different snapshots.')
    books, audit, evidence = _render(territory.render, records['tables'], horizon(records), date.fromisoformat(records['as_of']),
                                              identity, context.checkpoint)
    return dict(regional=_edition(records, identity, books, audit, evidence))
