"""Seven notebook task equivalents, expressed as ordinary immutable requests.

This module selects application goals only. Preparation, resource pooling,
retries, acceptance, retention and execution remain in the common library.
The original notebook files are unavailable; these routes do not establish
that those original notebooks have been adapted or publisher-qualified.

    request = task_request('frank_rg', inputs={'material': original},
        parameters={'table_rules': exact_material_rules})
    with box.run(box.prepare(request)) as result:
        print(result.outcome)

Supply explicit inputs; no example here fetches or invents absent source data.
"""
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.actions.preparation import InvocationRequest


@dataclass(frozen=True)
class NotebookRole:
    action_id: str
    target: str | None
    parameters: tuple[tuple[str, object], ...] = ()
    original_status: str = 'original_not_supplied'


ROLES = MappingProxyType({
    'frank_rg': NotebookRole('scenario.series.refresh', 'frg.express.portfolios'),
    'cbr_originals': NotebookRole('scenario.archive.originals', None),
    'dbf_csv': NotebookRole('operation.dbf.export_csv', None),
    'kep2': NotebookRole('scenario.analysis.prepare', 'rosstat.short_term_indicators', (
        ('formation', 'retain'), ('product_target', 'rosstat.kep2.monthly'),
    )),
    'industry_apk': NotebookRole('scenario.analysis.prepare', 'cbr.corporate_lending.debt_apk', (
        ('calculation', 'operation.calculate.formula'),
    )),
    'banking_forms': NotebookRole('scenario.series.refresh', 'cbr.reporting_forms.f101'),
    'escrow_history': NotebookRole('operation.observations.history', 'cbr.project_finance.escrow'),
})


def task_request(role, *, inputs, parameters=None, target=None):
    """Select one finite task; all scientific inputs and policies stay explicit.

    KEP2 accepts an interpreted dataset; industry/APK accepts exact published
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
