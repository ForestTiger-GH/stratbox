"""Pure operation constructors with explicit child port contracts."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.actions.model import *
from stratbox.actions.commands._contracts import P, READABLE
from stratbox.actions.commands.observations.validate import DEFINITION as VALIDATE

from stratbox.actions.operations._transitions import declarations


def operation(identifier, *, inputs, outputs, **metadata):
    if 'transitions' not in metadata and 'function' not in metadata:
        metadata.update(declarations(identifier, inputs, outputs))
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
