"""Authored alternatives. The graph remains the sole executable definition."""
from stratbox.actions.model import (
    Bounds, Disposition, Function, Need, Obligation, Position, Produces,
    TargetRelation, TargetSelector, Transition, Trigger,
)


_FUNCTION = {
    'source.check': 'discovery',
    'material.acquire': 'acquisition',
    'material.acquire_http': 'acquisition',
    'material.acquire_file': 'acquisition',
    'material.receive': 'acquisition',
    'series.acquire': 'acquisition',
    'dbf.export_csv': 'conversion',
    'series.extract_workbook': 'extraction',
    'series.extract_document': 'extraction',
    'series.extract_structured.json': 'extraction',
    'series.extract_structured.csv': 'extraction',
    'series.extract_structured.dbf': 'extraction',
    'series.extract_any': 'extraction',
    'series.extract_archive': 'extraction',
    'series.extract_structured': 'extraction',
    'rosstat.population.extract': 'extraction',
    'observations.merge': 'extraction',
    'observations.validate': 'validation',
    'observations.align': 'integration',
    'observations.history': 'extraction',
    'calculate.change': 'calculation',
    'calculate.ratio': 'calculation',
    'calculate.formula': 'calculation',
    'calculate.index': 'calculation',
    'calculate.flow': 'calculation',
    'timeseries.adjust': 'calculation',
    'calculation.apply_table': 'calculation',
    'timeseries.aggregate': 'calculation',
    'constraints.restore': 'calculation',
    'product.prepare': 'projection',
    'product.retain': 'persistence',
    'product.member': 'projection',
    'product.representation_coverage': 'validation',
    'product.build': 'projection',
    'release.publish': 'publication',
    'regional_mart.admit_inputs': 'validation',
    'regional_mart.assemble': 'projection',
    'regional_mart.retain_bundle': 'persistence',
    'dataset.retain': 'persistence',
    'dataset.ingest': 'persistence',
    'archive.retain': 'persistence',
    'artifact.materialize': 'delivery',
    'delivery.deliver': 'delivery',
    'processing.apply': 'coordination',
    'analytical.retain_file': 'persistence',
    'analytical.receive_file': 'acquisition',
    'analytical.retain_archive_members': 'persistence',
    'readables.restore_dbf': 'conversion',
    'records.open': 'extraction',
    'universe.integrate': 'integration',
    'universe.slice': 'extraction',
    'universe.derive': 'calculation',
    'comparison.prepare': 'calculation',
    'delivery.files': 'delivery',
    'delivery.zip': 'delivery',
}

_FORMATS = {
    'series.extract_workbook': ('xls', 'xlsb', 'xlsx', 'xlsm'),
    'series.extract_document': ('doc', 'docx', 'pdf', 'html'),
    'series.extract_structured.json': ('json',),
    'series.extract_structured.csv': ('csv',),
    'series.extract_structured.dbf': ('dbf',),
    'series.extract_structured': ('json', 'csv', 'dbf'),
    'series.extract_archive': ('rar', 'zip'),
    'dbf.export_csv': ('dbf', 'rar', 'zip'),
}

_REQUIRED = {
    'readables.restore_dbf': ('command.readables.restore_dbf',),
    'records.open': ('command.records.open',),
    'universe.integrate': ('command.universe.integrate',),
    'universe.slice': ('command.universe.slice',),
    'universe.derive': ('command.universe.derive',),
    'comparison.prepare': ('command.comparison.prepare',),
    'delivery.files': ('command.delivery.files',),
    'delivery.zip': ('command.delivery.zip',),
    'dbf.export_csv': ('command.dbf.export_csv', 'command.artifact.commit'),
    'series.acquire': ('operation.material.acquire',),
    'product.member': ('operation.product.retain',),
    'calculate.ratio': ('command.calculate.ratio',),
}

_GROUPS = {
    'rosstat.population.extract': ('regions', 'municipalities', 'metadata', 'assessment'),
    'dbf.export_csv': ('csv_reference', 'evidence_reference', 'physical_assessment', 'summary', 'receipts'),
    'readables.restore_dbf': ('physical', 'evidence'),
    'records.open': ('rows', 'evidence'),
    'comparison.prepare': ('numerator', 'denominator', 'proof', 'gaps'),
    'product.build': ('edition', 'manifest', 'assessment'),
}

