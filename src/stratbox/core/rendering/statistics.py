"""Project already qualified properties. No domain bindings or implicit treatment."""
from collections.abc import Mapping
import json

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.configuration import field_value
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.products import View
from stratbox.shared.data.space.statistical_csv import validate_table
from stratbox.shared.errors import StratboxValueError


def _require(condition):
    if not condition:
        raise StratboxValueError('qualification.authority_required')


def check_source(dataset, settings, parameters):
    _require(dataset.source_id == settings.get('default_for')
             and parameters.get('view_profile', 'native') == 'native'
             and (parameters.get('allow_partial', True) or dataset.assessment.complete))


def _scalar(value):
    if isinstance(value, Mapping):
        return json.dumps(dict(value), ensure_ascii=False, sort_keys=True, default=str)
    return value


def _column(table, additions):
    # The concept alone is not unique. Include the approved dimensions and source.
    dimensions = _scalar(additions['dimensions'])
    indicator = additions['indicator']
    if not indicator.startswith(table.series + '.'):
        indicator = table.series + '.' + indicator
    return f'{indicator}[{dimensions}]'


def _project_rows(tables, properties, panel, findings):
    cells, columns, rows = {}, set(), []
    for table in tables:
        _require(isinstance(table, StatisticalTable) and set(properties) <= set(table.properties))
        assessment = validate_table(table)
        if not assessment.complete:
            findings.add('coverage.' + assessment.status)
        for index, row in enumerate(table.rows):
            facts = {name: table.additions[name][index] for name in properties}
            if (any(value is None for value in facts.values())
                    or facts.get('comparable', True) is not True):
                findings.add('unresolved.' + table.series)
                continue
            if panel:
                key = (facts['territory'], facts['aligned_date'])
                name = _column(table, facts)
                record = cells.setdefault(key, {'territory': key[0], 'aligned_date': key[1]})
                if name in record:
                    raise StratboxValueError('coverage.selected_scope_conflict')
                record[name] = facts['quantity']
                record[name + '.source_date'] = row['period']
                columns.add(name)
            else:
                columns_for_output = {('standard_' + key if key in row else key): _scalar(value)
                                      for key, value in facts.items()}
                _require(not columns_for_output.keys() & row.keys())
                rows.append({**row, **columns_for_output})
    for _, record in sorted(cells.items()):
        if not columns <= record.keys():
            findings.add('incomplete_columns')
        rows.append(record)
    _require(rows)
    return immutable(tuple(rows))


def project(dataset, settings, parameters):
    profiles = field_value(settings, 'view_profiles', {})
    profile = parameters.get('view_profile', field_value(settings, 'view_profile'))
    _require(profile in profiles and not parameters.get('filters'))
    partial = parameters.get('allow_partial', False)
    panel = settings.get('column_panel', False)
    tables = dataset if isinstance(dataset, tuple) else (dataset,)
    _require(tables and (panel or all(getattr(table, 'series', None) == settings['default_for']
                                       for table in tables)))
    if not panel:
        _require(len({table.issue for table in tables}) == len(tables))
    findings = set()
    rows = _project_rows(tables, profiles[profile], panel, findings)
    _require(not findings or partial)
    lineage = tuple(table.identity for table in tables)
    assessment = Assessment('partial' if findings else 'complete', tuple(sorted(findings)))
    evidence = {'product_id': settings['product_id'], 'view_profile': profile,
                'properties': tuple(profiles[profile]), 'allow_partial': partial,
                'projection': fingerprint((rows, lineage, profile, assessment))}
    return View(rows, evidence, lineage, assessment=assessment)


def validate_projection(view, settings, parameters):
    """Check that the view being reused still has the selected purpose and exact cells."""
    profile = view.settings.get('view_profile')
    _require(view.settings.get('product_id') == settings['product_id']
             and profile in settings['view_profiles']
             and profile == parameters.get('view_profile', profile)
             and parameters.get('format', settings['format']) == settings['format'])
    if isinstance(view.value, SourceDataset):
        check_source(view.value, settings, parameters)
        _require(view.assessment == view.value.assessment and profile == 'native')
    else:
        _require(view.settings.get('properties') == settings['view_profiles'][profile]
                 and (view.assessment.complete or
                      (view.settings.get('allow_partial') and parameters.get('allow_partial', True)))
                 and view.settings.get('projection') == fingerprint(
                     (view.value, view.lineage, profile, view.assessment)))
