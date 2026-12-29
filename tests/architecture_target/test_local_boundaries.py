"""Positive and adversarial examples for local ownership and qualified graph changes."""
import pytest

from scripts.architecture_graph import cycle_changes
from scripts.qualification_wave_ii import inspect_source


def _inspect(tmp_path, sources, *, baseline=None):
    root = tmp_path / 'src/stratbox'
    for name in ('actions', 'core', 'domains', 'forecasting', 'sdk', 'shared'):
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / '__init__.py').write_text('', encoding='utf-8')
    for name, body in sources.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding='utf-8')
    return inspect_source(tmp_path, baseline=baseline)


def _issues(report, key):
    return [row for row in report['violations'] if row['reason'].startswith(key + ' ')]


@pytest.mark.parametrize('rule,path,good,bad', [
    ('A01', 'sdk/space/planning/review.py',
     'def plan(provider): return provider.requirements()',
     'def plan():\n    from ...analytical.regional import requirements'),
    ('A02', 'sdk/analytical/forms/banking.py',
     'from ..._contracts import Reader',
     'def run():\n    from ...space import DataSpace'),
    ('A03', 'sdk/analytical/history/snapshot.py',
     'report = {"index_error": None}',
     'def update(space):\n    space._index_pool["index_error", url] = err'),
    ('A03', 'sdk/space/planning/review.py',
     'def lookup(pool): return pool.lookup(url)',
     'def put(pool):\n    key = ("index_error", url)'),
    ('A04', 'domains/russia/cbr/methods/tables/parse.py',
     'from stratbox.domains.russia.cbr.common import source',
     'def parse():\n    from stratbox.actions.catalog.assembly import catalog_snapshot'),
    ('A04', 'domains/russia/cbr/calculations/sors/inputs/common.py',
     'from .bindings import bind',
     'def select():\n    from ....domain import DOMAIN'),
    ('A04', 'actions/products/regional_mart/periods/finance.py',
     'from stratbox.domains.russia.cbr.common import convert as _convert',
     'from stratbox.domains.russia.cbr.common import _convert as public'),
    ('A04', 'domains/russia/cbr/methods/interpretation/panel.py',
     'rule = MethodRef("stratbox.domains.russia.cbr.common:rule")',
     'rule = MethodRef("stratbox.actions.products.regional_mart.periods.finance:rule")'),
    ('A05', 'actions/model/values.py',
     'from .references import CanonicalValueRef',
     'def value():\n    from ..plan.models import ValueRef'),
    ('A05', 'actions/preparation/select.py',
     'from ..model.graph import Call',
     'from importlib import import_module as load\ndef lower():\n    load("stratbox.core.execution.service")'),
    ('A05', 'core/execution/activity.py',
     'phases = {"decode": "bytes"}',
     'phases = {"strict_variables": "quantities"}'),
    ('A06', 'core/storage/evidence/acceptance_reads.py',
     'def read(snapshot): return snapshot.accepted()',
     'from sqlite3 import connect as open_db\ndef read():\n    open_db("data")'),
    ('A06', 'core/observability/facts.py',
     'def publish(facts): facts.append(event)',
     'from queue import Queue as Q\nwork = Q()'),
    ('A06', 'sdk/analytical/execution/tasks.py',
     'def start(service): return service.submit()',
     'import concurrent.futures as f\npool = f.ThreadPoolExecutor()'),
    ('A07', 'shared/data/history/membership.py',
     'from ..observation_identity import observation_key',
     'def identify():\n    from ..selection import observation_key'),
])
def test_local_owner_has_positive_and_negative_example(tmp_path, rule, path, good, bad):
    assert not _issues(_inspect(tmp_path, {path: good}), rule)
    findings = _issues(_inspect(tmp_path, {path: bad}), rule)
    assert findings and all(item['path'] == 'src/stratbox/' + path for item in findings)


def test_cache_key_and_physical_connection_stay_in_their_owners(tmp_path):
    report = _inspect(tmp_path, {
        'sdk/space/acquisition/indexes.py': 'cache["index_error", url] = error',
        'core/notifications/snapshot.py': 'import sqlite3\ndb = sqlite3.connect(path)',
    })
    assert not _issues(report, 'A03') and not _issues(report, 'A06')


def test_task_links_are_not_import_execution_and_unknown_targets_need_runtime_evidence(tmp_path):
    report = _inspect(tmp_path, {
        'sdk/analytical/catalog.py': (
            'from importlib import import_module as load\n'
            'TASKS = {"dbf_csv": "stratbox.sdk.analytical.forms.exports"}\n'
            'def resolve_task(key): return load(TASKS[key])\n'),
        'sdk/analytical/forms/__init__.py': 'from .exports import run',
        'sdk/analytical/forms/exports.py': 'def run(): pass',
        'actions/model/rules.py': (
            'from .methods import MethodRef as Ref\n'
            'def choose(locator): return Ref(locator)\n'),
    })
    assert {row['kind'] for row in report['unresolved_loads']} == {'dynamic_expression', 'computed_method'}
    assert any(row['reexport'] and row['target'].endswith('.forms.exports') for row in report['imports'])
    assert any(row['kind'] == 'task_loader' and row['target'].endswith('.forms.exports')
               for row in report['semantic_links'])
    assert not any(row['module'].endswith('.catalog') and row['target'].endswith('.forms.exports')
                   for row in report['imports'])


def test_cycle_changes_track_local_imports_and_loader_edges_not_line_motion(tmp_path):
    source = {'sdk/analytical/catalog.py': 'TASKS = {"kep2": "stratbox.sdk.analytical.kep2"}',
              'sdk/analytical/kep2.py': 'def run(): pass'}
    before = _inspect(tmp_path, source)
    source['sdk/analytical/kep2.py'] = 'def run():\n    from .catalog import resolve_task'
    changed = _inspect(tmp_path, source, baseline=before)
    assert not changed['owner_cycles']
    members = ['stratbox.sdk.analytical.catalog', 'stratbox.sdk.analytical.kep2']
    assert changed['linked_cycles'][0]['modules'] == members
    issues = _issues(changed, 'A07')
    assert {row['kind'] for row in issues} == {'task_loader', 'relative'}
    assert any(row['deferred'] and row['scope'] == 'run' for row in issues)
    source['sdk/analytical/kep2.py'] = '\n' + source['sdk/analytical/kep2.py']
    assert not _issues(_inspect(tmp_path, source, baseline=changed), 'A07')
    with pytest.raises(ValueError, match='A07'):
        cycle_changes([], changed['linked_cycles'], exceptions={tuple(members): {'reason': 'only'}})
    reviewed = {tuple(members): {'reason': 'fixed loader table', 'remove_when': 'route retired'}}
    remaining = cycle_changes([], changed['linked_cycles'], exceptions=reviewed)
    assert [(row['module'], row['target']) for row in remaining] == [tuple(reversed(members))]
