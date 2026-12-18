"""Bound facade for managed publication and analytical jobs."""
from __future__ import annotations
from pathlib import Path
from threading import Thread
from stratbox.sdk.space.session import SpaceSession, new_progress
from stratbox.sdk.space.execution.dispatch import ManagedExecution
from stratbox.sdk.space.access import SpaceAccess
from stratbox.sdk.space.intake.imports import SpaceImports
from stratbox.sdk.space.planning.requirements import _ACQUIRE, _REFRESH, freeze, normalize_series
from stratbox.sdk.space.contracts import SpacePlan
from stratbox.sdk._requests import logical
from stratbox.sdk.space.results.receipts import reopen
from stratbox.sdk._requests import request_digest


_PATHS = {'source', 'location', 'locator', 'index', 'input_dir', 'original_inputs', 'data_root',
          'source_inputs', 'file_locations', 'originals_dir', 'output_root', 'member_destination',
          'destination', 'named_destination', 'product_destination', 'space_form_files', 'space_form_conflicts'}


class DataSpace(SpaceSession, SpaceAccess, SpaceImports, ManagedExecution):
    """Own a single writer lease. All children share its routing and network policy."""

    @classmethod
    def open(cls, root, *, create=True, mode='update', network='cbr', providers=None,
             parallelism=None, settings=None, limits=None, snapshot=None,
             original_naming='original', original_prefix=None, extracted_naming='original', reuse='missing'):
        return cls(root, create=create, mode=mode, network=network, providers=providers,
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
        from stratbox.sdk.analytical.catalog import _TASKS
        self._check()
        if task == 'cascade.sources.refresh':
            raise ValueError('Use sources_batch for DataSpace. Invoke cascade.sources.refresh through StrategyBox.')
        if task not in _TASKS and task not in _ACQUIRE | _REFRESH | {'sources_batch', 'universe.integrate'}:
            raise ValueError(f'Unknown managed action: {task}')
        wrong = _PATHS.intersection(options)
        if wrong:
            raise ValueError(f'Managed actions compute these addresses: {sorted(wrong)}')
        if task in _ACQUIRE | _REFRESH:
            normalize_series(task, options, self.routes)
        if task == 'dbf_csv' and ('default_text_encoding' in options or 'encoding_overrides' in options):
            from stratbox.sdk.analytical.forms.exports import normalize_encoding
            normalize_encoding(options)
        if task == 'industry_apk':
            from datetime import date
            from stratbox.sdk.analytical.history.industry import validate_selection
            dates = validate_selection(**options)
            if options.get('issues') is not None:
                options['issues'] = dates
            for key in ('date_from', 'date_to'):
                if options.get(key) is not None:
                    options[key] = date.fromisoformat(str(options[key])).isoformat()
        if task == 'regional_mart' and options.get('archive_folder') is not None:
            options['archive_folder'] = str(Path(options['archive_folder']).absolute())
        children = ()
        if task == 'sources_batch':
            from stratbox.sdk.space.execution.batch import prepare, arguments
            children = prepare(self, options, _ACQUIRE | _REFRESH | set(_TASKS))
            options = arguments(children)
        if task == 'universe.integrate':
            for key in ('refs', 'mappings', 'dictionaries'):
                if key in options:
                    options[key] = tuple(options[key])
        options = freeze(options)
        return SpacePlan(self._binding, task, options, request_digest(logical([task, options])), children)

    def _plan(self, task, options):
        if isinstance(task, SpacePlan):
            if options:
                raise ValueError('A prepared request cannot be amended.')
            plan = task
        else:
            plan = self.prepare(task, **options)
        self._check()
        if plan.binding != self._binding or plan.digest != request_digest(logical([plan.task, plan.arguments])):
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
            return review(self, self._plan(task, options), discover=discover,
                          providers={'regional_mart': review_regional})

    def run(self, task, /, *, observe=None, **options):
        plan = self._plan(task, options)
        with self._gate:
            return self._execute(plan, observe=observe)

    def acquire(self, target, issue=None, **options):
        return self.run('operation.series.acquire', target=target, issue=issue, **options)

    def submit(self, task, /, *, observe=None, **options):
        """Use the analytical progress protocol while serializing top-level profile writers."""
        from stratbox.sdk.analytical.execution.progress import AnalyticalTaskHandle, TaskCancelled
        plan = self._plan(task, options)
        task = plan.task
        if task == 'universe.integrate':
            raise ValueError('Universe integration is synchronous.')
        progress = new_progress(task)
        handle = AnalyticalTaskHandle(progress)

        def execute():
            try:
                with self._gate:
                    value = self._execute(plan, observe=observe, progress=progress)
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
            worker.start()
        return handle

    def open_result(self, task, run_id):
        self._check()
        return reopen(self, task, run_id)
