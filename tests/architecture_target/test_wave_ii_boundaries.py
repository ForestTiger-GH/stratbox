"""Functional boundaries include indirect imports and lexical context aliases."""
import ast
from pathlib import Path

from scripts.qualification_wave_ii import boundary_reason, inspect_source, strongly_connected


def fixture(tmp_path, files):
    root = tmp_path / 'src' / 'stratbox'
    for owner in ('actions', 'core', 'domains', 'forecasting', 'shared', 'sdk'):
        path = root / owner / '__init__.py'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('')
    for name, source in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
    return inspect_source(tmp_path)


def test_relative_local_and_aliased_dynamic_imports_cannot_bypass_owner_boundaries(tmp_path):
    report = fixture(tmp_path, {
        'core/materials/__init__.py': '',
        'core/commands/__init__.py': '',
        'core/commands/decoding.py': 'def decode(): pass\n',
        'core/materials/access.py': '''
from importlib import import_module as load
def open_material():
    from ..commands.decoding import decode
    load('..commands.decoding', __package__)
    return load('stratbox.core.commands.decoding')
''',
    })
    rejected = [row for row in report['violations'] if row['reason'] == 'functional owner imports a command adapter']
    assert {row['kind'] for row in rejected} == {'relative', 'dynamic_literal'}
    assert all(row['scope'] == 'open_material' for row in rejected)


def test_broad_context_access_is_rejected_through_name_aliases_and_getattr(tmp_path):
    report = fixture(tmp_path, {'core/commands/run.py': '''
def invoke(context):
    c = context
    state = c.service._accepted
    return getattr(c, 'run'), context.run_id, context.task_id
'''})
    rejected = [row for row in report['violations'] if 'execution context' in row['reason']]
    assert {row['attribute'] for row in rejected} == {'service', 'run'}
    assert not any(row.get('attribute') in {'run_id', 'task_id'} for row in rejected)


def test_context_class_cannot_hide_full_service_behind_private_field(tmp_path):
    report = fixture(tmp_path, {'core/execution/context.py': '''
class CommandContext:
    def __init__(self, service):
        self._service = service
'''})
    assert any(row['reason'] == 'CommandContext retains broad execution state' for row in report['violations'])


def test_annotated_context_aliases_and_dictionary_access_are_rejected(tmp_path):
    report = fixture(tmp_path, {'domains/sample/methods.py': '''
def invoke(capabilities: CommandContext):
    alias: object = capabilities
    return vars(alias)['service'], alias.__dict__, capabilities.task
'''})
    rejected = [row for row in report['violations'] if 'execution context' in row['reason']]
    assert {row['attribute'] for row in rejected} == {'__dict__', 'task'}
    assert any(row.get('kind') == 'vars' for row in rejected)


def test_dataclass_state_fields_remain_in_the_owner_inventory(tmp_path):
    report = fixture(tmp_path, {'core/execution/state/run.py': '''
class Run:
    status: str = 'pending'
    tasks: dict
    def __init__(self):
        self.condition = object()
'''})
    state = next(row for row in report['symbols'] if row['locator'].endswith(':Run'))
    assert state['assigned_fields'] == ['condition']
    assert state['declared_fields'] == [
        {'name': 'status', 'annotation': 'str', 'default': "'pending'"},
        {'name': 'tasks', 'annotation': 'dict', 'default': None},
    ]


def test_execution_state_import_boundary_rejects_retired_owner_and_implementations(tmp_path):
    report = fixture(tmp_path, {
        'core/execution/coordinator/engine.py': 'from . import state\n',
        'core/execution/state/run.py': '''
from ..graph.engine import GraphEngine
from ...observability.facts import FactPublisher
from ..contracts import CommandCompletion
from .task import TaskState
''',
    })
    violations = {(row.get('target'), row['reason']) for row in report['violations']}
    assert ('stratbox.core.execution.coordinator.state', 'retired implementation owner') in violations
    assert {target for target, reason in violations if reason == 'execution state imports a technical implementation'} == {
        'stratbox.core.execution.graph.engine', 'stratbox.core.observability.facts',
    }


