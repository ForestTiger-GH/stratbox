"""Pure action handlers. Only the SDK may commit a whole approved edition."""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
import logging

from . import country, national, regional as territory
from .snapshot import TARGET, fiscal, horizon, unpack, validate


def _edition(records, identity, books, audit, evidence=None):
    if evidence is not None:
        audit['evidence_sha256'] = country.ledger_digests(evidence)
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


def _country(inputs, records, identity, checkpoint):
    tables, through = records['tables'], horizon(records)
    as_of = date.fromisoformat(records['as_of'])
    ports = {'regional_snapshot', 'regional_audit', 'regional_evidence'}
    if ports.intersection(inputs):
        if not ports.issubset(inputs) or inputs['regional_snapshot'] != identity:
            raise ValueError('Missing or mismatched regional inputs.')
        audit = json.loads(inputs['regional_audit'])
        evidence = inputs['regional_evidence']
        if (audit['snapshot'] != identity or audit['as_of'] != str(as_of)
                or audit['through'] != records['through'][:7]
                or audit['evidence_sha256'] != country.ledger_digests(evidence)):
            raise ValueError('The country evidence differs from the selected snapshot.')
    elif any(t['target'] != TARGET and t['target'] not in fiscal.TARGETS for t in tables):
        _, audit, evidence = territory.render(tables, through, as_of, identity, checkpoint, include_books=False)
    else:
        return None
    if audit['rejected']:
        raise ValueError('Rejected regional input in national projection.')
    return country.project(tables, through, as_of, audit, evidence, checkpoint)


def macro(inputs, settings, context):
    records = unpack(inputs['records'])
    identity = validate(records)
    selected = _country(inputs, records, identity, context.checkpoint)
    books, audit = _render(national.render, records['tables'], horizon(records), context.checkpoint, selected)
    return dict(macro=_edition(records, identity, books, audit))


def regional(inputs, settings, context):
    records = unpack(inputs['records'])
    identity = validate(records)
    if inputs.get('proof', identity) != identity:
        raise ValueError('The two scenarios refer to different snapshots.')
    books, audit, evidence = _render(territory.render, records['tables'], horizon(records), date.fromisoformat(records['as_of']),
                                              identity, context.checkpoint)
    return dict(regional=_edition(records, identity, books, audit, evidence))
