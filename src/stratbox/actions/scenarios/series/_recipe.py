"""Pure recipes owned by the adjacent action family."""
from dataclasses import replace
from stratbox.actions.model import Call, GraphBody, InputRef, MapCall, OutputRef, TargetRef
from stratbox.actions.commands._contracts import P, DATASET


def refresh(definition, values, parameters, record, catalog=None):
    definition = replace(definition, inputs={name: P(name, required=False) for name in ('material', 'physical', 'tables', 'dataset', 'index', 'listing', 'location', 'query', 'locator', 'baseline', 'issue', 'destination', 'product_destination', 'dataset_destination')})
    steps = []
    if 'dataset' in values:
        steps.append(Call('retained', 'operation.observations.validate', {'dataset': InputRef('dataset')}))
        dataset = OutputRef('retained', 'dataset')
    elif 'tables' in values:
        steps.append(Call('extract', 'operation.series.extract_any', {'tables': InputRef('tables'), 'issue': InputRef('issue')}))
        dataset = OutputRef('extract', 'dataset')
    elif 'physical' in values:
        steps.append(Call('extract', 'operation.series.extract_any', {'physical': InputRef('physical'), 'issue': InputRef('issue')}))
        dataset = OutputRef('extract', 'dataset')
    elif 'material' in values:
        steps.append(Call('extract', 'operation.series.extract_any', {'material': InputRef('material'), 'issue': InputRef('issue')}))
        dataset = OutputRef('extract', 'dataset')
    else:
        publication = getattr(record, 'publication', record)
        descriptor = getattr(publication, 'descriptor', None)
        direct = (getattr(descriptor, 'delivery_mode', None) == 'fixed_url'
                  and not {'index', 'listing', 'location'} & values.keys())
        steps.append(Call('check', 'operation.source.check', {k: InputRef(k) for k in ('locator', 'query', 'baseline', 'index', 'listing', 'location')}))
        if direct:
            steps.append(Call('extract', 'operation.series.extract_any', {'material': OutputRef('check', 'evidence'), 'issue': InputRef('issue')}))
            dataset = OutputRef('extract', 'dataset')
        else:
            steps.extend((Call('acquire', 'operation.series.acquire', {'selection': OutputRef('check', 'selection')}), MapCall('extract', 'operation.series.extract_any', OutputRef('acquire', 'materials'), item_input='material', output_port='dataset'), Call('merge', 'operation.observations.merge', {'datasets': OutputRef('extract', 'items')})))
            dataset = OutputRef('merge', 'dataset')
    retained = dataset
    if parameters.get('align', False):
        steps.append(Call('align', 'operation.observations.align', {'dataset': dataset}))
        dataset = OutputRef('align', 'dataset')
    outputs = {'dataset': dataset, 'assessment': replace(dataset, path='.'.join(filter(None, (dataset.path, 'assessment'))))}
    if parameters.get('align', False):
        outputs['assessment'] = OutputRef('align', 'assessment')
        definition = replace(definition, outputs={**definition.outputs,
            'dataset': catalog.get('operation.observations.align').outputs['dataset']})
    obligations = []
    if parameters.get('retain', False) or 'destination' in values:
        steps.append(Call('retain', 'operation.dataset.retain', {'dataset': retained, 'destination': InputRef('destination')}))
        outputs['retained_reference'] = OutputRef('retain', 'reference')
        outputs['reference'] = outputs['retained_reference']
        obligations.append('retain')
    if parameters.get('ingest', False):
        namespace = 'dataset_destination' if 'dataset_destination' in values else 'destination'
        steps.append(Call('ingest', 'operation.dataset.ingest', {'dataset': retained, 'destination': InputRef(namespace)}))
        outputs['dataset_snapshot_ref'] = OutputRef('ingest', 'reference')
        if 'reference' not in outputs:
            outputs['reference'] = outputs['dataset_snapshot_ref']
            definition = replace(definition, outputs={**definition.outputs, 'reference': definition.outputs['dataset_snapshot_ref']})
        obligations.append('ingest')
    if parameters.get('product', False):
        steps.append(Call('product', 'operation.product.retain', {'dataset': dataset, 'destination': InputRef('product_destination')}))
        outputs['product'] = OutputRef('product', 'product')
        outputs['product_reference'] = OutputRef('product', 'reference')
        obligations.append('product')
    ports = {k: definition.outputs[k] for k in outputs}
    return replace(definition, outputs=ports, body=GraphBody(tuple(steps), outputs, required_completions=tuple(obligations)))
