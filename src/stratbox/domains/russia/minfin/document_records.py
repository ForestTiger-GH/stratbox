"""Only the anchored grid is reusable. The remainder of the report stays unassessed."""
from dataclasses import replace
from types import SimpleNamespace

from stratbox.domains.russia.minfin.common.publications import FUND_ASSETS
from stratbox.domains.russia.minfin.methods.alignment.documents import align as _align
from stratbox.domains.russia.minfin.records import _stamp

COMPACT = 'statement'
_ASSETS = {a.source_id: a for a in FUND_ASSETS if a.format in ('doc', 'docx')}


def table_roles(target):
    return (_ASSETS[target].asset_id,)


def default_issue(target):
    return 'rolling'


def check_issue(target, issue):
    if issue != 'rolling' and issue != _ASSETS[target].document_id:
        _stamp(issue)


def candidate(target, day):
    return None


def codes(target):
    return {}


def synonym(key):
    return None


def select(dataset, metrics=(), periods=(), regions=()):
    wanted, dates = set(metrics), set(periods)
    result = tuple(row for row in dataset.rows if (not wanted or row['metric'] in wanted)
                   and (not dates or row['period'] in dates))
    if (regions or not result or dates - {r['period'] for r in result}
            or wanted - {r['metric'] for r in result}):
        raise ValueError('records.unknown_statement_field')
    if len(result) == len(dataset.rows):
        return dataset
    return replace(dataset, rows=result, validation_certificates=(), history_membership=None,
                   semantics={**dataset.semantics, 'filtered': True})


def align(dataset):
    from stratbox.domains.russia.minfin.domain import DOMAIN
    settings = DOMAIN.series[dataset.source_id].commands['command.observations.align'].settings
    return _align({'dataset': dataset}, settings, SimpleNamespace(
        parameters={}, checkpoint=lambda: None))['dataset']