_E, _O, _T, _R, _U, _W = Position
_WITNESSES = frozenset(('assessment', 'physical_assessment', 'summary', 'metadata', 'receipts',
    'receipt', 'delivery_receipt', 'proof', 'decisions', 'gaps', 'evidence', 'outcomes',
    'inventory', 'report', 'inspection', 'coverage', 'diagnostics', 'acquisition_evidence', 'observations'))


def _cases(name, inputs):
    """Enumerate conjunctive input sets. Additional parameters never create new edges."""
    keys = set(inputs)
    if name.startswith('series.extract_'):
        entrances = {'material', 'physical', 'tables'}
        for key in ('material', 'physical', 'tables'):
            if key in keys and (key == 'material' or name != 'series.extract_archive'):
                yield key, (keys - entrances) | {key}, {key}
    elif name == 'product.retain':
        for key in ('dataset', 'view', 'product', 'reference'):
            selected = keys - {'dataset', 'view', 'product', 'reference'}
            yield key, selected | {key}, {key}
    elif name == 'series.acquire':
        yield 'selection', {'selection'}, {'selection'}
        yield 'transfers', {'selection', 'transfers'}, {'selection', 'transfers'}
        yield 'request', keys - {'selection', 'transfers'}, set()
    elif name == 'comparison.prepare':
        yield 'records', keys - {'slice'}, {'offices', 'population', 'correspondence', 'scope'}
        yield 'universe', {'slice', 'scope'}, {'slice', 'scope'}
    else:
        yield 'material' if name in {'dbf.export_csv', 'rosstat.population.extract'} else 'default', keys, set()


def _input(name, key):
    if name == 'source.check' or name.startswith(('material.', 'series.acquire', 'analytical.')):
        if name == 'analytical.retain_archive_members':
            return _O if key == 'material' else None
        return _E if key in {'selection', 'location', 'locator', 'index', 'listing', 'query', 'material'} else None
    if key == 'material':
        return _R if name == 'records.open' else _O
    if key in {'physical', 'tables', 'csv', 'companion'}:
        return _T
    if name == 'universe.integrate' and key == 'request':
        return _R
    if name.startswith('universe.') or key == 'slice':
        return _U
    if name.startswith('regional_mart.'):
        if name == 'regional_mart.retain_bundle':
            return _W if key == 'dataset' else None
        return _R if key not in {'policy', 'allow_partial'} else None
    if key in {'dataset', 'datasets', 'numerator', 'denominator', 'observations', 'offices',
               'population', 'table', 'series'}:
        return _R
    if name.startswith(('product.', 'release.', 'delivery.deliver')) and key in {
            'view', 'product', 'reference', 'members', 'edition', 'intent', 'representations'}:
        return _W
    return None


def _output(name, key):
    if key in _WITNESSES:
        return None
    if name == 'source.check':
        return _E
    if name.startswith(('material.', 'series.acquire', 'analytical.')):
        return _O if key in {'material', 'materials', 'members', 'reference'} else None
    if name in {'dbf.export_csv', 'readables.restore_dbf'}:
        return _T
    if name.startswith(('series.extract_', 'observations.', 'rosstat.population.', 'records.')):
        return None if name == 'observations.align' else _R
    if name.startswith('universe.'):
        return _U
    if name.startswith(('product.', 'regional_mart.', 'release.')):
        return _W
    if name.startswith(('delivery.', 'artifact.materialize')):
        return _E
    # Arithmetic and generic stores never confer source or model authority.
    return None


def _need(name, key, port, mandatory):
    position = _input(name, key)
    relation = TargetRelation.SAME
    if key in {'numerator', 'denominator', 'offices', 'population'}:
        relation = TargetRelation.OPERAND
    elif position == _U:
        relation = TargetRelation.MODEL
    elif position == _W:
        relation = TargetRelation.PRODUCT
    required = port.required or key in mandatory
    return Need(key, port.type_id, position, relation, use=_FUNCTION[name],
        cardinality=Bounds(int(required), 1_000_000 if port.collection else 1), required=required,
        selection_positions=(_O, _T, _R, _U, _W) if key == 'selection' and
            name in {'delivery.files', 'delivery.zip'} else ())


