"""Pure recipes owned by the adjacent action family."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.actions.model import Call, DispatchCall, GraphBody, InputRef, MapCall, OutputRef
from stratbox.actions.operations._builders import extraction
from stratbox.actions.operations.records.extraction._representations import declared_format, _FORMATS


def structured(definition, values, parameters, record, catalog=None):
    identifier = definition.id
    fmt = declared_format(values, parameters, record)
    if fmt not in {'json', 'csv', 'dbf'}:
        raise StratboxValueError('recipe.structured_format_required')
    return replace(extraction(identifier, catalog.get('command.' + fmt + '.decode')), id=identifier)

def document(definition, values, parameters, record, catalog=None):
    identifier = definition.id
    fmt = declared_format(values, parameters, record)
    if fmt != 'doc':
        return definition
    base = extraction(identifier, catalog.get('command.document.decode'))
    steps = (Call('convert', 'command.document.convert', {'material': InputRef('material')}), Call('decode', 'command.document.decode', {'material': OutputRef('convert', 'material')}), *base.body.steps[1:])
    return replace(base, body=replace(base.body, steps=steps))

def any_representation(definition, values, parameters, record, catalog=None):
    fmt = declared_format(values, parameters, record)
    if 'tables' in values:
        return replace(definition, body=GraphBody((Call('interpret', 'command.table.interpret', {'tables': InputRef('tables'), 'issue': InputRef('issue')}), Call('validate', 'command.observations.validate', {'dataset': OutputRef('interpret', 'dataset')})), {'dataset': OutputRef('validate', 'dataset'), 'assessment': OutputRef('validate', 'assessment')}, required_checks=('validate',)))
    depth = int(parameters.get('archive_depth', 0))
    limit = int(parameters.get('max_archive_depth', 1))
    if not 0 <= depth <= limit or not 0 <= limit <= 8:
        raise StratboxValueError('recipe.archive_depth_limit')
    if fmt in _FORMATS:
        child_parameters = {'format': fmt}
        if fmt in {'zip', 'rar'}:
            if depth >= limit:
                raise StratboxValueError('recipe.archive_depth_limit')
            child_parameters['archive_depth'] = depth + 1
        return replace(definition, body=GraphBody((Call('extract', _FORMATS[fmt], {'material': InputRef('material'), 'physical': InputRef('physical'), 'issue': InputRef('issue')}, parameters=child_parameters),), {'dataset': OutputRef('extract', 'dataset'), 'assessment': OutputRef('extract', 'assessment')}))
    alternatives = {key: value for key, value in _FORMATS.items() if key not in {'zip', 'rar'} or depth < limit}
    return replace(definition, body=GraphBody((Call('inspect', 'command.material.inspect', {'material': InputRef('material')}), DispatchCall('format', OutputRef('inspect', 'inspection'), alternatives, inputs={'issue': InputRef('issue')}, forwarded=InputRef('material'), alternative_parameters={fmt:{'format':fmt, **({'archive_depth': depth + 1} if fmt in {'zip','rar'} else {})} for fmt in alternatives})), {'dataset': OutputRef('format', 'dataset'), 'assessment': OutputRef('format', 'dataset', 'assessment')}))

def archive(definition, values, parameters, record, catalog=None):
    depth = max(1, parameters.get('archive_depth', 1))
    limit = parameters.get('max_archive_depth', 1)
    if not 1 <= depth <= limit <= 8:
        raise StratboxValueError('recipe.archive_depth_limit')
    publication = getattr(record, 'publication', record)
    settings = getattr(publication, 'settings', None)
    archive_mode = getattr(publication, 'archive_mode', None) or (settings.get('archive_mode') if hasattr(settings, 'get') else getattr(settings, 'archive_mode', None))
    material = InputRef('material')
    if archive_mode == 'workbook_collection' and 'command.archive.select' in getattr(record, 'commands', {}):
        # The physical method sees the same bounded input demand as both semantic stages.
        commands = record.commands
        decoder = commands.get('command.workbook.decode')
        demand = {key: parameters[key] for key in ('fields', 'statistical_selection')
                  if decoder and key in decoder.parameters and key in parameters}
        steps = (
            Call('inspect', 'command.archive.inspect', {'material': material}),
            Call('selection', 'command.archive.select', {'inventory': OutputRef('inspect', 'inventory')}),
            Call('unpack', 'command.archive.unpack', {
                'material': material, 'selection': OutputRef('selection', 'selection')}),
            MapCall('decode', 'command.workbook.decode', OutputRef('unpack', 'members'),
                item_input='material', parameters=demand, output_port='physical'),
            Call('select', 'command.table.extract', {'physical': OutputRef('decode', 'items'),
                'inventory': OutputRef('unpack', 'inventory')}),
            Call('interpret', 'command.table.interpret', {
                'tables': OutputRef('select', 'tables'), 'issue': InputRef('issue')}),
            Call('validate', 'command.observations.validate', {'dataset': OutputRef('interpret', 'dataset')}),
        )
        return replace(definition, body=GraphBody(steps, {'dataset': OutputRef('validate', 'dataset'), 'assessment': OutputRef('validate', 'assessment')},
            required_checks=('validate',)))
    if archive_mode in {'workbook_collection', 'dbf_collection'}:
        formats = ('dbf',) if archive_mode == 'dbf_collection' else ('xls', 'xlsx', 'xlsb', 'xlsm')
        decoder = 'command.dbf.decode' if archive_mode == 'dbf_collection' else 'command.workbook.decode'
        return replace(definition, body=GraphBody((Call('unpack', 'command.archive.unpack', {'material': InputRef('material')}), Call('members', 'command.material.select', {'materials': OutputRef('unpack', 'members')}, {'formats': formats}), MapCall('decode', decoder, OutputRef('members', 'materials'), item_input='material', output_port='physical'), Call('select', 'command.table.extract', {'physical': OutputRef('decode', 'items')}), Call('interpret', 'command.table.interpret', {'tables': OutputRef('select', 'tables'), 'issue': InputRef('issue')}), Call('validate', 'command.observations.validate', {'dataset': OutputRef('interpret', 'dataset')})), {'dataset': OutputRef('validate', 'dataset'), 'assessment': OutputRef('validate', 'assessment')}, required_checks=('validate',)))
    formats = ('xls', 'xlsx', 'xlsb', 'xlsm', 'pdf', 'doc', 'docx', 'json', 'csv', 'dbf')
    if depth < limit:
        formats += ('zip', 'rar')
    return replace(definition, body=GraphBody((Call('unpack', 'command.archive.unpack', {'material': InputRef('material')}), Call('selected', 'command.material.select', {'materials': OutputRef('unpack', 'members')}, {'formats': formats}), MapCall('members', 'operation.series.extract_any', OutputRef('selected', 'materials'), item_input='material', output_port='dataset', parameters={'format': None, 'archive_depth': depth}), Call('merge', 'command.observations.merge', {'datasets': OutputRef('members', 'items')}),
        Call('validate', 'command.observations.validate', {'dataset': OutputRef('merge', 'dataset')})),
        {'dataset': OutputRef('validate', 'dataset'), 'assessment': OutputRef('validate', 'assessment')}, required_checks=('validate',)))