def test_execution_state_owner_writes_remain_exclusive(tmp_path):
    report = fixture(tmp_path, {
        'core/execution/state/run.py': '''
def apply(run, task, future):
    run._tasks['key'] = task
    task._future = future
    task._terminal_cancel_requested = True
''',
        'core/execution/graph/engine.py': '''
def publish(run, task, generation, future):
    run.binding = object()
    run._tasks['key'] = task
    run.tasks.update({'key': task})
    del run.tasks['key']
    run.tasks['key'].state = 'failed'
    setattr(task, '_wait_ticket', 1)
    task._future = future
    task.future = future
    setattr(task, '_future', future)
    task._terminal_cancel_requested = True
    run.cancel.set()
    task.runtime.expansion.update({'ordinal': 1})
    generation.state = 'cancelled'
    generation.future = future
''',
    })
    mutations = [row for row in report['violations'] if row['reason'] == 'direct mutation of execution state']
    assert {row['module'] for row in mutations} == {'stratbox.core.execution.graph.engine'}
    assert {row['expression'] for row in mutations} == {
        'run.binding', "run._tasks['key']", "run.tasks.update({'key': task})", "run.tasks['key']",
        "run.tasks['key'].state", "setattr(task, '_wait_ticket', 1)", 'task._future', 'task.future',
        "setattr(task, '_future', future)", 'task._terminal_cancel_requested', 'run.cancel.set()',
    }


def test_physical_work_imports_follow_the_owner_boundary(tmp_path):
    report = fixture(tmp_path, {
        'core/execution/coordinator/engine.py': 'from ..work.owner import WorkOwner\n',
        'core/execution/work/owner.py': '''
from ..coordinator.engine import Coordinator
from ..acceptance.engine import Acceptance
from ..scheduling import Scheduling
from ..values.owned import OwnedValues
from ...runtime.activation import RuntimeActivation
from ...runtime.capabilities import ProviderSelectionPort
''',
        'core/execution/values/owned.py': 'from ..work.basis import WorkBasis\n',
        'core/execution/values/work_basis.py': '',
    })
    violations = {(row.get('target'), row['reason']) for row in report['violations']}
    assert {target for target, reason in violations if reason == 'physical work imports logical execution orchestration'} == {
        'stratbox.core.execution.coordinator.engine', 'stratbox.core.execution.acceptance.engine',
    }
    assert ('stratbox.core.runtime.activation', 'physical work imports a runtime implementation') in violations
    assert ('stratbox.core.execution.work.basis', 'execution values import physical work') in violations
    assert ('stratbox.core.execution.values.work_basis', 'retired module still present') in {
        (row['path'], row['reason']) for row in report['violations']
    }
    assert not {target for target, _ in violations} & {
        'stratbox.core.execution.work.owner', 'stratbox.core.execution.scheduling',
        'stratbox.core.execution.values.owned', 'stratbox.core.runtime.capabilities',
    }


def test_backend_imports_follow_the_call_contract_and_service_composition(tmp_path):
    report = fixture(tmp_path, {
        'core/execution/service.py': 'from .runner.backends.local import LocalPythonBackend\n',
        'core/execution/scheduling.py': '''
from concurrent.futures import ThreadPoolExecutor
pool = ThreadPoolExecutor(1)
''',
        'core/execution/runner/methods.py': '',
        'core/execution/runner/backends/__init__.py': '',
        'core/execution/runner/invocation.py': '''
from .backend import ExecutionBackend
from .backends import local
''',
        'core/execution/runner/backend.py': '''
from typing import Protocol
from ..context import CommandContext
from .methods import PythonMethod
from ..admission import Admission
''',
        'core/execution/runner/backends/local.py': '''
from collections.abc import Mapping
from ...context import CommandContext
from ..methods import PythonMethod
from ...acceptance.engine import Acceptance
''',
        'core/execution/work/owner.py': 'from ..runner.methods import bind_for_reuse\n',
        'core/execution/values/identity.py': 'from ..runner.methods import bind_method\n',
    })
    execution = 'stratbox.core.execution.'
    observed = {
        (row.get('module'), row.get('target'), row.get('kind'), row['reason'])
        for row in report['violations']
    }
    composition = 'concrete execution backend imported outside execution service composition'
    narrow_contract = 'execution backend imports outside its call contract'
    runner_consumer = 'physical work or execution values import the runner'
    assert observed == {
        (execution + 'runner.invocation', execution + 'runner.backends', 'relative', composition),
        (execution + 'runner.invocation', execution + 'runner.backends.local', 'relative', composition),
        (execution + 'runner.backend', execution + 'admission', 'relative', narrow_contract),
        (execution + 'runner.backends.local', execution + 'acceptance.engine', 'relative', narrow_contract),
        (execution + 'work.owner', execution + 'runner.methods', 'relative', runner_consumer),
        (execution + 'values.identity', execution + 'runner.methods', 'relative', runner_consumer),
    }


def test_physical_execution_types_stay_private_to_core_execution():
    from stratbox import sdk
    from stratbox.core import execution

    internal = {
        'ExecutionBackend', 'LocalPythonBackend', 'BoundMethod', 'MethodBindingFailure',
        'MethodBinding', 'MethodBasis', 'PythonMethod', 'bind_method', 'bind_for_reuse',
    }
    assert internal.isdisjoint(sdk.__all__)
    assert internal.isdisjoint(execution.__all__)