def _produce(name, key, port):
    position = _output(name, key)
    uses = ('evidence',) if key in _WITNESSES else ('return', 'input')
    if position in {_O, _T, _R, _W}:
        uses += ('retain',)
    if position == _R:
        uses += ('integration', 'calculation', 'projection')
    return Produces(key, port.type_id, position, key if position else None, uses,
                    required=port.required or key in _GROUPS.get(name, ()))


def _obligations(name, outputs):
    for item in outputs:
        key = item.port
        if key in _WITNESSES and item.required:
            yield Obligation(key, Trigger.ALWAYS, Disposition.RETURN, 'acceptance')
        elif name in {'delivery.files', 'delivery.zip'} and key == 'offer':
            yield Obligation(key, Trigger.ALWAYS, Disposition.RETURN, 'readiness')
        elif key == 'delivery_receipt':
            yield Obligation(key, Trigger.DELIVERY, Disposition.EFFECT, 'receipt')
        elif name == 'release.publish' and key == 'publication':
            yield Obligation(key, Trigger.ALWAYS, Disposition.PUBLISH, 'visibility')
        elif key == 'snapshot':
            yield Obligation(key, Trigger.ALWAYS, Disposition.RETAIN, 'snapshot')
        elif item.position in {_O, _T, _R, _W}:
            yield Obligation(key, Trigger.MANAGED, Disposition.RETAIN, 'writer')
        elif item.position == _E and name != 'source.check':
            yield Obligation(key, Trigger.DELIVERY, Disposition.EFFECT, 'acknowledgement')


def _selector(name):
    if name.startswith(('material.', 'source.', 'series.acquire', 'analytical.')):
        return TargetSelector(('source', 'feed'), remote=name in {'material.acquire_http', 'material.receive'})
    if name in {'dbf.export_csv', 'readables.restore_dbf'}:
        return TargetSelector(('source', 'feed'), family='forms', method='command.' + name)
    if name == 'rosstat.population.extract':
        return TargetSelector(('source',), method='command.rosstat.population.encode',
                              specialized=True, require_parent=True)
    if name.startswith('series.extract_'):
        return TargetSelector(('source',), method='command.table.interpret', specialized=True)
    if name == 'records.open':
        return TargetSelector(('source',), method='command.records.open', needs_reader=True)
    if name.startswith('observations.'):
        return TargetSelector(('source',))
    if name.startswith(('product.', 'release.', 'delivery.deliver')):
        return TargetSelector(('product',))
    if name.startswith('regional_mart.'):
        return TargetSelector(('product',), target='regional_mart')
    if _FUNCTION[name] == 'calculation' and name != 'universe.derive':
        return TargetSelector(('calculation',), specialized=True)
    return None


def declarations(identifier, inputs, outputs):
    name = identifier.removeprefix('operation.')
    if name not in _FUNCTION:
        return {}
    alternatives = []
    group = _GROUPS.get(name)
    for case, selected, mandatory in _cases(name, inputs):
        needs = tuple(_need(name, key, port, mandatory) for key, port in inputs.items() if key in selected)
        produces = tuple(_produce(name, key, port) for key, port in outputs.items()
                         if not (name == 'product.retain' and case == 'reference' and key == 'product'))
        calls = _REQUIRED.get(name, ())
        if name == 'series.acquire' and case == 'transfers':
            calls = ('command.request.prepare', 'command.material.inspect', 'command.material.identify')
        alternatives.append(Transition(case, needs, produces,
            together=(group,) if group else (), body_case=case,
            obligations=tuple(_obligations(name, produces)), required_calls=calls,
            formats=_FORMATS.get(name, ()), selector=_selector(name)))
    return {'function': Function(_FUNCTION[name]), 'transitions': tuple(alternatives)}
