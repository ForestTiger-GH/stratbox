"""Admit already computed fiscal results separately from publisher material."""
from hashlib import sha256

from stratbox.domains.russia.minfin.derived_records import TABLES, combine, decode, encode, operands
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint


def reopen(meta, data):
    if sha256(data).hexdigest() != meta['table_sha256']:
        raise ValueError('records.pin_mismatch')
    return decode(meta['calculation'], meta['target'], data, issue=meta['issue'],
                  basis=meta['derivation_id'], parents=meta['operand_ids'],
                  assessment=Assessment(meta['coverage'], tuple(meta['findings'])))


def retain_calculation(space, target, dataset):
    data = encode(target, dataset)
    table = TABLES[target]
    scope = fingerprint(tuple((r['metric'], r['period'], r['perimeter'], r.get('denominator_metric'),
                                 tuple(o['metric'] for o in r['derivation_basis']['operands'])) for r in dataset.rows))
    meta = dict(calculation=target, target=dataset.source_id, issue=dataset.issue_id or '',
                schema='minfin.calculated', coverage=dataset.assessment.status,
                findings=tuple(map(str, dataset.assessment.findings)),
                table=table + '-' + scope[:16], derivation_id=dataset.identity,
                operand_ids=tuple(item for item in dataset.lineage if isinstance(item, str)),
                table_sha256=sha256(data).hexdigest())
    reopen(meta, data)
    return space.capture(dataset.source_id, meta['issue'], data, filename=table + '.csv',
                         role='records', metadata=meta, basis=dataset.identity)
