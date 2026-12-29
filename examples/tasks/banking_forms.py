"""Selected bank/group financial workbooks over explicit reporting dates.

Original acquisition is a separate task: supply the exact materials selected
from an independently declared date inventory. Unsupported financial models
produce explicit outcomes; published fields never replace a financial model.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date

from stratbox.shared.data.history import RevisionPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import ObservationQuery, SubjectChoice
from stratbox.actions.commands.view.prepare import DEFINITION as PREPARE
from stratbox.actions.model import MethodRef, ParameterContract
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import METHODS_VIEWS_PRODUCTS_FORMS_PREPARE


SUPPORTED_FORMS = ('101', '102', '123', '135', '802', '805')
UNSUPPORTED_FORMS = ('134', '803')


@dataclass(frozen=True)
class FormIssue:
    form: str
    issue_id: str
    material: Material
    format: str = 'dbf'

    def __post_init__(self):
        if self.form not in (*SUPPORTED_FORMS, *UNSUPPORTED_FORMS):
            raise ValueError('An explicitly supported reporting form code is required')
        if date.fromisoformat(self.issue_id).isoformat() != self.issue_id:
            raise ValueError('An ISO reporting issue date is required')
        if not isinstance(self.material, Material) or self.format not in {'dbf', 'zip', 'rar'}:
            raise ValueError('A physical form original and exact format are required')


@dataclass(frozen=True)
class FormWorkbook:
    form: str
    name: str
    product: object
    history: object
    source_refs: tuple
    model_refs: tuple
    reference: object | None = None
    receipt: object | None = None


@dataclass(frozen=True)
class UnsupportedModel:
    form: str
    code: str = 'cbr.form_financial_model_requires_publisher_evidence'
    required_basis: str = 'Reviewed financial formulas and actual publisher operands for the selected layout and reporting interval.'


@dataclass(frozen=True)
class BankingTaskResult:
    expected_issues: tuple[str, ...]
    subjects: tuple[SubjectChoice, ...]
    workbooks: tuple[FormWorkbook, ...]
    unsupported: tuple[UnsupportedModel, ...]
    originals: tuple


def monthly_issue_dates(start, end, *, cadence_months=1, anchor=None):
    """Expand caller-selected first-day issue dates; this is no publisher rule.

    ``anchor`` controls the phase of a caller-selected monthly/quarterly cadence.
    Inclusive bounds select dates, while independent required inventory still
    has to be supplied to the exporter and revision policy.
    """
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    phase = first if anchor is None else date.fromisoformat(anchor)
    if first.day != 1 or last.day != 1 or phase.day != 1 or first > last:
        raise ValueError('Ordered first-day bounds and anchor are required')
    if type(cadence_months) is not int or not 1 <= cadence_months <= 12:
        raise ValueError('The selected cadence must be between one and twelve months')
    left, right, base = (value.year * 12 + value.month - 1 for value in (first, last, phase))
    if right - left > 1200:
        raise ValueError('The example date window exceeds one hundred years')
    return tuple(date(index // 12, index % 12 + 1, 1).isoformat()
        for index in range(left, right + 1) if (index - base) % cadence_months == 0)


def prepare_selected_form_view(inputs, settings, context):
    """Use explicit subject labels and order in the existing form renderer."""
    from stratbox.domains.russia.cbr.methods.views.products import prepare
    from stratbox.domains.russia.cbr.products._common import ProductSettings
    return prepare(inputs, ProductSettings('forms'), context)


SELECTED_FORM_VIEW = replace(PREPARE,
    id='command.example.selected_form.prepare',
    method=MethodRef(__name__ + ':prepare_selected_form_view'),
    direct_errors=tuple(dict.fromkeys((*PREPARE.direct_errors, *METHODS_VIEWS_PRODUCTS_FORMS_PREPARE))),
    parameters={**PREPARE.parameters, 'subject_selection': ParameterContract(tuple, required=True)},
    summary='Prepare a reviewed form history with explicit subject labels and order.')


def _accepted(box, action, output, *, inputs, target=None, parameters=None, snapshot=None):
    with box.invoke(action, inputs=inputs, target=target, parameters=parameters or {}, snapshot=snapshot) as result:
        if result.outcome != 'succeeded':
            raise RuntimeError(f'{action}: {result.diagnostics}')
        return result.output(output), box.evidence.bind(result.accepted_use(output))


def export_banking_forms(box, issues, *, forms, subjects, expected_issues,
        revision_policy: RevisionPolicy, destination=None):
    """One reviewed financial XLSX per selected supported form.

    Every requested supported form needs exactly one original for each explicit
    issue date. Subject namespaces and order remain caller supplied. A source
    projection precedes each reviewed model; no arithmetic or bank membership
    is inferred by this example. Missing numeric model operands remain partial
    in the returned histories. Rendering adds no scientific qualification.
    Forms 134/803 are reported as unsupported even if raw originals exist.
    """
    selected, expected, choices, supplied = tuple(forms), tuple(expected_issues), tuple(subjects), tuple(issues)
    if (not selected or len(selected) != len(set(selected))
            or any(code not in (*SUPPORTED_FORMS, *UNSUPPORTED_FORMS) for code in selected)):
        raise ValueError('Select explicit unique form codes')
    if not expected or expected != tuple(sorted(set(expected))):
        raise ValueError('Independent required issue dates must be explicit, unique and increasing')
    for day in expected:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError('An ISO reporting issue date is required')
    if not isinstance(revision_policy, RevisionPolicy) or revision_policy.expected_issues != expected:
        raise ValueError('RevisionPolicy.expected_issues must match the independent required dates')
    if (not choices or any(not isinstance(value, SubjectChoice) for value in choices)
            or len({(value.namespace, value.subject_id) for value in choices}) != len(choices)):
        raise ValueError('Select unique typed bank/group subjects with explicit namespaces')
    keys = tuple((item.form, item.issue_id) for item in supplied)
    required = {(code, day) for code in selected if code in SUPPORTED_FORMS for day in expected}
    observed = {(code, day) for code, day in keys if code in SUPPORTED_FORMS}
    if (len(keys) != len(set(keys)) or observed != required
            or any(code not in selected or day not in expected for code, day in keys)):
        raise ValueError('The originals must exactly cover every selected supported form and required issue')
    snapshot = box.overlay(SELECTED_FORM_VIEW)
    workbooks, originals = [], []
    for code in selected:
        if code in UNSUPPORTED_FORMS:
            continue
        source, calculation = 'cbr.reporting_forms.f' + code, 'cbr.forms.f' + code + '.model'
        source_refs, model_refs = [], []
        for item in sorted((value for value in supplied if value.form == code), key=lambda value: value.issue_id):
            if item.material.source_id not in {None, '', source}:
                raise ValueError('The supplied original identifies a different form source')
            dataset, accepted_source = _accepted(box, 'scenario.series.refresh', 'dataset',
                target=source, inputs={'material': item.material, 'issue': item.issue_id},
                parameters={'format': item.format})
            if dataset.issue_id != item.issue_id:
                raise ValueError('Publisher observation and requested issue dates differ')
            projected, accepted_selection = _accepted(box, 'command.observations.select', 'dataset',
                target=source, inputs={'dataset': accepted_source, 'query': ObservationQuery(subjects=choices)})
            present = {(str(row['subject_namespace']), str(row['subject'])) for row in projected.rows}
            missing = {(choice.namespace, choice.subject_id) for choice in choices} - present
            if missing:
                raise ValueError('Selected bank/group membership is absent from the supplied issue: ' + repr(sorted(missing)))
            derived, accepted_model = _accepted(box, 'command.calculate.formula', 'dataset',
                target=calculation, inputs={'dataset': accepted_selection})
            source_refs.append(accepted_source)
            model_refs.append(accepted_model)
            originals.append((code, item.issue_id, item.material.identity))
        history, accepted_history = _accepted(box, 'operation.observations.history', 'dataset',
            target=calculation, inputs={'datasets': tuple(model_refs), 'policy': revision_policy})
        view, accepted_view = _accepted(box, SELECTED_FORM_VIEW.id, 'view',
            inputs={'dataset': accepted_history}, parameters={'subject_selection': choices}, snapshot=snapshot)
        product, _ = _accepted(box, 'command.product.render', 'product', target='cbr.forms.workbook',
            inputs={'view': accepted_view}, parameters={'format': 'xlsx'})
        name, reference, receipt = 'form_' + code + '.xlsx', None, None
        if destination is not None:
            reference, _ = _accepted(box, 'command.artifact.commit', 'reference',
                inputs={'material': product, 'destination': str(destination).rstrip('/') + '/retained'})
            receipt, _ = _accepted(box, 'command.artifact.materialize', 'receipt',
                inputs={'material': reference, 'destination': str(destination).rstrip('/') + '/' + name},
                parameters={'policy': 'create_only'})
        workbooks.append(FormWorkbook(code, name, product, history, tuple(source_refs), tuple(model_refs), reference, receipt))
    return BankingTaskResult(expected, choices, tuple(workbooks),
        tuple(UnsupportedModel(code) for code in selected if code in UNSUPPORTED_FORMS), tuple(originals))
