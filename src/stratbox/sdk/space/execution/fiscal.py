"""Admit already computed fiscal results separately from publisher material."""
from hashlib import sha256

from stratbox.domains.minfin.derived_records import FLOW, combine, decode, encode
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint


def reopen(meta, data):
    if sha256(data).hexdigest() != meta['table_sha256']:
        raise ValueError('records.pin_mismatch')
    return decode(meta['calculation'], meta['target'], data, issue=meta['issue'],
                  basis=meta['derivation_id'],
                  assessment=Assessment(meta['coverage'], tuple(meta['findings'])))


def retain_calculation(space, target, dataset):
    data = encode(target, dataset)
    table = 'period-flows' if target == FLOW else 'fund-residual'
    scope = fingerprint(tuple((r['metric'], r['period'], r['perimeter']) for r in dataset.rows))
    meta = dict(calculation=target, target=dataset.source_id, issue=dataset.issue_id or '',
                schema='minfin.calculated', coverage=dataset.assessment.status,
                findings=tuple(map(str, dataset.assessment.findings)),
                table=table + '-' + scope[:16], derivation_id=dataset.identity,
                table_sha256=sha256(data).hexdigest())
    reopen(meta, data)
    return space.capture(dataset.source_id, meta['issue'], data, filename=table + '.csv',
                         role='records', metadata=meta, basis=dataset.identity)
