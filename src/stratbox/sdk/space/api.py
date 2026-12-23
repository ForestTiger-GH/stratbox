"""Bound facade for managed publication and analytical jobs."""
from __future__ import annotations
from sqlite3 import ProgrammingError
from stat import S_ISREG
from threading import Thread

from stratbox.shared.errors import StratboxError
from stratbox.sdk._requests import logical
from stratbox.sdk.space.session import SpaceSession, new_progress
from stratbox.sdk.space.execution.dispatch import ManagedExecution
from stratbox.sdk.space.access import SpaceAccess
from stratbox.sdk.space.intake.imports import SpaceImports
from stratbox.sdk.space.planning.requirements import _ACQUIRE, _REFRESH, freeze, normalize_series
from stratbox.sdk.space.contracts import SpacePlan, SpaceResult
from stratbox.sdk.space.planning.goals import (GOAL_TASKS, FIXED_TASKS, EXPLICIT, OPERATIONS, DENSITY, TABLE_ID, normalize_goals,
    normalize_operation, plan_digest)
from stratbox.sdk.space.results.lineage import _validate_keys
from stratbox.sdk.space.results.receipts import reopen


_PATHS = {'source', 'location', 'locator', 'index', 'input_dir', 'original_inputs', 'data_root',
          'source_inputs', 'file_locations', 'originals_dir', 'output_root', 'member_destination',
          'destination', 'named_destination', 'product_destination', 'space_form_files', 'space_form_conflicts'}


def _receipt_order(store, task):
    """Sort local receipts without following links or creating a task directory."""
    _validate_keys(task, 'history')
    prefix = f'.stratbox/runs/{task}'
    folder = store.checked(prefix)
    if not folder.exists():
        return ()
    entries = []
    for child in folder.iterdir():
        try:
            _validate_keys(task, child.name)
            info = store.checked(f'{prefix}/{child.name}/manifest.json').lstat()
            if S_ISREG(info.st_mode):
                entries.append((info.st_mtime_ns, child.name))
        except (OSError, ValueError, StratboxError):
            continue
    return sorted(entries, reverse=True)


