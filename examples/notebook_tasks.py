"""Primitive entrances and routes to seven complete analytical task profiles.

This module selects application goals only. Preparation, resource pooling,
retries, acceptance, retention and execution remain in the common library.
The seven original goals have been reviewed. ``task_request`` selects only
one primitive entrance; complete application obligations belong to the public
functions listed in ``FULL_TASK_ROUTES``. Controlled task verification does
not establish unrestricted publisher or historical layout qualification.

    request = task_request('frank_rg', inputs={'material': original},
        parameters={'table_rules': exact_material_rules})
    with box.run(box.prepare(request)) as result:
        print(result.outcome)

Inspect the child Actions of a finite analytical workspace task with local
inputs specified by the caller:

    from stratbox.sdk.notebook import display_analytical_progress

    handle = workspace.submit('kep2', source=local_workbook, include_csv=True)
    display_analytical_progress(handle)
    print(handle.result().files())
"""
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.actions.preparation import InvocationRequest


@dataclass(frozen=True)
class NotebookRole:
    action_id: str
    target: str | None
    parameters: tuple[tuple[str, object], ...] = ()
    original_status: str = 'reviewed_goal_primitive_entrance'


ROLES = MappingProxyType({
    'frank_rg': NotebookRole('scenario.series.refresh', 'frg.express.portfolios'),
    'cbr_originals': NotebookRole('scenario.archive.originals', None),
    'dbf_csv': NotebookRole('operation.dbf.export_csv', None),
    'kep2': NotebookRole('scenario.kep2.render', 'rosstat.kep2.monthly'),
    'industry_apk': NotebookRole('scenario.analysis.prepare', 'cbr.corporate_lending.debt_apk', (
        ('calculation', 'operation.calculate.formula'),
    )),
    'banking_forms': NotebookRole('scenario.series.refresh', 'cbr.reporting_forms.f101'),
    'escrow_history': NotebookRole('operation.observations.history', 'cbr.project_finance.escrow'),
})


FULL_TASK_ROUTES = MappingProxyType({
    'frank_rg': ('examples.tasks.frank_directory:preview_frank_directory',
        'examples.tasks.frank_directory:apply_frank_directory'),
    'cbr_originals': ('examples.tasks.originals:archive_original_sources',),
    'dbf_csv': ('examples.tasks.dbf_exports:export_dbf_batch',),
    'kep2': ('examples.tasks.kep2:run_kep2_task',),
    'industry_apk': ('examples.tasks.industry:export_industry_histories',),
    'banking_forms': ('examples.tasks.banking_forms:export_banking_forms',),
    'escrow_history': ('examples.tasks.escrow:export_escrow_history',),
})


def task_request(role, *, inputs, parameters=None, target=None):
    """Select one primitive stage; full task obligations use FULL_TASK_ROUTES.

    KEP2 accepts an exact bound dataset and requested representations.
    Industry/APK accepts exact published
    component operands; history requires exact accepted inputs (use
    ``box.evidence.bind(result.accepted_use('dataset'))``) and an explicit
    caller-selected RevisionPolicy. Equal raw values carry no accepted authority.
    Original archiving requires an independent expected member inventory.
    DBF conversion preserves physical fields and deleted-record evidence.
    """
    selected = ROLES[role]
    return InvocationRequest(selected.action_id, inputs,
        {**dict(selected.parameters), **(parameters or {})},
        target=selected.target if target is None else target)


if __name__ == '__main__':
    for role, definition in ROLES.items():
        print(role, definition.action_id, definition.target, definition.original_status)
