"""Pure recipes owned by the adjacent action family."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.actions.model import Call, GraphBody, InputRef, MapCall, OutputRef, TargetRef
from stratbox.actions.commands._contracts import P, DATASET


def analysis(definition, values, parameters, record, catalog=None):
    formation = parameters.get('formation', 'analysis')
    if formation == 'managed':
        if parameters.get('calculation'):
            raise StratboxValueError('product.requirements_invalid')
        child = catalog.get('operation.product.build')
        if set(values) - child.inputs.keys():
            raise StratboxValueError('product.requirements_invalid')
        return replace(definition, inputs={**definition.inputs, **child.inputs}, outputs=child.outputs,
            body=GraphBody((Call('build', child.id,
                {name: InputRef(name) for name in child.inputs}),),
                {name: OutputRef('build', name) for name in child.outputs},
                required_completions=('build',)))
    method = parameters.get('calculation')
    steps = []
    if method:
        if method not in definition.possible_calls:
            raise StratboxValueError('analysis.operation_required')
        child = catalog.get(method)
        if child.kind != 'operation':
            raise StratboxValueError('analysis.operation_required')
        args = {}
        for name in child.inputs:
            if name in values:
                args[name] = InputRef(name)
            elif name in {'observations', 'table'} and 'dataset' in values:
                args[name] = InputRef('dataset')
        steps.append(Call('calculate', method, args))
        outputs = {name: OutputRef('calculate', name) for name in child.outputs}
        ports = dict(child.outputs)
    else:
        steps.append(Call('validate', 'operation.observations.validate', {'dataset': InputRef('dataset')}))
        outputs = {'dataset': OutputRef('validate', 'dataset')}
        ports = {'dataset': DATASET}
    obligations = []
    if formation == 'retain':
        if 'dataset' not in outputs:
            raise StratboxValueError('analysis.product_requires_dataset_result')
        steps.append(Call('product', 'operation.product.retain', {'dataset': outputs['dataset'], 'destination': InputRef('destination')}, target=parameters.get('product_target', TargetRef())))
        outputs['product'] = OutputRef('product', 'product')
        outputs['reference'] = OutputRef('product', 'reference')
        ports.update(product=P('product'), reference=P('artifact'))
        obligations.append('product')
    return replace(definition, inputs={**definition.inputs, **(child.inputs if method else {}), 'destination': P('destination', required=False)}, outputs=ports, body=GraphBody(tuple(steps), outputs, required_completions=tuple(obligations)))