def test_slot_and_lazy_module_string_cannot_reintroduce_retired_state(tmp_path):
    report = fixture(tmp_path, {
        'core/execution/context.py': "class CommandContext:\n    __slots__ = ('service',)\n",
        'core/runtime/__init__.py': "MODULES = {'values': 'stratbox.core.execution.owned_values'}\n",
    })
    reasons = {row['reason'] for row in report['violations']}
    assert 'CommandContext retains broad execution state' in reasons
    assert 'retired executable locator' in reasons


def test_action_ids_are_allowed_as_fact_data_but_not_executor_dispatch(tmp_path):
    report = fixture(tmp_path, {'core/execution/runner.py': '''
def run(command, journal):
    journal.append({'source': 'command.material.fetch'})
    if command.id == 'command.material.fetch':
        return 1
    return 2
'''})
    assert report['action_dispatch']
    assert all(row['action_ids'] == ['command.material.fetch'] for row in report['action_dispatch'])
    assert not any('journal.append' in row['expression'] for row in report['action_dispatch'])


def test_thread_pool_import_alias_is_counted_and_functional_owner_pool_rejected(tmp_path):
    report = fixture(tmp_path, {'core/publication/artifacts.py': '''
from concurrent.futures import ThreadPoolExecutor as Pool
pool = Pool(2)
'''})
    assert len(report['executor_sites']) == 1
    assert report['executor_sites'][0]['kind'] == 'ThreadPoolExecutor'
    assert any(row['reason'] == 'exactly one execution worker pool is required' for row in report['violations'])


def test_single_execution_worker_pool_belongs_to_scheduling(tmp_path):
    report = fixture(tmp_path, {'core/execution/runner/backends/local.py': '''
from concurrent.futures import ThreadPoolExecutor
pool = ThreadPoolExecutor(1)
'''})
    assert [row['module'] for row in report['executor_sites']] == ['stratbox.core.execution.runner.backends.local']
    assert any(row['reason'] == 'exactly one execution worker pool is required' for row in report['violations'])


def test_only_real_module_cycles_are_reported():
    assert strongly_connected({'a': {'b'}, 'b': {'c'}, 'c': {'a'}, 'd': {'a'}}) == [['a', 'b', 'c']]
    assert strongly_connected({'a.read': {'b.read'}, 'b.write': {'a.write'}}) == []


def test_runtime_composition_exceptions_do_not_admit_other_execution_internals():
    assert boundary_reason('stratbox.core.runtime.profiles.local', 'stratbox.core.execution.service') is None
    assert boundary_reason('stratbox.sdk.client', 'stratbox.core.execution.service') is None
    assert boundary_reason('stratbox.core.runtime.maintenance', 'stratbox.core.execution.admission.binding') is None
    assert boundary_reason('stratbox.core.runtime.providers', 'stratbox.core.execution.service')
    assert boundary_reason('stratbox.core.runtime.profiles.local', 'stratbox.core.execution.coordinator.engine')
    assert boundary_reason('stratbox.shared.data.sample', 'stratbox.core.execution.context')


def test_runtime_activation_composition_has_explicit_import_boundaries(tmp_path):
    report = fixture(tmp_path, {
        'core/execution/service.py': 'class ExecutionService: pass\n',
        'core/runtime/activation.py': 'from . import discovery\n',
        'core/runtime/discovery.py': '',
        'core/runtime/providers.py': '',
        'sdk/caller.py': '''
def bypass_sdk():
    from ..core.execution import ExecutionService as Service
    return Service()
''',
        'core/execution/admission/owner.py': '''
from importlib import import_module as load
from stratbox.core.network.transport import RequestsTransport
def choose_role():
    from ...runtime.providers import local_providers
    return load('...runtime.discovery', __package__)
''',
        'sdk/readiness.py': '''
def preflight(box):
    from stratbox.core.runtime.activation import RuntimeActivation
    return box.session
''',
    })
    runtime_violations = {(row['reason'], row.get('kind'), row.get('target', row.get('expression')))
        for row in report['violations'] if row['path'].endswith(('caller.py', 'owner.py', 'readiness.py'))}
    assert runtime_violations == {
        ('execution service imported outside a composition root', 'relative', 'stratbox.core.execution.ExecutionService'),
        ('provider discovery imported outside runtime activation', 'dynamic_literal', 'stratbox.core.runtime.discovery'),
        ('admission imports a provider implementation', 'from', 'stratbox.core.network.transport'),
        ('admission imports a provider implementation', 'relative', 'stratbox.core.runtime.providers'),
        ('preflight imports active runtime', 'from', 'stratbox.core.runtime.activation'),
        ('preflight opens an execution session', None, 'box.session'),
    }
    assert not any(row.get('module') == 'stratbox.core.runtime.activation' for row in report['violations'])


