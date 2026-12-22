"""Pure operation constructors with explicit child port contracts."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.actions.model import *
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.transitions import record_profile_port
from stratbox.actions.commands._contracts import P, READABLE
from stratbox.actions.commands.observations.validate import DEFINITION as VALIDATE

from stratbox.actions.operations._transitions import declarations


def _explicit(case, *, calls=(), checks=(), group=(), effects=(), obligations=()):
    """Close the requested group without granting an implicit managed write."""
    return replace(case,
        produces=tuple(replace(item, required=True) if item.port in group else item
                       for item in case.produces),
        together=(group,) if group else case.together,
        required_calls=tuple(set(case.required_calls) | set(calls)),
        required_checks=tuple(set(case.required_checks) | set(checks)),
        allowed_effects=effects,
        obligations=(*tuple(item for item in case.obligations if item.trigger != Trigger.MANAGED),
                     *obligations))


def native_extraction(case, *, delegated=False):
    """Delegation still requires an uninterrupted validation path in every branch."""
    return _explicit(case, group=('dataset', 'assessment'),
        checks=('command.observations.validate',),
        calls=() if delegated else ('command.table.interpret',))


def restored_table(case, *, reader, inverse=None, validator='command.observations.validate'):
    if inverse is None:
        return _explicit(case, calls=(reader,), group=('rows', 'evidence'))
    return _explicit(case, calls=(reader, inverse), checks=(validator,),
                     group=('dataset', 'assessment', 'losses'))


def additions(case, *, method, group=()):
    return _explicit(case, calls=(method,), group=group)


def comparison(case, *, method):
    return _explicit(case, checks=(method,), group=('numerator', 'denominator', 'proof', 'gaps'))


def persistence(case, *, writer, receipt, dependencies=(), effects=('storage.write',)):
    obligation = Obligation(receipt, Trigger.ALWAYS, Disposition.EFFECT, 'receipt', dependencies)
    return _explicit(case, calls=(writer,), effects=effects, obligations=(obligation,))


_NATIVE_FORMATS = {
    'operation.series.extract_workbook': ('xls', 'xlsb', 'xlsx', 'xlsm'),
    'operation.series.extract_document': ('doc', 'docx', 'pdf', 'html'),
    'operation.series.extract_structured.json': ('json',),
    'operation.series.extract_structured.csv': ('csv',),
    'operation.series.extract_structured.dbf': ('dbf',),
    'operation.series.extract_structured': ('json', 'csv', 'dbf'),
    'operation.series.extract_archive': ('rar', 'zip'),
    'operation.series.extract_any': (),
}


def _statistical_cases(identifier, inputs, outputs):
    """These alternatives own their semantics independently of port spelling."""
    records = Position.RECORDS
    dataset = Produces('dataset', 'dataset', records, member='dataset',
                       uses=('return', 'input', 'calculation', 'projection'))
    proof = Produces('assessment', 'assessment', uses=('evidence',))
    check = Obligation('assessment', Trigger.ALWAYS, Disposition.RETURN, 'acceptance')
    if identifier in _NATIVE_FORMATS:
        archive = identifier == 'operation.series.extract_archive'
        dispatch = identifier == 'operation.series.extract_any'
        selector = TargetSelector(('source',), method='command.table.interpret', specialized=True)
        issue = Need('issue', 'issue', use='extraction', required=False, cardinality=Bounds(0, 1))
        cases = []
        for entry in (('material',) if archive else ('material', 'physical', 'tables')):
            position = Position.ORIGINALS if entry == 'material' else None
            need = Need(entry, inputs[entry].type_id, position, use='extraction')
            case = Transition(entry, (need, issue), (dataset, proof), selector=selector,
                body_case=entry, obligations=(check,),
                formats=_NATIVE_FORMATS[identifier] if entry == 'material' else ())
            cases.append(native_extraction(case, delegated=archive or dispatch and entry != 'tables'))
        return dict(function=Function.EXTRACTION, transitions=tuple(cases))
    if identifier == 'operation.observations.validate':
        case = Transition('default', (Need('dataset', 'dataset', records, use='validation'),),
            (dataset, proof), obligations=(check,), selector=TargetSelector(('source',), method=VALIDATE.id))
        return dict(function=Function.VALIDATION, transitions=(
            _explicit(case, checks=(VALIDATE.id,), group=('dataset', 'assessment')),))
    if identifier in ('operation.observations.align', 'operation.observations.standardise'):
        method = identifier.replace('operation.', 'command.', 1)
        evidence = tuple(Produces(name, outputs[name].type_id, uses=('evidence',), required=outputs[name].required)
                         for name in ('applications', 'unresolved', 'gaps'))
        case = Transition('default', (Need('dataset', 'dataset', records, use='harmonisation'),),
            (dataset, proof, *evidence), obligations=(check,),
            selector=TargetSelector(('source',), method=method, specialized=True))
        group = tuple(outputs) if identifier.endswith('standardise') else ('dataset', 'assessment')
        return dict(function=Function.HARMONISATION, transitions=(additions(case, method=method, group=group),))
    if identifier == 'operation.comparison.prepare':
        scope = Need('scope', 'scope')
        operands = (Need('offices', 'offices', records, TargetRelation.OPERAND),
                    Need('population', 'population', records, TargetRelation.OPERAND),
                    Need('correspondence', 'correspondence'), scope)
        model = (Need('slice', 'universe_slice', Position.UNIVERSE, TargetRelation.MODEL), scope)
        result = tuple(Produces(name, port.type_id, uses=('evidence',) if name in {'proof', 'gaps'}
                                else ('return', 'input')) for name, port in outputs.items())
        return dict(function=Function.CALCULATION, transitions=tuple(
            comparison(Transition(key, needs, result, body_case=key), method='command.comparison.prepare')
            for key, needs in (('records', operands), ('universe', model))))
    return None


def operation(identifier, *, inputs, outputs, **metadata):
    if 'transitions' not in metadata and 'function' not in metadata:
        metadata.update(_statistical_cases(identifier, inputs, outputs) or declarations(identifier, inputs, outputs))
    if metadata.get('transitions'):
        names = ('transition_case', 'transition_digest')
        if any(case.allowed_effects is not None for case in metadata['transitions']):
            names += ('asset_id', 'source_profile')
        if record_profile_port(inputs.get('profile')):
            names += ('record_profile',)
        metadata['parameters'] = {**parameter_contracts(names), **(metadata.get('parameters') or {})}
    return OperationDefinition(identifier, inputs=inputs, outputs=outputs, **metadata)


def op(identifier, inputs, steps, outputs, *, parameters=None, checks=(), effects=(), entrances=None, contracts=None, recipe=None, **metadata):
    contracts = contracts or {}
    if set(outputs) - contracts.keys():
        raise StratboxValueError('definition.output_contract_required')
    return operation(identifier, inputs=inputs, outputs=(contracts if recipe else {name: contracts[name] for name in outputs}),
        parameters=parameters or {}, recipe=recipe, entrances=entrances or {},
        body=GraphBody(tuple(steps), outputs, checks, effects), **metadata)


def extraction(identifier, decoder, *, recipe=None, **metadata):
    steps = (Call('decode', decoder.id, {'material': InputRef('material')}),
             Call('select','command.table.extract',{'physical': OutputRef('decode','physical')}),
             Call('interpret','command.table.interpret',{'tables':OutputRef('select','tables'),'issue':InputRef('issue')}),
             Call('validate','command.observations.validate',{'dataset':OutputRef('interpret','dataset')}))
    return op(identifier, {'material': replace(READABLE, required=False),
        'physical': PortContract('physical', decoder.outputs['physical'].value_type, required=False),
        'tables': PortContract('tables', required=False), 'issue': P('issue', required=False)}, steps,
        {'dataset': OutputRef('validate','dataset'), 'assessment': OutputRef('validate','assessment')}, checks=('validate',), recipe=recipe,
        contracts=VALIDATE.outputs,
        entrances={'physical':OutputRef('decode','physical'),'tables':OutputRef('select','tables')}, **metadata)