class DataSpace(SpaceSession, SpaceAccess, SpaceImports, ManagedExecution):
    """Own a single writer lease. All children share its routing and network policy."""

    @classmethod
    def open(cls, root, *, create=True, mode='update', network='cbr', providers=None,
             provider_policy=None, provider_discovery=None, parallelism=None, settings=None, limits=None, snapshot=None,
             original_naming='original', original_prefix=None, extracted_naming='original', reuse='missing'):
        return cls(root, create=create, mode=mode, network=network, providers=providers,
                   provider_policy=provider_policy, provider_discovery=provider_discovery,
                   parallelism=parallelism, settings=settings, limits=limits, snapshot=snapshot,
                   original_naming=original_naming, original_prefix=original_prefix, extracted_naming=extracted_naming, reuse=reuse)

    @classmethod
    def initialize(cls, root, *, template='restricted-statistics', **options):
        if template != 'restricted-statistics':
            raise ValueError('Unknown initialization template.')
        with cls.open(root, create=True, **options) as space:
            return space.root

    @property
    def universe(self):
        from stratbox.sdk.space.universe import Universe
        self._check()
        return Universe(self.root, self.store, box=self.box)

    def import_population_records(self, directory):
        """Admit ordinary population CSVs without an original workbook."""
        from stratbox.sdk.space.population import import_records
        self._check()
        with self._gate:
            return import_records(self, directory)

    def plan_population_import(self, directory):
        """Return two independently reconcilable plans and every ignored or unrecognized file."""
        from stratbox.sdk.space.population import import_plans
        with self._gate:
            self._check()
            return import_plans(self, directory)

    def select_population(self, issues=None, **options):
        """Resolve whole paired releases, optionally limited by receipt or publication time."""
        from stratbox.sdk.space.population import select_population
        with self._gate:
            self._check()
            return select_population(self, issues, **options)

    def pin_population(self, issues=None, **options):
        with self._gate:
            choices = self.select_population(issues, **options)
            if not choices:
                raise ValueError("population.empty_selection")
            return self.store.snapshot([ref for item in choices for ref in item.records_refs],
                metadata={"selection": "population", "decisions": [item.evidence() for item in choices]})

    def preview_regional_archive(self, folder, *, profile='ru-macro'):
        """Check candidate regional CSVs without changing the workspace."""
        from stratbox.sdk.analytical.regional.archive import import_archive
        with self._gate:
            return import_archive(self, folder, profile=profile, preview=True)

    def import_regional_archive(self, folder, *, profile='ru-macro'):
        """Validate dated regional CSVs and retain them as records for offline builds."""
        from stratbox.sdk.analytical.regional.archive import import_archive
        with self._gate:
            return import_archive(self, folder, profile=profile)

    @staticmethod
    def describe_batch():
        """Describe the managed batch contract independently of the Actions catalog."""
        from stratbox.sdk.space.execution.batch import description
        return description()

    def prepare(self, task, /, **options):
        """Freeze logical intent without listing files, contacting publishers or reserving editions."""
        from stratbox.sdk.analytical.catalog import TASKS, normalize_task
        self._check()
        from stratbox.actions.preparation.goals import Request
        if isinstance(task, Request):
            if options:
                raise ValueError('A named request cannot be amended.')
            from stratbox.sdk.space.planning.named import intent
            return intent(self, task)
        if task == 'cascade.sources.refresh':
            raise ValueError('Use sources_batch for DataSpace. Invoke cascade.sources.refresh through StrategyBox.')
        if task in {'operation.delivery.files', 'operation.delivery.zip'}:
            raise ValueError('Transfer requires a host scope. Use space.offer().')
        if (task == 'build' and isinstance(options.get('target'), str)
                and options.get('target') in {*TASKS, DENSITY, TABLE_ID, 'universe'}):
            target = options.pop('target')
            task = 'operation.universe.integrate' if target == 'universe' else target
            expected = ('universe' if target == 'universe' else 'value' if target == DENSITY else
                        'wiki' if target == TABLE_ID else TASKS[target].output)
            if target == DENSITY and options.get('output') == 'records':
                expected = 'records'
                options['retain_records'] = True
            if options.pop('output', expected) != expected:
                raise ValueError('space.inapplicable_goal')
        if task == 'build':
            from stratbox.sdk.space.planning.named import from_build
            named = from_build(self, options)
            if named is not None:
                return named
        allowed = _ACQUIRE | _REFRESH | GOAL_TASKS | OPERATIONS | set(TASKS)
        if task not in allowed and task != 'sources_batch':
            raise ValueError(f'Unknown managed action: {task}')
        wrong = _PATHS.intersection(options)
        if wrong:
            raise ValueError(f'Managed actions compute these addresses: {sorted(wrong)}')
        goals, policy, children = (), None, ()
        if task in GOAL_TASKS or task in FIXED_TASKS and EXPLICIT.intersection(options):
            options, goals, policy = normalize_goals(self, task, options)
        elif task in _ACQUIRE | _REFRESH:
            normalize_series(task, options, self.routes)
        elif task in OPERATIONS:
            normalize_operation(self, task, options)
        elif task in TASKS:
            normalize_task(task, options, mode=self.mode, snapshot=self._catalog)
        if task == 'sources_batch':
            from stratbox.sdk.space.execution.batch import prepare, arguments
            children = prepare(self, options, allowed)
            options = arguments(children)
        options = freeze(options)
        digest = plan_digest(task, options, goals, policy)
        return SpacePlan(self._binding, task, options, digest, children, goals=goals, policy=policy,
                         catalog_identity=self._catalog.identity, placement_identity=self.routes.digest)

    def _plan(self, task, options):
        if isinstance(task, SpacePlan):
            if options:
                raise ValueError('A prepared request cannot be amended.')
            plan = task
        else:
            plan = self.prepare(task, **options)
        self._check()
        if (plan.binding != self._binding or plan.catalog_identity != self._catalog.identity
                or plan.placement_identity != self.routes.digest
                or not plan.goals and plan.task in GOAL_TASKS
                or plan.goals and plan.task not in GOAL_TASKS | FIXED_TASKS.keys()
                or plan.goals and (plan.policy.mode, plan.policy.network, plan.policy.reuse)
                    != (self.mode, self.network, self.reuse)
                or plan.digest != plan_digest(plan.task, plan.arguments, plan.goals, plan.policy)):
            raise ValueError('space.binding_changed')
        if plan.task == 'sources_batch':
            from stratbox.sdk.space.execution.batch import validate
            validate(self, plan)
        elif plan.children or plan.task == 'cascade.sources.refresh':
            raise ValueError('space.binding_changed')
        return plan

    def open_batch_child(self, run_id, ordinal):
        """Open one verified child receipt at its original zero-based batch position."""
        from stratbox.sdk.space.execution.batch import open_child
        return open_child(self, run_id, ordinal)

    def resume_batch(self, plan, run_id, *, observe=None):
        """Verify one incomplete batch and re-evaluate its inputs under the active policy."""
        from stratbox.sdk.space.execution.batch import resume
        return resume(self, plan, run_id, observe=observe)

    def preflight(self, task, /, *, discover=False, **options):
        """Inspect obligations without admitting, restoring or downloading publication bodies."""
        from stratbox.sdk.space.planning.review import review
        from stratbox.sdk.analytical.regional.requirements import review_regional
        if type(discover) is not bool:
            raise ValueError('discover must be a boolean.')
        with self._gate:
            plan = self._plan(task, options)
            if plan.task == 'statistical.goals':
                from stratbox.sdk.space.planning.named import inspect
                return inspect(self, plan)
            return review(self, plan, discover=discover,
                          providers={'regional_mart': review_regional})

    def _executable(self, task, options):
        from stratbox.sdk.space.planning.review import SpaceReview
        witness = ''
        if isinstance(task, SpaceReview):
            if not task.witness:
                raise ValueError('space.exact_goal_review_required')
            witness, task = task.witness, task.plan
        return self._plan(task, options), witness

    def _complete(self, result):
        if self.location is not None:
            self.location._after_run(self, result)
        return result

    def run(self, task, /, *, observe=None, **options):
        plan, witness = self._executable(task, options)
        with self._gate:
            result = self._execute(plan, observe=observe, witness=witness)
        return self._complete(result)

    def build(self, target=None, *, observe=None, **options):
        """Resolve requested outputs under one session policy, then execute accepted units."""
        if target is not None:
            options['target'] = target
        return self.run('build', observe=observe, **options)

    def stationary_offices_per_100k(self, *, scope, offices=None, population=None,
                                    correspondence=None, snapshot=None, retain_records=False, observe=None):
        """Compare two territorial selections, or consume one integrated snapshot."""
        values = dict(scope=scope, offices=offices, population=population,
                      correspondence=correspondence, snapshot=snapshot, retain_records=retain_records)
        return self.run(DENSITY, observe=observe, **{k: v for k, v in values.items() if v is not None})

    def acquire(self, target, issue=None, **options):
        return self.run('operation.series.acquire', target=target, issue=issue, **options)

    def submit(self, task, /, *, observe=None, **options):
        """Use the analytical progress protocol while serializing top-level profile writers."""
        from stratbox.sdk.analytical.execution.progress import AnalyticalTaskHandle, TaskCancelled
        plan, witness = self._executable(task, options)
        task = plan.task
        progress = new_progress(task)
        if plan.task == 'statistical.goals':
            progress.name_goals(g.key for g in plan.arguments['request'].goals)
        handle = AnalyticalTaskHandle(progress)

        def execute():
            try:
                with self._gate:
                    value = self._execute(plan, observe=observe, progress=progress, witness=witness)
                value = self._complete(value)
                handle._future.set_result(value)
            except BaseException as exc:
                state = 'cancelled' if isinstance(exc, TaskCancelled) else getattr(exc, 'outcome', 'failed')
                progress.finish({'execution': state, 'coverage': 'unknown'})
                if not handle.done():
                    handle._future.set_exception(exc)
            finally:
                with self._lock:
                    self._active.discard(worker)

        worker = Thread(target=execute, name=f'stratbox-space-{task}')
        with self._lock:
            if self._closing:
                raise ValueError('The data space is closing.')
            self._active.add(worker)
            try:
                worker.start()
            except BaseException:
                self._active.discard(worker)
                raise
        return handle

    def saved_runs(self, task, *, limit=10) -> tuple[SpaceResult, ...]:
        """Return verified successful runs, newest local receipt first.

        Ties use descending run IDs. Unreadable or inconsistent receipts do
        not count toward the limit. Inspection never repairs a projection,
        invokes a publisher or sends a result to a shared directory.
        """
        if type(limit) is not int or limit < 1:
            raise ValueError('Expected a positive integer history limit.')
        with self._gate:
            self._check()
            found = []
            for _, run_id in _receipt_order(self.store, task):
                try:
                    result = reopen(self, task, run_id, preview=True)
                    if result.outcome != 'succeeded' or self.store.check_receipts(result.selection):
                        continue
                    if any(self.store.probe(ref) not in ('ready', 'restorable') for ref in result.selection):
                        continue
                    if result.values and 'snapshot' in result.values:
                        stored = result.values['snapshot']
                        actual = self.universe.snapshot(stored['snapshot_id'])
                        if logical(actual.to_dict()) != stored:
                            continue
                except (OSError, ValueError, TypeError, LookupError, AttributeError,
                        ArithmeticError, RecursionError, ProgrammingError, StratboxError):
                    continue
                found.append(result)
                if len(found) == limit:
                    break
            return tuple(found)

    def open_result(self, task, run_id):
        self._check()
        return reopen(self, task, run_id)