def test_input_reliance_admission_owns_the_logical_check():
    execution = 'stratbox.core.execution.'
    admission = execution + 'admission.reliance'
    for owner in ('runner.invocation', 'acceptance.engine', 'coordinator.engine'):
        assert boundary_reason(admission, execution + owner)
        assert boundary_reason(execution + owner, admission) is None
    for owner in ('work.owner', 'runner.backend', 'runner.backends.local'):
        assert boundary_reason(execution + owner, admission)
    assert boundary_reason(admission, 'stratbox.core.storage.evidence.sqlite')
    assert boundary_reason(admission, 'stratbox.shared.data.lifecycle') is None


def test_catalog_verification_depends_on_plan_structure():
    plan = 'stratbox.actions.plan.models'
    verification = 'stratbox.actions.preparation.verification'
    assert boundary_reason(plan, verification) == 'sealed plan imports action preparation'
    assert boundary_reason(verification, plan) is None


def test_evidence_sqlite_is_private_and_storage_has_no_observability_imports(tmp_path):
    report = fixture(tmp_path, {
        'core/storage/evidence/sqlite.py': 'class SQLiteStateEvidence: pass\n',
        'core/storage/evidence/store.py': 'from .sqlite import SQLiteStateEvidence\n',
        'core/storage/evidence/recovery.py': 'from . import sqlite\n',
        'core/storage/evidence/read.py': '''
def load():
    from ...observability import journal
''',
        'core/storage/source_state/capacity.py': '''
from ...observability import journal
''',
        'core/notifications/sample.py': '''
from ..storage.evidence.store import SQLiteStateEvidence as Implementation
''',
        'sdk/state.py': '''
from importlib import import_module as load
def backend():
    from ..core.storage.evidence import sqlite as owner
    return load('stratbox.core.storage.evidence.sqlite')
''',
    })
    violations = [row for row in report['violations'] if row.get('target')]
    assert {
        (row['module'], row['kind'], row['reason'])
        for row in violations
    } == {
        ('stratbox.core.storage.evidence.read', 'relative', 'canonical evidence imports observability'),
        ('stratbox.core.storage.source_state.capacity', 'relative', 'source state imports observability'),
        ('stratbox.core.notifications.sample', 'relative', 'SQLite evidence backend imported outside storage composition'),
        ('stratbox.sdk.state', 'relative', 'SQLite evidence backend imported outside storage composition'),
        ('stratbox.sdk.state', 'dynamic_literal', 'SQLite evidence backend imported outside storage composition'),
    }


def test_old_journal_symbols_and_modules_are_rejected_after_renaming(tmp_path):
    report = fixture(tmp_path, {
        'core/observability/journal/__init__.py': "__all__ = ['MemoryJournal']\n",
        'core/runtime/providers.py': '''
def old():
    from ..observability.journal import SQLiteJournal as Provider
    from ..observability.journal import stream as legacy
    return Provider(), legacy.MemoryJournal()
''',
    })
    symbols = [row for row in report['violations'] if row['reason'] == 'retired mixed journal symbol']
    assert {row['detail'] for row in symbols} == {'SQLiteJournal', 'MemoryJournal'}
    assert any(row.get('target') == 'stratbox.core.observability.journal.stream'
        and row['reason'] == 'retired implementation owner' for row in report['violations'])


def test_plan_comparison_keeps_logical_policy_and_method_authority_changes_visible():
    from scripts.compare_prepared_plans import differences, normalized
    before = {'type': 'BoundCommand', 'logical_output': {'kind': 'preserve'}, 'qualified_method': False}
    after = {'type': 'BoundCommand', 'logical_output': {'kind': 'acquisition'}, 'qualified_method': True}
    delta = differences(normalized(before, compact=True), normalized(after, compact=True))
    assert {item['path'] for item in delta} == {'/logical_output/kind', '/qualified_method'}


def test_functional_core_has_no_forbidden_implementation_boundaries(record_property):
    repository = Path(__file__).resolve().parents[2]
    report = inspect_source(repository)
    record_property('dependency_counts', report['counts'])
    record_property('import_cycles', [group['modules'] for group in report['owner_cycles']])
    assert report['violations'] == []
    acceptance = 'stratbox.core.storage.evidence.acceptance'
    assert acceptance in report['modules']
    assert not any(row['module'] == acceptance and row['target'].startswith('stratbox.core.observability')
        for row in report['imports'])

    publisher = repository / 'src/stratbox/core/observability/facts.py'
    acceptance_ports = {'commit_acceptance', 'resolve_commit'}
    tree = ast.parse(publisher.read_text(encoding='utf-8'))
    assert not any(isinstance(node, ast.FunctionDef) and node.name in acceptance_ports
        or isinstance(node, ast.Attribute) and node.attr in acceptance_ports for node in ast.walk(tree))
