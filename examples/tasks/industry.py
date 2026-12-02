"""Four regional industry workbooks from an explicit inventory of originals.

This example owns application selection and output names. Source validation,
formula admission, revision resolution and workbook rendering use ordinary SDK
actions. The supplied inventory is independent of files successfully processed.
No live discovery, source calendar or missing publication is inferred here.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from types import MappingProxyType

from stratbox.actions.commands.view.prepare import DEFINITION as PREPARE
from stratbox.actions.model import MethodRef, ParameterContract
from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import ObservationQuery
from stratbox.domains.cbr.errors.bindings.products import METHODS_VIEWS_PRODUCTS_PREPARE


SOURCES = MappingProxyType({
    'debt': 'cbr.corporate_lending.debt_0105a',
    'issuance': 'cbr.corporate_lending.issuance_0104a',
})


@dataclass(frozen=True)
class IndustryIssue:
    family: str
    issue_id: str
    material: Material
    source_name: str

    def __post_init__(self):
        if self.family not in SOURCES or date.fromisoformat(self.issue_id).isoformat() != self.issue_id:
            raise ValueError('An exact industry family and ISO publication date are required')
        if not self.source_name or not isinstance(self.material, Material):
            raise ValueError('An original material and explicit source filename are required')


@dataclass(frozen=True)
class IndustryWorkbook:
    family: str
    metric: str
    name: str
    product: object
    history: object
    source_refs: tuple
    calculation_refs: tuple
    reference: object | None = None
    receipt: object | None = None


@dataclass(frozen=True)
class IndustryTaskResult:
    expected_issues: tuple[str, ...]
    workbooks: tuple[IndustryWorkbook, ...]
    originals: tuple


def prepare_history_view(inputs, settings, context):
    """Expose existing explicit geography choices through a finite overlay."""
    from stratbox.domains.cbr.methods.views.products import prepare
    from stratbox.domains.cbr.products._common import ProductSettings
    return prepare(inputs, ProductSettings('industries'), context)


HISTORY_VIEW = replace(PREPARE,
    id='command.example.industry_history.prepare',
    method=MethodRef(__name__ + ':prepare_history_view'),
    direct_errors=tuple(dict.fromkeys((*PREPARE.direct_errors, *METHODS_VIEWS_PRODUCTS_PREPARE))),
    parameters={**PREPARE.parameters,
        'metrics': ParameterContract(tuple, required=True),
        'geography_policy': ParameterContract(str, default='strict', choices=('strict', 'latest', 'as_of')),
        'geography_date': ParameterContract(str, nullable=True),
        'include_metadata': ParameterContract(bool, default=False)},
    summary='Prepare one selected industry history with an explicit geography edition.')


def _accepted(box, action, output, *, inputs, target=None, parameters=None, snapshot=None):
    with box.invoke(action, inputs=inputs, target=target,
            parameters=parameters or {}, snapshot=snapshot) as result:
        if result.outcome != 'succeeded':
            raise RuntimeError(f'{action}: {result.diagnostics}')
        return result.output(output), box.evidence.bind(result.accepted_use(output))


def _dates(values):
    result = tuple(values)
    if not result or len(result) != len(set(result)) or result != tuple(sorted(result)):
        raise ValueError('Expected issue dates must be explicit, unique and increasing')
    for value in result:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError('An ISO issue date is required')
    return result


def export_industry_histories(box, issues, *, expected_issues,
        revision_policy: RevisionPolicy, geography_policy='strict',
        geography_date=None, destination=None):
    """Create APK and published TOTAL workbooks for debt and issuance.

    ``expected_issues`` is caller intent, not the successfully observed dates.
    Each family must supply exactly one original for every required date.
    Missing inputs fail before execution. The caller supplies revision policy;
    its expected dates must equal this independent inventory. A numeric missing
    cell remains partial in the returned histories and never gains a scientific
    claim from rendering. Per-issue accepted references remain separately
    available; this example grants no whole-history scientific completeness.
    """
    expected = _dates(expected_issues)
    if not isinstance(revision_policy, RevisionPolicy) or revision_policy.expected_issues != expected:
        raise ValueError('RevisionPolicy.expected_issues must match the independent required dates')
    if geography_policy not in {'strict', 'latest', 'as_of'}:
        raise ValueError('An explicit supported geography policy is required')
    if geography_policy == 'as_of':
        if geography_date is None:
            raise ValueError('The selected geography edition requires a date')
        geography_date = date.fromisoformat(geography_date).isoformat()
    supplied = tuple(issues)
    keys = tuple((item.family, item.issue_id) for item in supplied)
    required = {(family, issue) for family in SOURCES for issue in expected}
    if len(keys) != len(set(keys)) or set(keys) != required:
        raise ValueError('The industry originals must exactly cover debt and issuance for every required issue')
    snapshot = box.overlay(HISTORY_VIEW)
    originals, workbooks = [], []
    for family, source in SOURCES.items():
        source_inputs, calculation_inputs, source_refs, calculation_refs = [], [], [], []
        for item in sorted((value for value in supplied if value.family == family), key=lambda value: value.issue_id):
            material = item.material
            if material.source_id not in {None, '', source}:
                raise ValueError('The supplied original identifies a different source')
            dataset, accepted_source = _accepted(box, 'scenario.series.refresh', 'dataset',
                target=source, inputs={'material': material, 'issue': item.issue_id},
                parameters={'source_name': item.source_name, 'format': 'xlsx'})
            if dataset.issue_id != item.issue_id:
                raise ValueError('Publisher observation and requested issue dates differ')
            derived, accepted_calculation = _accepted(box, 'command.calculate.formula', 'dataset',
                target='cbr.corporate_lending.' + family + '_apk', inputs={'dataset': accepted_source})
            _, selected_source = _accepted(box, 'command.observations.select', 'dataset',
                target=source, inputs={'dataset': accepted_source, 'query': ObservationQuery(metrics=('total',))})
            _, selected_calculation = _accepted(box, 'command.observations.select', 'dataset',
                target='cbr.corporate_lending.' + family + '_apk',
                inputs={'dataset': accepted_calculation, 'query': ObservationQuery(metrics=('apk',))})
            source_inputs.append(selected_source)
            calculation_inputs.append(selected_calculation)
            source_refs.append(accepted_source)
            calculation_refs.append(accepted_calculation)
            originals.append((family, item.issue_id, material.identity, item.source_name))
        for metric, accepted_inputs, target in (
                ('total', source_inputs, source),
                ('apk', calculation_inputs, 'cbr.corporate_lending.' + family + '_apk')):
            history, accepted_history = _accepted(box, 'operation.observations.history', 'dataset',
                target=target, inputs={'datasets': tuple(accepted_inputs), 'policy': revision_policy})
            parameters = {'metrics': (metric,), 'geography_policy': geography_policy}
            if geography_date is not None:
                parameters['geography_date'] = geography_date
            view, accepted_view = _accepted(box, HISTORY_VIEW.id, 'view',
                inputs={'dataset': accepted_history}, parameters=parameters, snapshot=snapshot)
            product, _ = _accepted(box, 'command.product.render', 'product',
                target='cbr.industries.workbook', inputs={'view': accepted_view}, parameters={'format': 'xlsx'})
            name = metric.upper() + '_' + family + '.xlsx'
            reference = receipt = None
            if destination is not None:
                reference, _ = _accepted(box, 'command.artifact.commit', 'reference',
                    inputs={'material': product, 'destination': str(destination).rstrip('/') + '/retained'})
                receipt, _ = _accepted(box, 'command.artifact.materialize', 'receipt',
                    inputs={'material': reference, 'destination': str(destination).rstrip('/') + '/' + name},
                    parameters={'policy': 'create_only'})
            workbooks.append(IndustryWorkbook(family, metric, name, product, history,
                tuple(source_refs), tuple(calculation_refs), reference, receipt))
    return IndustryTaskResult(expected, tuple(workbooks), tuple(originals))
